"""Tests for experiment E4 helpers: reranked ordering, retrieval and citation metrics, and LLM cost.

These tests load no model and need no index, Google Cloud login, W&B login or network.

Run from the repository root:  python -m pytest tests
"""

import pytest

from chunky.metrics import citation_metrics, expected_articles, mean_over_questions, retrieval_metrics
from chunky.rerank import order_by_scores
from chunky.tracking import llm_cost


def _hits(*ids):
    """Build index.search-style hits with decreasing retrieval scores.

    Args:
        *ids (str): chunk IDs in retrieval order.

    Returns:
        list[tuple[float, dict]]: (score, payload) pairs.
    """
    return [(1.0 - i / 10, {"chunk_id": cid, "text": cid}) for i, cid in enumerate(ids)]


def test_order_by_scores_sorts_and_cuts():
    """The highest reranker score comes first and only k hits are kept."""
    out = order_by_scores(_hits("A", "B", "C"), [0.1, 0.9, 0.5], k=2)
    assert [c["chunk_id"] for _, c in out] == ["B", "C"]
    assert [s for s, _ in out] == [0.9, 0.5]


def test_order_by_scores_keeps_retrieval_order_on_ties():
    """Equal reranker scores do not change the retrieval order."""
    out = order_by_scores(_hits("A", "B", "C"), [0.5, 0.5, 0.5], k=3)
    assert [c["chunk_id"] for _, c in out] == ["A", "B", "C"]


def test_order_by_scores_rejects_mismatched_lengths():
    """One score is needed for every hit."""
    with pytest.raises(ValueError):
        order_by_scores(_hits("A", "B"), [0.5], k=1)


def test_expected_articles_reads_the_reference_column():
    """Article numbers are kept, paragraphs dropped, duplicates removed."""
    assert expected_articles("KTK Art. 37/2; SKUTER Art. 5; KTK Art. 37/1") == ["KTK-m37", "SKUTER-m5"]
    assert expected_articles(None) == []


def test_retrieval_metrics_match_the_e1_definitions():
    """Hit rate, article recall, precision and reciprocal rank as defined for E1 and E2."""
    m = retrieval_metrics(["X", "KTK-m37", "Y", "SKUTER-m5", "Z"], {"KTK-m37", "SKUTER-m5", "KTK-m36"}, ks=[2, 5])
    assert m["hit@2"] == 1.0
    assert m["recall@2"] == pytest.approx(1 / 3)
    assert m["precision@2"] == 0.5
    assert m["recall@5"] == pytest.approx(2 / 3)
    assert m["precision@5"] == pytest.approx(2 / 5)
    assert m["rr"] == 0.5


def test_retrieval_metrics_with_no_expected_article_found():
    """A question with no expected article in the top k scores 0 everywhere."""
    m = retrieval_metrics(["X", "Y"], {"KTK-m36"}, ks=[2])
    assert (m["hit@2"], m["recall@2"], m["precision@2"], m["rr"]) == (0.0, 0.0, 0.0, 0.0)


def test_citation_metrics():
    """Citation recall and precision against the expected articles; unknown citations are counted."""
    m = citation_metrics(["KTK-m37", "KTK-m99"], ["KTK-m37", "SKUTER-m5"], unknown=["KTK-m99"])
    assert m == {"citation_recall": 0.5, "citation_precision": 0.5, "unknown_citations": 1}
    assert citation_metrics([], ["KTK-m37"], [])["citation_precision"] == 0.0


def test_mean_over_questions():
    """Metrics are averaged over questions and rounded to 3 decimals."""
    assert mean_over_questions([{"r": 1.0}, {"r": 0.0}, {"r": 0.5}], "r") == 0.5
    assert mean_over_questions([], "r") == 0.0


def test_llm_cost_uses_prices_per_million_tokens():
    """7,816 input and 920 output tokens at 0.09 / 0.36 USD per 1M tokens cost about 0.001 USD."""
    assert llm_cost(7816, 920, 0.09, 0.36) == pytest.approx(0.001035, abs=1e-6)
