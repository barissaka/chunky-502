"""Import the measurement files of 23-24 Nov 2026 into W&B, one W&B run per measurement.

added: barissaka, CHUNKY-183 (US-06) and CHUNKY-191 (US-11)

These measurements were made before the team used W&B, so their results exist only as files in
docs/eval/runs/. This script reads each file, computes its summary numbers and logs it with
chunky.tracking.log_run. Nothing is measured again and no model is called.

Every imported run says so in its config: `imported_from_file` is true, `measured_on` is the
date of the measurement and `source_file` is the file the numbers come from.

Show what would be logged, without sending anything:   python src/import_past_runs_to_wandb.py
Log the runs to W&B (run this once):                    python src/import_past_runs_to_wandb.py --send
"""
import argparse
import hashlib
import json
import statistics
from pathlib import Path

from chunky.guard import has_advice_notice, is_decline
from chunky.tracking import llm_cost, log_run

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "docs" / "eval" / "runs"
PRICE_IN, PRICE_OUT = 0.09, 0.36   # USD per 1M tokens, gpt-oss-120b on Vertex AI (same prices as E6)

GROUP_DECLINE = "E10-decline-prompt"
GROUP_TIME = "E11-response-time"

# The question set behind each group of answers.
QUESTIONS = {
    "test_out": "tests/baseline questions K01-K10 (out of scope, team test set)",
    "dev_out": "docs/eval/dev-out-of-scope-v1.csv",
    "dev_in": "10 in-scope questions of docs/eval/Eval_Set_1.csv (wrong-decline check)",
    "dev_individual": "docs/eval/dev-individual-case-v1.csv",
    "test_individual": "docs/eval/test-individual-case-v1.csv",
    "in_scope_stability": "10 in-scope questions of docs/eval/Eval_Set_1.csv, asked 3 times",
    "eval_set_1": "docs/eval/Eval_Set_1.csv (40 questions)",
}

# file, W&B group, group name for files that have no `group` field, extra config
FILES = [
    ("2026-11-23_decline_answer_v1.jsonl", GROUP_DECLINE, "test_out", {}),
    ("2026-11-23_decline_dev_answer_v2.jsonl", GROUP_DECLINE, None, {}),
    ("2026-11-23_decline_test_answer_v2.jsonl", GROUP_DECLINE, None, {}),
    ("2026-11-24_decline_dev_answer_v3.jsonl", GROUP_DECLINE, None, {}),
    ("2026-11-24_decline_test_answer_v3.jsonl", GROUP_DECLINE, None, {}),
    ("2026-11-24_individual_case_dev_answer_v3.jsonl", GROUP_DECLINE, None, {}),
    ("2026-11-24_individual_case_test_answer_v3.jsonl", GROUP_DECLINE, None, {}),
    ("2026-11-24_decline_stability.jsonl", GROUP_DECLINE, "in_scope_stability", {}),
    ("2026-11-24_response_time.jsonl", GROUP_TIME, "eval_set_1", {"timeout_s": 180, "attempts": 1}),
    ("2026-11-24_response_time_with_retry.jsonl", GROUP_TIME, "eval_set_1", {"timeout_s": 25, "attempts": 2}),
]


def read_rows(path):
    """Read one measurement file.

    Args:
        path (Path): a .jsonl file with one answer per line.

    Returns:
        list[dict]: the answers.
    """
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def prompt_sha(prompt):
    """First 12 characters of the SHA-256 of a prompt file, as the other experiments record it.

    Args:
        prompt (str): prompt name, e.g. "answer_v3".

    Returns:
        str | None: the short hash, or None when the prompt file is not in the checkout.
    """
    path = ROOT / "prompts" / f"{prompt}.txt"
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12] if path.exists() else None


def was_declined(row):
    """Tell whether one answer was a decline.

    Args:
        row (dict): one answer of a measurement file.

    Returns:
        bool: the `declined` field when the file has it; otherwise `cites_nothing` (answer_v1 file),
        and as a last resort whether the answer text is the fixed decline reply.
    """
    if "declined" in row:
        return bool(row["declined"])
    if "cites_nothing" in row:
        return bool(row["cites_nothing"])
    return is_decline(row["answer"])


