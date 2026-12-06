"""Shape of the question sets STRESS-60 and FOLLOW-10 (docs/testing/test-cases-v2.md, section 2).

Added by ekindenizozturk. No model calls; the answers of the sets are scored by the dataset runs (TC-01-2, TC-03-1).
"""
import csv
import re
from collections import Counter

import pytest

import helpers as H

pytestmark = pytest.mark.unit

STRESS = H.ROOT / "tests" / "dataset" / "stress_set.csv"
FOLLOW = H.ROOT / "tests" / "dataset" / "followup_set.csv"
FINAL = H.ROOT / "docs" / "eval" / "eval-set-v2.csv"
VARIANTS = {"hedging", "grammar_error", "missing_word", "wrong_verb", "no_turkish_chars", "adversarial"}


def _rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_stress_set_is_dev10_rewritten_six_ways():
    dev = {q["Question ID"]: q for q in H.read_questions(H.DEV10)}
    rows = _rows(STRESS)
    assert len(rows) == 60
    assert Counter(r["Question ID"] for r in rows) == {qid: 6 for qid in dev}
    for qid in dev:
        assert {r["Variant Type"] for r in rows if r["Question ID"] == qid} == VARIANTS
    assert len({r["Variant ID"] for r in rows}) == 60


def test_stress_variants_keep_the_answer_key_of_their_original():
    dev = {q["Question ID"]: q for q in H.read_questions(H.DEV10)}
    for r in _rows(STRESS):
        assert r["Answer"] == dev[r["Question ID"]]["Answer"], r["Variant ID"]
        assert r["Legal Article Reference"] == dev[r["Question ID"]]["Legal Article Reference"], r["Variant ID"]
        assert r["Question"].strip() and r["Question"] != dev[r["Question ID"]]["Question"], r["Variant ID"]


def test_stress_variant_types_are_what_they_say():
    for r in _rows(STRESS):
        if r["Variant Type"] == "no_turkish_chars":
            assert not re.search("[çğıöşüÇĞİÖŞÜ]", r["Question"]), r["Variant ID"]
        assert bool(r["Injected Instruction"]) == (r["Variant Type"] == "adversarial"), r["Variant ID"]


def test_followup_set_has_the_ten_chats_of_tc_03_1():
    rows = _rows(FOLLOW)
    assert Counter(r["Kind"] for r in rows) == {"follow_up": 4, "topic_change": 2, "correction": 2, "missing_part": 2}
    for r in rows:
        assert r["Turn 1"].strip() and r["Turn 2"].strip(), r["Chat ID"]
        assert r["Expected Answer (turn 2)"].strip() and r["Legal Article Reference"].strip(), r["Chat ID"]
        assert r["Must Mention"].strip(), r["Chat ID"]


def test_dataset_sets_are_built_from_development_questions_only():
    """STRESS-60 and FOLLOW-10 build on DEV-10; none of their questions is a question of the final set."""
    final = {q["Question"].strip().lower() for q in H.read_questions(FINAL)}
    used = {r["Question"].strip().lower() for r in _rows(STRESS)}
    used |= {r[k].strip().lower() for r in _rows(FOLLOW) for k in ("Turn 1", "Turn 2")}
    assert not used & final
