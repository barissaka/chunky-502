"""Integration: the Streamlit page (src/ui/app.py) talking HTTP to an /ask service.

A small real HTTP server stands in for the /ask service (contract: docs/ask-endpoint-contract.md) and answers
with the status codes of the contract; the page runs in Streamlit's AppTest. No Google Cloud and no bge-m3
are needed, so these tests run on every pull request.

Stories: US-01, US-02, US-04, US-05, US-06, US-07, US-09, US-10.
"""
from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import helpers as H

st_testing = pytest.importorskip("streamlit.testing.v1")
from texts import T  # noqa: E402

pytestmark = pytest.mark.integration

ANSWER = {
    "request_id": "req-1",
    "answer": "Emniyet kemeri takmayan sürücüye idari para cezası verilir [KTK-m78].",
    "sources": [{"id": "KTK-m78", "header": "2918 sayılı Karayolları Trafik Kanunu, Madde 78 – Emniyet kemeri",
                 "version_date": "2026-07-31", "text": "(1) Yönetmelikte belirtilen araçlarda emniyet kemeri takılması zorunludur."}],
    "config": {"model": "openai/gpt-oss-120b-maas", "prompt": "answer_v1", "k": 20, "top": 5, "rerank": True},
    "timings": {"total_s": 4.2},
}


class AskService(BaseHTTPRequestHandler):
    received: list[dict] = []

    def log_message(self, *a):
        pass

    def _send(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except (ConnectionAbortedError, BrokenPipeError, ConnectionResetError):
            pass                                   # the page stopped waiting ([slow] test): nothing to send to

    def do_GET(self):
        self._send(200, {"status": "ok", "corpus_version": "2026-11-02", "embedding_model": "BAAI/bge-m3"})

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        AskService.received.append(payload)
        q = payload["question"]
        if "Vergi" in q:
            return self._send(422, {"request_id": "r", "error": {"code": "rejected", "reason": "out_of_scope"}})
        if "[503]" in q:
            return self._send(503, {"error": {"code": "model_unavailable"}})
        if "[504]" in q:
            return self._send(504, {"error": {"code": "timeout"}})
        if "[slow]" in q:
            time.sleep(3)
        self._send(200, {**ANSWER, "question": q})


@pytest.fixture(scope="module")
def service():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), AskService)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


@pytest.fixture
def page(service, monkeypatch):
    AskService.received.clear()
    monkeypatch.setenv("CHUNKY_API_URL", service)
    monkeypatch.setenv("CHUNKY_API_TIMEOUT_S", "2")
    at = st_testing.AppTest.from_file(str(H.APP), default_timeout=30)
    at.run()
    assert not at.exception, at.exception
    return at


def ask(at, text):
    at.chat_input[0].set_value(text).run()
    assert not at.exception, at.exception
    return at


def messages(at):
    """(role, text) per chat message; an answer can be markdown, an info box or a red error box."""
    return [(m.name, " ".join(e.value for kind in ("markdown", "info", "error") for e in getattr(m, kind)))
            for m in at.chat_message]


def button(at, label):
    return next(b for b in at.button if b.label == label)


def page_text(at):
    parts = [e.value for kind in ("markdown", "caption", "error", "warning", "text") for e in getattr(at, kind)]
    return "\n".join(str(p) for p in parts)


# ----------------------------------------------------------------------------- US-09
def test_page_has_question_box_answer_area_and_turkish_placeholder(page):
    assert page.chat_input[0].placeholder == T["input_placeholder"]
    assert messages(page) == []                                         # empty answer area
    assert T["ask_heading"] in page_text(page)


# ----------------------------------------------------------------------------- US-05 (CHUNKY-138)
def test_page_shows_the_six_texts_with_official_links_and_dates(page):
    """TC-05-1, TC-05-3 (page part): the note is on the page when it opens, with six links and six dates."""
    from logic import load_documents
    text = page_text(page)
    assert T["coverage_note"] in text
    for d in load_documents():
        assert f"[{d['title']}]({d['url']})" in text
        assert d["accessed"].strftime("%d.%m.%Y") in text
    assert text.count("](https://www.mevzuat.gov.tr/") == 6


def test_coverage_note_stays_after_a_question(page):
    ask(page, "Kemer takmamanın cezası nedir?")
    assert T["coverage_note"] in page_text(page)


# ----------------------------------------------------------------------------- US-01 / US-02
def test_question_gets_answer_with_its_source(page):
    ask(page, "Kemer takmamanın cezası nedir?")
    assert messages(page)[0] == ("user", "Kemer takmamanın cezası nedir?")
    assert messages(page)[1][0] == "assistant" and "[KTK-m78]" in messages(page)[1][1]
    # changed: CHUNKY-179. was: the source lines inside one "Kullanılan parçalar" expander
    assert any(c.value.startswith("Kaynaklar") for c in page.caption)
    exp = next(e for e in page.expander if "Madde 78" in e.label)
    assert "sürüm 2026-07-31" in exp.label
    assert not page.error


# changed: CHUNKY-179 (US-02 AC4). was: xfail, the provision was shown only with "Parça metinlerini göster" on
def test_quoted_provision_is_shown_without_the_switch(page):
    """Each source has its own section with the quoted provision; the sidebar switch is not needed."""
    ask(page, "Kemer takmamanın cezası nedir?")
    exp = next(e for e in page.expander if "Madde 78" in e.label)
    assert any("emniyet kemeri takılması zorunludur" in t.value for t in exp.text)


