"""Unit tests written ahead of the code (Sprint 3 / Sprint 4 sub-tasks).

Each test is skipped until its module or function exists, then runs on every pull request. The interface each
test expects is written in the docstring so that the sub-task owner can build against it.
"""
import importlib

import pytest
import requests

pytestmark = [pytest.mark.unit, pytest.mark.pending]


def _need(module, name):
    try:
        mod = importlib.import_module(module)
    except ImportError:
        pytest.skip(f"{module} not written yet")
    if not hasattr(mod, name):
        pytest.skip(f"{module}.{name} not written yet")
    return getattr(mod, name)


# ----------------------------------------------------------------------------- US-01 AC4 (CHUNKY-163)
def test_check_question_blocks_empty_and_cuts_long_input():
    """src/ui/logic.py: check_question(text) -> (question or None, message key or None)."""
    check = _need("logic", "check_question")
    assert check("") == (None, "empty_question")
    assert check("   \n ") == (None, "empty_question")
    q, msg = check("ceza " * 300)
    assert len(q) == 1000 and msg == "input_too_long"
    assert check("  Kemer cezası nedir?  ") == ("Kemer cezası nedir?", None)


# ----------------------------------------------------------------------------- US-07 (CHUNKY-185)
def _http_error(status):
    r = requests.Response()
    r.status_code = status
    return requests.exceptions.HTTPError(response=r)


@pytest.mark.parametrize("exc, key", [
    ("auth", "err_auth"),
    ("refresh", "err_auth"),
    ("transport", "err_model_unavailable"),                       # network error while refreshing the login (E8)
    (401, "err_permission"), (403, "err_permission"), (404, "err_permission"),
    (429, "err_model_unavailable"), (500, "err_model_unavailable"), (502, "err_model_unavailable"),
    (503, "err_model_unavailable"),
    (requests.exceptions.ConnectionError("x"), "err_model_unavailable"),
    (requests.exceptions.Timeout("x"), "err_timeout"),
    (ValueError("x"), "err_generic"),
])
def test_local_error_maps_each_failure_to_its_message(exc, key):
    """src/ui/logic.py: local_error(exception, project) -> Turkish text from texts.T (moved out of app.py)."""
    local_error = _need("logic", "local_error")
    from texts import T
    if exc == "auth":
        from google.auth.exceptions import DefaultCredentialsError
        exc = DefaultCredentialsError("Your default credentials were not found")
    elif exc == "refresh":
        from google.auth.exceptions import RefreshError
        exc = RefreshError("Reauthentication is needed")
    elif exc == "transport":
        from google.auth.exceptions import TransportError
        exc = TransportError("HTTPSConnectionPool(host='oauth2.googleapis.com'): Max retries exceeded "
                             "while refreshing credentials")
    elif isinstance(exc, int):
        exc = _http_error(exc)
    msg = local_error(exc, project="di502-rag-chatbot")
    expected = T[key].format(code=getattr(getattr(exc, "response", None), "status_code", type(exc).__name__),
                             project="di502-rag-chatbot")
    assert msg == expected
    assert "Traceback" not in msg and "di502-rag-chatbot/locations" not in msg


# ----------------------------------------------------------------------------- US-08 (CHUNKY-188)
# changed: ekindenizozturk, CHUNKY-188 (US-08). National ID numbers and licence plates only: the design document
# says only these are masked (C-12, AD-10, agreed with the course assistant). was: also a name, an address,
# a spaced phone number, an e-mail address and a licence number (not in the scope of US-08).
PERSONAL = [
    "T.C. kimlik numaram 12345678950, cezam ne?", "34 ABC 123 plakalı aracım için ceza nedir?",
    "06A1234 plakalı aracım çekildi.", "Kayıtlı 35 KL 4567 plakalı araç.",
    "Plakam 34-abc-123, TC 10000000146.",
]
CLEAN = ["2918 sayılı Kanun Madde 48 nedir?", "50 km/s hız sınırı", "1.234 TL para cezası",
         "17/10/1996 tarihli değişiklik", "B sınıfı ehliyet", "KTK-m48 ve KTY-m97",
         "Kırmızı ışıkta geçtim", "0,70 promil", "105 ile gidiyordum", "Geçici Madde 1"]


