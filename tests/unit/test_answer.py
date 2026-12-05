"""Unit tests for src/chunky/answer.py (prompt building, reference expansion, decline path, citation check,
LLM request with time limit and retry).

Stories: US-02 (sources), US-06 (decline, weak evidence), US-07 (provider errors), US-11 (time limit), US-12 (history).
"""
import copy
import json

import pytest
import requests

from chunky import answer as A

pytestmark = pytest.mark.unit


def _response(status, body):
    """A real requests.Response, as requests.post returns it."""
    r = requests.Response()
    r.status_code = status
    r._content = json.dumps(body).encode()
    r.url = "https://us-central1-aiplatform.googleapis.com/"
    return r


class _Creds:
    token = None

    def refresh(self, request):
        self.token = "tok-123"


# ----------------------------------------------------------------------------- citation labels and context
def test_citation_label_names_text_article_heading_and_version(make_chunk):
    c = make_chunk("KTK-m48", heading="Alkollü içki ve uyuşturucu madde")
    assert A.citation_label(c) == ("2918 sayılı Karayolları Trafik Kanunu, Madde 48 – "
                                   "Alkollü içki ve uyuşturucu madde (version 2026-07-31)")


def test_citation_label_without_heading_has_no_dash(make_chunk):
    assert A.citation_label(make_chunk("KTK-m48")) == "2918 sayılı Karayolları Trafik Kanunu, Madde 48 (version 2026-07-31)"


def test_format_context_starts_each_article_with_its_id(make_chunk):
    hits = [(0.9, make_chunk("KTK-m48", "Birinci.")), (0.5, make_chunk("KTY-m97", "İkinci."))]
    blocks = A.format_context(hits).split("\n\n---\n\n")
    assert len(blocks) == 2
    assert blocks[0].startswith("[KTK-m48] ") and blocks[0].endswith("Birinci.")
    assert blocks[1].startswith("[KTY-m97] ") and blocks[1].endswith("İkinci.")


# ----------------------------------------------------------------------------- chunk id pattern
@pytest.mark.parametrize("text, expected", [
    ("[KTK-m48]", ("KTK", "m48")),
    ("[KTK‑m48]", ("KTK", "m48")),        # non-breaking hyphen written by the model
    ("[KTK–m48]", ("KTK", "m48")),        # en dash
    ("[KTK−m48]", ("KTK", "m48")),        # minus sign
    ("[SAĞLIK-m4]", ("SAĞLIK", "m4")),
    ("[KTY-cetvel4]", ("KTY", "cetvel4")),
    ("[KTK-m65A]", ("KTK", "m65A")),
    ("[KTK-islenemeyen]", ("KTK", "islenemeyen")),
])
def test_chunk_id_pattern_accepts_every_id_form(text, expected):
    assert A.CHUNK_ID.findall(text) == [expected]


@pytest.mark.parametrize("text", ["KTK m48", "KTK madde 48", "ABC-m1", "Madde 48"])
def test_chunk_id_pattern_ignores_plain_text(text):
    assert A.CHUNK_ID.findall(text) == []


# ----------------------------------------------------------------------------- answer(): retrieval -> prompt -> citations
@pytest.fixture
def run_answer(monkeypatch, make_chunk, cfg):
    """Runs answer() with the real prompt file, guard and clarify modules; search, reference expansion and the
    LLM call are replaced. Reference expansion is off unless `expand` gives the articles to add."""
    seen = {}

    def go(llm_text, hits=None, usage=None, history=None, expand=None):
        hits = hits or [(0.9, make_chunk("KTK-m48")), (0.8, make_chunk("KTY-m97"))]
        c = copy.deepcopy(cfg)
        c["retrieval"]["expand_refs"] = expand is not None

        def fake_search(query, embedder, index, k, sparse_weight):
            seen.update(query=query, k=k, sparse_weight=sparse_weight)
            return hits

        def fake_expand(hits_in, index, ret):
            seen["expanded_from"] = [h[1]["chunk_id"] for h in hits_in]
            return hits_in + [(0.0, make_chunk(cid)) for cid in expand], list(expand)

        def fake_llm(messages, gen):
            seen.update(messages=messages, gen=gen)
            u = {"prompt_tokens": 100, "completion_tokens": 20, "llm_attempts": 1} if usage is None else usage
            return llm_text, u

        monkeypatch.setattr(A, "search", fake_search)
        monkeypatch.setattr(A, "expand_by_references", fake_expand)
        monkeypatch.setattr(A, "call_llm", fake_llm)
        return A.answer("Kemer takmamanın cezası nedir?", object(), object(), c, history=history), seen
    return go