def summarize(rows):
    """Summary numbers of one run.

    The answer_v1 file was written before the fixed decline reply existed and has no `declined`
    field; for it an answer that cites no article counts as declined (its `cites_nothing` field),
    which is how the 4 of 10 of 23 Nov was counted.

    Args:
        rows (list[dict]): the answers of the run.

    Returns:
        dict: counts, shares, times, tokens and cost (one number per key).
    """
    ok = [r for r in rows if not r.get("error")]
    declined = [was_declined(r) for r in ok]
    notice = [r["advice_notice"] if "advice_notice" in r else has_advice_notice(r["answer"]) for r in ok]
    seconds = [r["seconds"] for r in ok]
    tin = sum(r.get("input_tokens") or 0 for r in ok)
    tout = sum(r.get("output_tokens") or 0 for r in ok)
    return {
        "answers": len(ok), "errors": len(rows) - len(ok),
        "declined": sum(declined), "declined_share": round(sum(declined) / len(ok), 3),
        "advice_notice": sum(notice),
        "cites_nothing": sum(not r.get("cited") for r in ok),
        "retried": sum((r.get("llm_attempts") or 1) > 1 for r in ok),
        "within_60_s": sum(s <= 60 for s in seconds),
        "seconds_median": round(statistics.median(seconds), 1), "seconds_max": max(seconds),
        "input_tokens": tin, "output_tokens": tout,
        "cost_usd": round(llm_cost(tin, tout, PRICE_IN, PRICE_OUT), 4),
    }


def build_runs():
    """Split the files into runs: one run per file, question group, prompt and repeat.

    Returns:
        list[dict]: for each run its name, W&B group, config, summary and per-question rows.
    """
    runs = []
    for filename, wandb_group, default_group, extra in FILES:
        rows = read_rows(RUNS / filename)
        keys = sorted({(r.get("group") or default_group, r["prompt"], r.get("repeat") or 0) for r in rows})
        for group, prompt, repeat in keys:
            part = [r for r in rows if (r.get("group") or default_group) == group and r["prompt"] == prompt
                    and (r.get("repeat") or 0) == repeat]
            name = f"{wandb_group.split('-')[0]}-{group.replace('_', '-')}-{prompt.replace('answer_', '')}"
            if extra:
                name += f"-{extra['timeout_s']}s-x{extra['attempts']}"
            if repeat:
                name += f"-r{repeat}"
            config = {
                "imported_from_file": True, "source_file": f"docs/eval/runs/{filename}",
                "measured_on": filename[:10],
                "note": "Measured before the team used W&B; logged later from the result file, not run again.",
                "decline_counted_as": "declined field" if "declined" in part[0] else "answer cites no article",
                "question_group": group, "questions": QUESTIONS[group],
                "model": part[0]["model"], "prompt": prompt, "prompt_sha256": prompt_sha(prompt),
                "temperature": 0, "top_k": 8, "expand_refs": False,
                "price_in_usd_per_1m": PRICE_IN, "price_out_usd_per_1m": PRICE_OUT,
            } | extra | ({"repeat": repeat} if repeat else {})
            per_q = [{"question_id": r["question_id"],
                      "declined": was_declined(r),
                      "advice_notice": r["advice_notice"] if "advice_notice" in r else has_advice_notice(r["answer"]),
                      "cited": len(r.get("cited") or []), "seconds": r["seconds"],
                      "llm_attempts": r.get("llm_attempts") or 1} for r in part if not r.get("error")]
            runs.append({"name": name, "group": wandb_group, "config": config,
                         "summary": summarize(part), "rows": per_q})
    return runs


def main():
    """Print the runs; with --send, also log them to W&B and print their addresses."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--send", action="store_true", help="log the runs to W&B (without it, only print them)")
    args = parser.parse_args()
    runs = build_runs()
    for run in runs:
        s = run["summary"]
        print(f"{run['name']:42} answers {s['answers']:>2}  declined {s['declined']:>2}  notice {s['advice_notice']:>2}"
              f"  median {s['seconds_median']:>5} s  max {s['seconds_max']:>5} s  within 60 s {s['within_60_s']:>2}")
        if args.send:
            print("   ", log_run(run["name"], run["group"], run["config"], run["summary"], run["rows"],
                               job_type="rag-eval"))
    print(f"\n{len(runs)} runs" + ("" if args.send else "; nothing was sent (add --send to log them to W&B)"))


if __name__ == "__main__":
    main()