@pytest.mark.parametrize("text", PERSONAL)
def test_mask_pii_hides_personal_data(text):
    """src/chunky/privacy.py: mask_pii(text) -> text with ID and plate numbers replaced by [TC_KİMLİK], [PLAKA]."""
    mask = _need("chunky.privacy", "mask_pii")
    out = mask(text)
    for secret in ("12345678950", "34 ABC 123", "06A1234", "35 KL 4567", "34-abc-123", "10000000146"):
        assert secret not in out


@pytest.mark.parametrize("text", CLEAN)
def test_mask_pii_leaves_legal_text_unchanged(text):
    mask = _need("chunky.privacy", "mask_pii")
    assert mask(text) == text


# ----------------------------------------------------------------------------- US-03 (CHUNKY-197) and prompt size
HISTORY = [{"role": "user", "content": "Kırmızı ışıkta geçmenin cezası nedir?"},
           {"role": "assistant", "content": "İdari para cezası verilir [KTK-m47]."}]


def test_build_messages_cuts_history_oldest_first_and_keeps_instructions_and_question():
    """src/chunky/answer.py: build_messages(question, hits, history, budget_tokens) -> list of messages."""
    build = _need("chunky.answer", "build_messages")
    hits = [(0.0, {"chunk_id": f"KTK-m{i}", "doc_title": "T", "article_label": f"Madde {i}",
                   "article_heading": None, "version_date": "2026-07-31", "text": "x" * 20_000}) for i in range(8)]
    history = [{"role": r, "content": f"tur {i} " + "y" * 4000} for i in range(10) for r in ("user", "assistant")]
    msgs = build("peki ikinci seferde ne olur?", hits, history, budget_tokens=60_000)
    assert msgs[0]["role"] == "system" and msgs[-1]["content"].endswith("peki ikinci seferde ne olur?")
    kept = [m["content"] for m in msgs[1:-1]]
    assert "tur 9" in " ".join(kept) and "tur 0" not in " ".join(kept)      # newest turns kept
    assert sum(len(m["content"]) for m in msgs) / 3 <= 60_000


@pytest.mark.parametrize("follow_up, must, must_not", [
    ("peki ikinci seferde ne olur?", ["kırmızı", "ikinci"], []),
    ("Elektrikli skuteri kaç yaşında kullanabilirim?", ["skuter"], ["kırmızı"]),     # topic change
    ("hayır, motosiklet demek istemiştim", ["motosiklet"], []),                        # correction
])
def test_rewrite_follow_up_into_a_full_question(follow_up, must, must_not):
    """src/chunky/followup.py: rewrite(follow_up, history) -> stand-alone question (may call the LLM: live)."""
    rewrite = _need("chunky.followup", "rewrite")
    q = rewrite(follow_up, HISTORY).lower()
    assert all(w in q for w in must) and not any(w in q for w in must_not)


# ----------------------------------------------------------------------------- US-05 AC1-AC3 (CHUNKY-138)
def test_load_documents_reads_the_six_texts_of_the_register():
    """src/ui/logic.py: load_documents() -> [{code, title, url, accessed}] from data/legal/documents.yaml."""
    load = _need("logic", "load_documents")
    import helpers as H
    docs = load()
    assert [d["code"] for d in docs] == list(H.DOC_CODES)
    for d in docs:
        assert d["title"] and d["url"].startswith("https://www.mevzuat.gov.tr/"), d
        assert d["accessed"] is not None, d


def test_coverage_note_names_six_texts_with_links_and_dates():
    """src/ui/logic.py: coverage_markdown(docs) -> note + one '[title](url) · ... DD.MM.YYYY' line per text."""
    load = _need("logic", "load_documents")
    build = _need("logic", "coverage_markdown")
    from texts import T
    docs = load()
    md = build(docs)
    assert md.startswith(T["coverage_note"])
    for d in docs:
        assert f"[{d['title']}]({d['url']})" in md                       # AC1 name, AC2 official link
        assert d["accessed"].strftime("%d.%m.%Y") in md                   # AC3 retrieval date next to the name
    assert md.count("](https://www.mevzuat.gov.tr/") == 6
    assert len([s for s in T["coverage_note"].split(". ") if s.strip()]) <= 3   # a short note


def test_text_without_a_retrieval_date_is_listed_without_a_date():
    build = _need("logic", "coverage_markdown")
    md = build([{"code": "X", "title": "Deneme", "url": "https://www.mevzuat.gov.tr/x", "accessed": None}])
    assert "- [Deneme](https://www.mevzuat.gov.tr/x)" in md and "alındığı tarih" not in md.split("\n")[-1]