def test_example_placeholder_only_while_the_chat_is_empty(page):
    """CHUNKY-179: the example question in the box goes after the first question and comes back with "Yeni Sohbet"."""
    ask(page, "Kemer takmamanın cezası nedir?")
    assert page.chat_input[0].placeholder == ""
    button(page, T["new_chat"]).click().run()
    assert page.chat_input[0].placeholder == T["input_placeholder"]


def test_answer_details_show_no_model_prompt_or_settings(page):
    """CHUNKY-179: model, prompt, settings, token counts and the request id are not shown under the answer."""
    ask(page, "Kemer takmamanın cezası nedir?")
    text = page_text(page)
    for hidden in ("openai/gpt-oss", "answer_v1", "Token:", "istek req-1", "reranker"):
        assert hidden not in text, hidden


def test_blank_message_is_not_sent(page):
    """US-01 AC4 (CHUNKY-163): a message of spaces is not sent, adds nothing to the chat and asks for a question."""
    ask(page, "   ")
    assert AskService.received == [] and messages(page) == []
    assert [w.value for w in page.warning] == [T["empty_question"]]


def test_long_question_is_cut_to_1000_characters(page):
    ask(page, "kırmızı ışık " * 120)
    assert len(AskService.received[-1]["question"]) == 1000
    assert len(messages(page)[0][1]) == 1000


def test_long_question_warning_stays_on_screen(page):
    """US-01 (fixed in US-07): the "question too long" warning survives the page redraw."""
    ask(page, "kırmızı ışık " * 120)
    assert any("1000" in w.value for w in page.warning)


# ----------------------------------------------------------------------------- US-06
def test_refusal_is_shown_as_an_answer_not_as_an_error(page):
    ask(page, "Vergi borcumu nasıl öderim?")
    assert messages(page)[1] == ("assistant", T["refusal"]["out_of_scope"])
    assert not page.error
    assert not any(e.label.startswith("Kullanılan parçalar") for e in page.expander)


# ----------------------------------------------------------------------------- US-07
@pytest.mark.parametrize("question, key", [
    ("Kemer cezası [503]", "err_model_unavailable"),
    ("Kemer cezası [504]", "err_timeout"),
    ("Kemer cezası [slow]", "err_timeout"),                     # the page's own request limit (2 s here)
])
def test_service_failure_shows_turkish_message_and_keeps_question(page, question, key):
    ask(page, question)
    assert messages(page)[1] == ("assistant", T[key])           # AC1: the Turkish message is the answer
    assert messages(page)[0] == ("user", question)              # AC3: typed question stays on screen
    assert "Traceback" not in page_text(page) and "HTTPError" not in page_text(page)   # AC4


def test_service_failure_is_shown_as_an_error_box(page):
    """US-07 AC1: the message stays a red error box after the page redraw."""
    ask(page, "Kemer cezası [503]")
    assert [e.value for e in page.error] == [T["err_model_unavailable"]]


def test_earlier_error_stays_red_after_the_next_question(page):
    """US-07 AC1: an error in the chat history is still drawn as an error after a later answer."""
    ask(page, "Kemer cezası [503]")
    ask(page, "Kemer takmamanın cezası nedir?")
    assert [e.value for e in page.error] == [T["err_model_unavailable"]]
    assert messages(page)[3][0] == "assistant" and "[KTK-m78]" in messages(page)[3][1]


def test_service_down_shows_connection_message(monkeypatch):
    monkeypatch.setenv("CHUNKY_API_URL", "http://127.0.0.1:9")    # nothing listens here
    at = st_testing.AppTest.from_file(str(H.APP), default_timeout=30)
    at.run()
    ask(at, "Kemer takmamanın cezası nedir?")
    assert messages(at)[1] == ("assistant", T["err_connection"].format(url="http://127.0.0.1:9"))


def test_delay_notice_and_retry(page):
    """US-07 AC2 (CHUNKY-185): a late answer shows the delay notice and one retry button;
    retry sends the same question again without adding a second user message."""
    ask(page, "Kemer cezası [slow]")
    assert any("gecik" in w.value.lower() for w in page.warning)
    page.button(key="retry").click().run()
    assert [r["question"] for r in AskService.received] == ["Kemer cezası [slow]"] * 2
    assert [m for m in messages(page) if m[0] == "user"] == [("user", "Kemer cezası [slow]")]
    assert len(page.error) == 1 and len([b for b in page.button if b.key == "retry"]) == 1


# ----------------------------------------------------------------------------- US-04
def test_new_chat_empties_the_conversation_and_sends_no_old_turns(page):
    ask(page, "Kırmızı ışıkta geçmenin cezası nedir?")
    ask(page, "Kemer takmamanın cezası nedir?")
    assert len(messages(page)) == 4
    button(page, T["new_chat"]).click().run()
    assert messages(page) == []
    ask(page, "peki ikinci seferde ne olur?")
    assert set(AskService.received[-1]) <= {"question", "client", "options"}   # no history sent
    assert button(page, T["new_chat"])                                         # AC3: still on screen


# ----------------------------------------------------------------------------- US-10
def test_at_least_three_examples_on_an_empty_chat(page):
    shown = [b.label for b in page.button if b.label in T["examples"]]
    assert len(shown) >= 3


def test_example_is_sent_as_the_users_question(page):
    ex = T["examples"][0]
    button(page, ex).click().run()
    assert AskService.received[-1]["question"] == ex
    assert messages(page)[0] == ("user", ex) and messages(page)[1][0] == "assistant"


@pytest.mark.xfail(reason="CHUNKY-205: the examples stay after the first question", strict=False)
def test_examples_are_hidden_after_the_first_question(page):
    ask(page, "Kemer takmamanın cezası nedir?")
    assert not [b for b in page.button if b.label in T["examples"]]
