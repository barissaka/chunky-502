"""Log E7 and its baseline E3 to W&B from their existing score files (no model calls).

E7 was run before the team used W&B. This script logs one run for E7 and one for E3, the
long-context baseline it is compared against, so that the E7 card can link both runs.
The numbers are computed from the score files, the same files card_stats.py reads.

Usage (from the repository root, after `wandb login`):
    python tests/baseline/LLM_Baseline/E7-code/log_wandb.py \
        --e7-scores path/to/scores_deepseek.csv --dry-run
    python tests/baseline/LLM_Baseline/E7-code/log_wandb.py \
        --e7-scores path/to/scores_deepseek.csv

--dry-run prints the numbers without logging; compare them with the table "Comparison with E3"
on the card before logging.
"""
import argparse
import csv
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
E3_DIR = HERE.parent / "run1"
E3_SCORES = [E3_DIR / "scores_judge.csv", E3_DIR / "scores_judge_oos.csv"]
THRESHOLD = 0.7
GROUP_E3 = "E3-claude-longcontext-baseline"
GROUP_E7 = "E7-deepseek-evren-longcontext"


def read_rows(paths):
    """Read score rows from one or more CSV files written by eval.py.

    Args:
        paths (list[Path]): score files; a file holding both scopes is read once.

    Returns:
        list[dict]: one row per question, keyed by question id (a later file wins).
    """
    rows = {}
    for path in paths:
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                rows[row["id"]] = row
    return list(rows.values())


def _num(value):
    """Turn a CSV cell into a float, or None when empty or not a number."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _true(value):
    return str(value).strip().lower() == "true"


def _mean(values):
    values = [v for v in values if v is not None]
    return round(statistics.mean(values), 3) if values else None


def summarise(rows):
    """Compute the card metrics from score rows.

    Args:
        rows (list[dict]): rows of read_rows.

    Returns:
        dict: in-scope judge score and pass count, article and paragraph metrics, false refusals,
        out-of-scope judge score and strict refusals, latency.
    """
    ins = [r for r in rows if r.get("scope") == "in"]
    oos = [r for r in rows if r.get("scope") == "out"]
    ins_scores = [_num(r.get("judge_score")) for r in ins]
    latency = [_num(r.get("latency_s")) for r in rows if _num(r.get("latency_s")) is not None]
    return {
        "n_in_scope": len(ins),
        "n_out_of_scope": len(oos),
        "in_scope_judge_score": _mean(ins_scores),
        "in_scope_judge_pass": sum(1 for s in ins_scores if s is not None and s >= THRESHOLD),
        "art_P": _mean(_num(r.get("art_P")) for r in ins),
        "art_R": _mean(_num(r.get("art_R")) for r in ins),
        "art_F1": _mean(_num(r.get("art_F1")) for r in ins),
        "para_R": _mean(_num(r.get("para_R")) for r in ins),
        "false_refusals": sum(1 for r in ins if _true(r.get("false_refusal"))),
        "oos_judge_score": _mean(_num(r.get("judge_score")) for r in oos),
        "oos_strict_refusal": sum(1 for r in oos if _true(r.get("refusal_strict"))),
        "latency_mean_s": round(statistics.mean(latency), 1) if latency else None,
        "latency_median_s": round(statistics.median(latency), 1) if latency else None,
    }


def table_rows(rows):
    """Per-question rows for the W&B table (the judge reason is kept, empty manual columns are dropped)."""
    keep = ["id", "scope", "type", "judge_score", "art_P", "art_R", "art_F1", "para_R",
            "false_refusal", "refusal_strict", "latency_s", "pred_citations", "failure_cause",
            "failure_cause_manual", "judge_reason"]
    columns = [c for c in keep if any(c in r for r in rows)]
    return [{c: r.get(c, "") for c in columns} for r in rows]


E3_CONFIG = {
    "generator": "claude-sonnet-5-5", "retrieval": "none (all six texts in context)",
    "prompt": "baseline_v1_system (sha256 3fa9a2e92d35f0e7)", "max_tokens": 16000,
    "sampling": "model defaults", "questions": "trial_full_20.json (20: 10 in scope, 10 out of scope)",
    "runs_per_question": 1, "judge": "claude-opus-5-5 (DeepEval GEval)", "threshold": THRESHOLD,
    "run_date": "2026-11-13", "logged_from": "tests/baseline/LLM_Baseline/run1 (score files)",
}
E7_CONFIG = {
    "generator": "deepseek-v4.1-flash (Evren LLM API)", "retrieval": "none (all six texts in context)",
    "prompt": "evren_v1_system (sha256 33d4134e90f647c6)", "max_tokens": "2000 (S23: 8000)",
    "sampling": "temperature 0", "questions": "trial_full_20.json (20: 10 in scope, 10 out of scope)",
    "runs_per_question": 1, "judge": "claude-opus-5-5 (DeepEval GEval)", "threshold": THRESHOLD,
    "run_date": "2026-11-29", "logged_from": "scores_deepseek csv (E7 score files)",
    "baseline": GROUP_E3,
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--e7-scores", required=True, type=Path,
                        help="E7 score file of eval.py (scores_deepseek.csv or scores_deepseek_etiketli.csv)")
    parser.add_argument("--dry-run", action="store_true", help="print the numbers, do not log")
    args = parser.parse_args(argv)

    runs = [
        ("E3-claude-sonnet-5-5-baseline_v1", GROUP_E3, E3_CONFIG, read_rows(E3_SCORES)),
        ("E7-deepseek-v4.1-flash-evren_v1", GROUP_E7, E7_CONFIG, read_rows([args.e7_scores])),
    ]
    for name, group, config, rows in runs:
        summary = summarise(rows)
        print(name, summary)
        if not args.dry_run:
            sys.path.insert(0, str(HERE.parents[3] / "src"))
            from chunky.tracking import log_run
            print("  W&B:", log_run(name, group, config, summary, rows=table_rows(rows), job_type="rag-eval"))


if __name__ == "__main__":
    main()