def test_answer_uses_top_k_and_sparse_weight_from_config(run_answer, cfg):
    _, seen = run_answer("Cevap [KTK-m48].")
    assert seen["k"] == cfg["retrieval"]["top_k"]
    assert seen["sparse_weight"] == cfg["retrieval"]["sparse_weight"]


def test_answer_sends_prompt_file_as_system_and_articles_with_question(run_answer, cfg):
    from chunky.index import ROOT
    _, seen = run_answer("Cevap [KTK-m48].")
    system, user = seen["messages"]
    assert system == {"role": "system",
                      "content": (ROOT / "prompts" / f"{cfg['generation']['prompt']}.txt").read_text(encoding="utf-8")}
    assert user["role"] == "user"
    assert "[KTK-m48]" in user["content"] and "[KTY-m97]" in user["content"]
    assert user["content"].endswith("Question: Kemer takmamanın cezası nedir?")


def test_first_turn_is_searched_with_the_question_itself(run_answer):
    _, seen = run_answer("Cevap [KTK-m48].")
    assert "Kemer takmamanın cezası nedir?" in seen["query"]


def test_later_turn_passes_history_between_system_and_question(run_answer):
    """US-12 / US-03: the previous turn goes to the model; the current question stays last."""
    history = [{"role": "user", "content": "Otoyolda 130 ile gidiyordum, ceza alır mıyım?"},
               {"role": "assistant", "content": "Netleştirmem gereken bir nokta var: aracınız nedir?"}]
    _, seen = run_answer("Cevap [KTK-m48].", history=history)
    msgs = seen["messages"]
    assert msgs[0]["role"] == "system" and msgs[-1]["content"].endswith("Question: Kemer takmamanın cezası nedir?")
    middle = " ".join(m["content"] for m in msgs[1:-1])
    assert "Netleştirmem gereken bir nokta var" in middle


def test_answer_normalises_unicode_hyphens_in_citations(run_answer):
    r, _ = run_answer("Ceza vardır [KTK‑m48].")
    assert "[KTK-m48]" in r["answer"] and "‑" not in r["answer"]
    assert r["cited"] == ["KTK-m48"]


def test_answer_keeps_each_citation_once_in_order(run_answer):
    r, _ = run_answer("A [KTY-m97]. B [KTK-m48]. C [KTY-m97].")
    assert r["cited"] == ["KTY-m97", "KTK-m48"]


def test_sources_contain_only_retrieved_articles(run_answer):
    """US-02 AC5 / US-06 weak evidence: an article that was not retrieved is never shown as a source."""
    r, _ = run_answer("A [KTK-m48]. B [KTK-m999].")
    assert r["unknown_citations"] == ["KTK-m999"]
    assert len(r["sources"]) == 1 and r["sources"][0].startswith("2918 sayılı Karayolları Trafik Kanunu, Madde 48")


def test_article_added_by_reference_expansion_counts_as_retrieved(run_answer):
    """E5 / CHUNKY-179: an article added because a retrieved one refers to it is a valid source."""
    r, seen = run_answer("Geri alma süresinde araç kullanmak [KTK-m36].", expand=["KTK-m36"])
    assert seen["expanded_from"] == ["KTK-m48", "KTY-m97"]
    assert r["added_by_expansion"] == ["KTK-m36"]
    assert "KTK-m36" in r["retrieved"] and r["unknown_citations"] == []
    assert "[KTK-m36]" in seen["messages"][-1]["content"]


def test_expansion_off_adds_nothing(run_answer):
    r, seen = run_answer("Cevap [KTK-m48].")
    assert r["added_by_expansion"] == [] and "expanded_from" not in seen


