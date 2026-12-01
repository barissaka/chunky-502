"""Unit tests for the metric functions of tests/baseline/eval.py (evaluation loop, no story)."""
import json

import pandas as pd
import pytest

import eval as EV
import helpers as H

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("cits, arts, paras", [
    (["KTK 48"], {"KTK 48"}, set()),
    (["KTK m.48/5"], {"KTK 48"}, {"KTK 48/5"}),
    (["KTK Art. 51/2-a-1"], {"KTK 51"}, {"KTK 51/2-a-1"}),
    (["SAGLIK 9"], {"SAĞLIK 9"}, set()),
    (["ktk madde 36"], {"KTK 36"}, set()),
    (["KTK Ek-3", "KTK Ek 3"], {"KTK Ek-3"}, set()),
    (["KTK 37", "SKUTER 16", "KTK 37"], {"KTK 37", "SKUTER 16"}, set()),
    ([], set(), set()),
])
def test_norm_cits(cits, arts, paras):
    assert EV.norm_cits(cits) == (arts, paras)


def test_norm_cits_ignores_text_without_a_known_code():
    assert EV.norm_cits(["Madde 48", "TCK 179"]) == (set(), set())


@pytest.mark.parametrize("pred, gold, expected", [
    ({"KTK 48"}, {"KTK 48"}, (1.0, 1.0, 1.0)),
    ({"KTK 48", "KTY 97"}, {"KTK 48"}, (0.5, 1.0, 0.667)),
    ({"KTK 51"}, {"KTK 36", "KTK 51", "KTY 100", "KTY 101"}, (1.0, 0.25, 0.4)),
    (set(), {"KTK 48"}, (0.0, 0.0, 0.0)),
    ({"KTK 48"}, set(), (None, None, None)),               # out of scope: no gold, no score
])
def test_prf(pred, gold, expected):
    assert EV.prf(pred, gold) == expected


@pytest.mark.parametrize("a, b, match", [
    ("SAĞLIK 9/2-c", "SAĞLIK 9/2(c)(1)", True),            # parent and child paragraph
    ("KTK 66/1", "KTK 66/1-a", True),
    ("KTK 48/5", "KTK 48/6", False),
    ("KTK 48/5", "KTY 48/5", False),
    ("KTK 48/5", "KTK 49/5", False),
])
def test_para_match(a, b, match):
    assert EV._para_match(a, b) is match


def test_prf_para_counts_parent_child_as_hit():
    assert EV.prf_para({"KTK 48/5"}, {"KTK 48/5", "KTK 48/13"}) == (1.0, 0.5, 0.667)


@pytest.mark.data
def test_stored_baseline_article_scores_can_be_recomputed():
    """BG-4: the article P/R/F1 stored for the RAG baseline (E1) follow from its citations and the gold set."""
    scores = H.ROOT / "tests" / "baseline" / "RAG_Baseline" / "scores_rag.csv"
    qfile = H.ROOT / "tests" / "baseline" / "trial_full_20.json"
    if not scores.exists() or not qfile.exists():
        pytest.skip("baseline score file or question file missing")
    gold = {q["id"]: set(q["gold_articles"]) for q in json.loads(qfile.read_text(encoding="utf-8"))}
    df = pd.read_csv(scores)
    for _, row in df[df.scope == "in"].iterrows():
        cits = [] if pd.isna(row.pred_citations) else row.pred_citations.split("; ")
        arts, _ = EV.norm_cits(cits)
        assert EV.prf(arts, gold[row.id]) == pytest.approx((row.art_P, row.art_R, row.art_F1), abs=1e-3), row.id
