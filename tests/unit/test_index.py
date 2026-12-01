"""Unit tests for src/chunky/index.py: config, JSONL reading and the hybrid search ranking."""
import numpy as np
import pytest

from chunky import index as I

pytestmark = pytest.mark.unit


def test_load_config_has_every_section_the_pipeline_reads():
    cfg = I.load_config()
    assert {"corpus", "embedding", "vector_store", "retrieval", "generation"} <= set(cfg)
    assert {"model", "revision", "max_tokens"} <= set(cfg["embedding"])
    assert {"top_k", "sparse_weight"} <= set(cfg["retrieval"])
    assert {"project", "location", "model", "temperature", "prompt"} <= set(cfg["generation"])


def test_read_jsonl_keeps_turkish_characters(tmp_path):
    p = tmp_path / "x.jsonl"
    p.write_text('{"id": "SAĞLIK-m4", "text": "Sürücü"}\n{"id": "KTK-m1", "text": "İş"}\n', encoding="utf-8")
    assert I.read_jsonl(p) == [{"id": "SAĞLIK-m4", "text": "Sürücü"}, {"id": "KTK-m1", "text": "İş"}]


def _ids(hits):
    return [c["chunk_id"] for _, c in hits]


def test_dense_only_ranks_by_cosine(tiny_index, fake_embedder):
    emb = fake_embedder({"q": (np.array([1.0, 0.0]), {2: 1.0})})
    hits = I.search("q", emb, tiny_index, k=3, sparse_weight=0)
    assert _ids(hits) == ["KTK-m48", "KTY-m97", "SKUTER-m5"]
    assert [round(s, 2) for s, _ in hits] == [1.0, 0.8, 0.0]


def test_sparse_weight_lifts_the_lexical_match(tiny_index, fake_embedder):
    """Hybrid score = dense + w * sparse: chunk 2 shares token 2 with the query and moves to the top."""
    emb = fake_embedder({"q": (np.array([1.0, 0.0]), {2: 1.0})})
    hits = I.search("q", emb, tiny_index, k=3, sparse_weight=0.3)
    assert _ids(hits)[0] == "KTY-m97"
    assert hits[0][0] == pytest.approx(0.8 + 0.3 * 0.9)


def test_search_returns_at_most_k_in_falling_order(tiny_index, fake_embedder):
    emb = fake_embedder({"q": (np.array([0.6, 0.8]), {})})
    hits = I.search("q", emb, tiny_index, k=2)
    assert len(hits) == 2
    assert hits[0][0] >= hits[1][0] and all(isinstance(s, float) for s, _ in hits)


def test_doc_code_filter_keeps_one_text(tiny_index, fake_embedder):
    emb = fake_embedder({"q": (np.array([1.0, 0.0]), {})})
    assert _ids(I.search("q", emb, tiny_index, k=5, doc_code="SKUTER")) == ["SKUTER-m5"]


def test_search_is_deterministic(tiny_index, fake_embedder):
    emb = fake_embedder({"q": (np.array([0.6, 0.8]), {3: 0.4})})
    assert I.search("q", emb, tiny_index, k=3) == I.search("q", emb, tiny_index, k=3)