def test_decline_reply_replaces_the_answer_and_cites_nothing(run_answer):
    """US-06 AC1: when the model says the texts do not cover it, only the fixed sentence is shown."""
    from chunky.guard import DECLINE_REPLY
    r, _ = run_answer(DECLINE_REPLY)
    assert r["declined"] is True and r["answer"] == DECLINE_REPLY
    assert r["cited"] == [] and r["sources"] == []


def test_decline_sentence_is_the_same_in_ui_and_pipeline():
    from chunky.guard import DECLINE_REPLY
    from texts import T
    assert T["refusal"]["not_in_corpus"] == DECLINE_REPLY


def test_normal_answer_is_not_declined(run_answer):
    r, _ = run_answer("Emniyet kemeri takmayan sürücüye idari para cezası verilir [KTK-m48].")
    assert r["declined"] is False


def test_answer_records_model_prompt_tokens_attempts_and_time(run_answer, cfg):
    r, _ = run_answer("Cevap [KTK-m48].", usage={"prompt_tokens": 7816, "completion_tokens": 920, "llm_attempts": 2})
    assert r["model"] == cfg["generation"]["model"] and r["prompt"] == cfg["generation"]["prompt"]
    assert (r["input_tokens"], r["output_tokens"], r["llm_attempts"]) == (7816, 920, 2)
    assert r["retrieved"] == ["KTK-m48", "KTY-m97"]
    assert isinstance(r["seconds"], float) and r["seconds"] >= 0


def test_answer_without_usage_gives_none_tokens(run_answer):
    r, _ = run_answer("Cevap [KTK-m48].", usage={})
    assert r["input_tokens"] is None and r["output_tokens"] is None


# ----------------------------------------------------------------------------- call_llm(): the request to Vertex AI
@pytest.fixture
def post(monkeypatch):
    """Replaces google.auth.default and requests.post; records every request that would be sent.

    `replies` is a list: each item is a Response to return or an exception to raise, in call order.
    """
    sent = []
    monkeypatch.setattr(A.google.auth, "default", lambda scopes: (_Creds(), "di502-rag-chatbot"))

    def install(*replies):
        queue = list(replies)

        def fake_post(url, headers, json, timeout):
            sent.append(dict(url=url, headers=headers, json=json, timeout=timeout))
            item = queue.pop(0)
            if isinstance(item, Exception):
                raise item
            return item
        monkeypatch.setattr(A.requests, "post", fake_post)
        return sent
    return install


OK = {"choices": [{"message": {"content": "Cevap"}}], "usage": {"prompt_tokens": 5, "completion_tokens": 2}}


def test_call_llm_builds_vertex_url_body_and_token(post, cfg):
    gen = cfg["generation"]
    sent = post(_response(200, OK))
    msgs = [{"role": "user", "content": "soru"}]
    text, usage = A.call_llm(msgs, gen)
    assert text == "Cevap"
    assert (usage["prompt_tokens"], usage["completion_tokens"], usage["llm_attempts"]) == (5, 2, 1)
    assert sent[0]["url"] == (f"https://{gen['location']}-aiplatform.googleapis.com/v1/projects/{gen['project']}"
                              f"/locations/{gen['location']}/endpoints/openapi/chat/completions")
    assert sent[0]["headers"] == {"Authorization": "Bearer tok-123"}
    assert sent[0]["json"] == {"model": gen["model"], "messages": msgs, "temperature": gen["temperature"]}


@pytest.mark.parametrize("usage", [None, {}])
def test_call_llm_without_usage_returns_only_attempts(post, cfg, usage):
    body = {"choices": [{"message": {"content": "x"}}]}
    if usage is not None:
        body["usage"] = usage
    post(_response(200, body))
    assert A.call_llm([], cfg["generation"])[1] == {"llm_attempts": 1}


def test_call_llm_uses_timeout_s_from_config(post, cfg):
    sent = post(_response(200, OK))
    A.call_llm([], {**cfg["generation"], "timeout_s": 25})
    assert sent[0]["timeout"] == 25


def test_call_llm_retries_after_a_timeout(post, cfg):
    """CHUNKY-191: a call with no reply in time is sent again, at most `attempts` times."""
    sent = post(requests.exceptions.Timeout("read timeout"), _response(200, OK))
    text, usage = A.call_llm([], {**cfg["generation"], "timeout_s": 25, "attempts": 2})
    assert text == "Cevap" and usage["llm_attempts"] == 2 and len(sent) == 2


