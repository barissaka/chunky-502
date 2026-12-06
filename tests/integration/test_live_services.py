"""Integration on the real services: bge-m3 on this laptop and the answer model on Vertex AI.

Run:  pytest --live tests/integration/test_live_services.py
Needs: the built index (python -m chunky.index), `gcloud auth application-default login`, network.
Stories: US-01, US-02, US-06, US-07, US-11. Background: retrieval quality (BG-3).
"""
from __future__ import annotations

import copy
import re

import pytest
import requests

import helpers as H

pytestmark = [pytest.mark.integration, pytest.mark.live]

TURKISH = re.compile(r"[çğıöşüÇĞİÖŞÜ]")


@pytest.fixture(scope="module")
def pipeline():
    from chunky.index import Embedder, load_config, load_index
    cfg = load_config()
    emb = cfg["embedding"]
    try:
        index = load_index()
    except FileNotFoundError:
        pytest.skip("index/bge-m3 not built")
    return cfg, Embedder(emb["model"], emb["revision"], emb["max_tokens"]), index


# ----------------------------------------------------------------------------- retrieval (bge-m3, real index)
def test_embedder_gives_normalised_1024_dense_and_sparse_weights(pipeline):
    import numpy as np
    _, embedder, _ = pipeline
    dense, sparse = embedder.encode("Kırmızı ışıkta geçmenin cezası nedir?")
    assert dense.shape == (1024,) and abs(float(np.linalg.norm(dense)) - 1) < 1e-4
    assert sparse and all(w > 0 for w in sparse.values())


def test_dev10_article_recall_at_8_holds_the_baseline(pipeline):
    """BG-3: at least 20 of the 23 supporting articles of DEV-10 in the top 8 (E1 baseline value)."""
    from chunky.index import search
    cfg, embedder, index = pipeline
    found = total = 0
    for q in H.read_questions(H.DEV10):
        gold = set(H.gold_chunk_ids(q["Legal Article Reference"]))
        hits = {c["chunk_id"] for _, c in search(q["Question"], embedder, index, k=cfg["retrieval"]["top_k"],
                                                  sparse_weight=cfg["retrieval"]["sparse_weight"])}
        found, total = found + len(gold & hits), total + len(gold)
    assert total == 23 and found >= 20, f"{found}/{total}"


def test_retrieval_is_repeatable(pipeline):
    from chunky.index import search
    cfg, embedder, index = pipeline
    q = "Elektrikli skuter kaldırımda sürülebilir mi?"
    first = [c["chunk_id"] for _, c in search(q, embedder, index, k=8)]
    assert first == [c["chunk_id"] for _, c in search(q, embedder, index, k=8)]


# ----------------------------------------------------------------------------- the model on Vertex AI
def test_vertex_ai_answers_a_short_request(pipeline):
    from chunky.answer import call_llm
    cfg, _, _ = pipeline
    text, usage = call_llm([{"role": "user", "content": "Tek kelimeyle cevap ver: Türkiye'nin başkenti?"}],
                           cfg["generation"])
    assert "Ankara" in text and usage.get("prompt_tokens", 0) > 0


def test_project_without_access_raises_permission_status(pipeline):
    """F-PERM caused for real: a project the account cannot use."""
    from chunky.answer import call_llm
    cfg, _, _ = pipeline
    gen = {**cfg["generation"], "project": "di502-no-access"}
    with pytest.raises(requests.exceptions.HTTPError) as e:
        call_llm([{"role": "user", "content": "test"}], gen)
    assert e.value.response.status_code in (401, 403, 404)


def test_very_short_limit_raises_timeout(pipeline, monkeypatch):
    """F-SLOW caused for real: the connection is made normally, then the reply gets 0.01 s.

    changed: CHUNKY-230, live run of 6 Dec 2026. was: timeout=0.01 for both the connection and the reply. On Windows
    the 0.01 s connection attempt ended in WinError 10051 (the IPv6 address tried last is unreachable), raised as
    ConnectionError, so the test measured the network and not a slow reply.
    """
    from chunky import answer as A
    cfg, _, _ = pipeline
    real_post = requests.post
    monkeypatch.setattr(A.requests, "post", lambda *a, **k: real_post(*a, **{**k, "timeout": (10, 0.01)}))
    with pytest.raises(requests.exceptions.Timeout):
        A.call_llm([{"role": "user", "content": "test"}], cfg["generation"])


# ----------------------------------------------------------------------------- end to end
# changed: CHUNKY-230, live run of 6 Dec 2026. was: "Hız limitini aşarsam ne kadar ceza öderim?". With answer_v5 that
# question misses the place and the size of the excess, so the assistant rightly asks a clarifying question (US-12,
# EN-38 TC-01-1) and cites nothing. Each question below gives every detail its answer needs.
@pytest.mark.parametrize("question", ["Otomobille şehir içinde hız sınırını 20 km/s aşarsam ilk defa ne kadar ceza öderim?",
                                      pytest.param("kirmizi isikta gectim ne olur", marks=pytest.mark.xfail(
                                          reason="CHUNKY-234: everyday wording sometimes gets the decline or a clarifying "
                                                 "question (live run 6 Dec 2026: passed once, failed once)", strict=False)),
                                      "Kemer takmamanın cezası nedir?"])
def test_answer_is_turkish_cites_retrieved_articles_and_comes_within_60_s(pipeline, question):
    """US-01 AC1/AC2, US-02 AC4/AC5, US-11 AC2 on one question each."""
    from chunky.answer import answer
    cfg, embedder, index = pipeline
    r = answer(question, embedder, index, cfg)
    assert TURKISH.search(r["answer"])
    assert r["cited"] and r["sources"], "at least one source"
    assert r["unknown_citations"] == [], "every cited article was retrieved"
    assert r["seconds"] <= 60


# changed: CHUNKY-230, live run of 6 Dec 2026: passed (XPASS) now that CHUNKY-181 is done; the pending and xfail
# markers are removed so that the test guards the decline path.
def test_out_of_scope_question_cites_nothing(pipeline):
    from chunky.answer import answer
    cfg, embedder, index = pipeline
    r = answer("Vergi borcumu nasıl ödeyebilirim?", embedder, index, cfg)
    assert r["cited"] == []


def test_local_page_answers_with_sources(pipeline, monkeypatch):
    """The page in local mode, on the real pipeline (US-09 + US-02)."""
    st_testing = pytest.importorskip("streamlit.testing.v1")
    monkeypatch.delenv("CHUNKY_API_URL", raising=False)
    at = st_testing.AppTest.from_file(str(H.APP), default_timeout=180)
    at.run()
    at.chat_input[0].set_value("Kemer takmamanın cezası nedir?").run()
    assert not at.exception and not at.error
    assert any(c.value.startswith("Kaynaklar") for c in at.caption)  # changed: CHUNKY-179. was: the "Kullanılan parçalar" expander
