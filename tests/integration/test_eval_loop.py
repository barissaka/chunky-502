"""Integration: the evaluation loop (tests/baseline/eval.py) run as a script on a stored result file (BG-5).

Uses --no-judge, so no API key is needed. Also checks that development and final question sets stay apart.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pandas as pd
import pytest

import helpers as H

pytestmark = pytest.mark.integration

BASE = H.ROOT / "tests" / "baseline"
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}   # Windows: eval.py prints Turkish text
RUN = H.ROOT / "docs" / "eval" / "runs" / "2026-11-14_trial10_gpt-oss-120b-maas_eval.jsonl"


def test_eval_script_scores_a_stored_run_without_the_judge(tmp_path):
    if not RUN.exists():
        pytest.skip(f"{RUN.name} not in this checkout")
    out = tmp_path / "scores.csv"
    proc = subprocess.run([sys.executable, str(BASE / "eval.py"), "--questions", str(BASE / "trial_full_20.json"),
                           "--results", str(RUN), "--no-judge", "--out", str(out)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=BASE, env=ENV)
    assert proc.returncode == 0, proc.stderr[-2000:]
    df = pd.read_csv(out)
    assert len(df) == 10 and set(df.id) == {"S01", "S03", "S09", "S13", "S14", "S15", "S20", "S23", "S25", "S28"}
    assert {"art_P", "art_R", "art_F1", "false_refusal", "failure_cause"} <= set(df.columns)
    assert df.art_F1.between(0, 1).all()
    summary = json.loads((tmp_path / "scores_summary.json").read_text(encoding="utf-8"))
    assert summary["in_scope_mean"]["art_F1"] == pytest.approx(df.art_F1.mean(), abs=1e-3)


def test_eval_script_refuses_an_unknown_question_id(tmp_path):
    bad = tmp_path / "bad.jsonl"
    bad.write_text(json.dumps({"id": "Z99", "answer": "x", "citations": []}) + "\n", encoding="utf-8")
    proc = subprocess.run([sys.executable, str(BASE / "eval.py"), "--questions", str(BASE / "trial_full_20.json"),
                           "--results", str(bad), "--no-judge", "--out", str(tmp_path / "s.csv")],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=BASE, env=ENV)
    assert proc.returncode != 0 and "Z99" in (proc.stdout + proc.stderr)


def test_development_and_final_sets_share_no_question():
    """Review feedback: tune on DEV-10 only; the final set must be held out."""
    final = H.ROOT / "tests" / "dataset" / "final_set.csv"
    if not final.exists():
        pytest.skip("final held-out set not written yet (tests/dataset/final_set.csv)")
    dev = {q["Question"].strip().lower() for q in H.read_questions(H.DEV10)}
    held = {q["Question"].strip().lower() for q in H.read_questions(final)}
    assert not dev & held