def test_call_llm_gives_up_after_the_last_attempt(post, cfg):
    sent = post(requests.exceptions.Timeout("1"), requests.exceptions.Timeout("2"))
    with pytest.raises(requests.exceptions.Timeout):
        A.call_llm([], {**cfg["generation"], "timeout_s": 25, "attempts": 2})
    assert len(sent) == 2


@pytest.mark.parametrize("status", [401, 403, 404, 429, 500, 503])
def test_call_llm_raises_http_error_with_status(post, cfg, status):
    """US-07: the UI maps the status code to a Turkish message, so the code must reach it."""
    post(_response(status, {"error": {"message": "x"}}))
    with pytest.raises(requests.exceptions.HTTPError) as e:
        A.call_llm([], cfg["generation"])
    assert e.value.response.status_code == status


@pytest.mark.parametrize("content", [None, ""])
def test_call_llm_with_null_content_returns_empty_text(post, cfg, content):
    """CHUNKY-185: a reply whose content is null no longer crashes; the page shows the empty-answer message."""
    post(_response(200, {"choices": [{"message": {"content": content}}]}))
    assert A.call_llm([], cfg["generation"])[0] == ""


def test_call_llm_lets_connection_errors_through(post, cfg):
    post(requests.exceptions.ConnectionError("no network"))
    with pytest.raises(requests.exceptions.ConnectionError):
        A.call_llm([], cfg["generation"])


def test_product_request_limit_is_at_most_60_seconds(post, cfg):
    """US-07 AC2, US-11 (CHUNKY-185): the product configuration limits a model request to 60 s."""
    sent = post(_response(200, OK))
    A.call_llm([], cfg["generation"])
    assert sent[0]["timeout"] <= 60


# ----------------------------------------------------------------------------- reference expansion on the real chunks
@pytest.mark.data
def test_reference_expansion_on_real_articles_follows_the_config(chunks, cfg):
    """E5 settings: at most `expand_per_hit` per retrieved article, no hub article, none longer than the limit."""
    from chunky.refs import build_reference_map, hub_articles
    ret = {**cfg["retrieval"], "expand_refs": True}
    by_id = {c["chunk_id"]: c for c in chunks}
    hits = [(1.0, by_id[cid]) for cid in ("KTK-m48", "KTK-m51", "SKUTER-m5")]
    out, added = A.expand_by_references(hits, (None, None, chunks), ret)
    assert out[:3] == hits and [c["chunk_id"] for _, c in out[3:]] == added
    assert len(added) == len(set(added)) <= 3 * ret.get("expand_per_hit", 1)
    assert not set(added) & {"KTK-m48", "KTK-m51", "SKUTER-m5"}
    if ret.get("expand_hub_min"):
        hubs = set(hub_articles(build_reference_map(chunks)[0], ret["expand_hub_min"]))
        assert not set(added) & hubs
    if ret.get("expand_max_chars"):
        assert all(len(by_id[a]["text"]) <= ret["expand_max_chars"] for a in added)


# ----------------------------------------------------------------------------- prompt size (review feedback)
@pytest.mark.data
def test_context_of_the_eight_longest_articles_fits_the_model(chunks, cfg):
    """Worst case for k = 8 plus one added article each: must fit gpt-oss-120b's 131,072-token context with room
    for the answer. 3 characters per token is a cautious estimate for Turkish."""
    ret = cfg["retrieval"]
    k, extra = ret["top_k"], ret["top_k"] * ret.get("expand_per_hit", 0) if ret.get("expand_refs") else 0
    limit = ret.get("expand_max_chars") or 10**9
    by_len = sorted(chunks, key=lambda c: len(c["text"]), reverse=True)
    added = [c for c in by_len if len(c["text"]) <= limit][:extra]
    ctx = A.format_context([(0.0, c) for c in by_len[:k] + added])
    assert len(ctx) / 3 + 8_000 < 131_072, f"about {len(ctx) / 3:,.0f} tokens for the context alone"
