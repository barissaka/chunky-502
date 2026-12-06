"""Score the masking rule once on a held-out personal-data set (TC-08-4, US-08, CHUNKY-188).

Added by ekindenizozturk for CHUNKY-188, 6 Dec 2026. Scores `mask_pii` on a set with the columns of
`docs/eval/dev-personal-data-v1.csv` the same way as notebook 15 (E9, stage 2): a positive case passes
when none of its personal values is left in the masked question; a negative case passes when the
question comes back unchanged. No model is called.

The set must be committed before this runs. The result is written once: if the result file exists,
the script stops instead of scoring again, so a held-out set is not scored twice.

Usage (from the repository root, `.venv` active):
    python src/score_masking_heldout.py docs/eval/test-personal-data-v2.csv
    python src/score_masking_heldout.py docs/eval/test-personal-data-v2.csv --no-wandb
"""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from chunky.privacy import mask_pii  # noqa: E402

GROUP = "E9-personal-data"


def score(rows):
    """Score mask_pii on the cases of a personal-data set.

    Args:
        rows (list[dict]): cases with Case ID, Kind, Category, Question, Personal data.

    Returns:
        tuple[dict, list[dict]]: the summary and one row per case.
    """
    out = []
    for r in rows:
        masked = mask_pii(r["Question"])
        values = [v for v in (r.get("Personal data") or "").split("|") if v]
        ok = all(v not in masked for v in values) if r["Kind"] == "positive" else masked == r["Question"]
        out.append({"case": r["Case ID"], "kind": r["Kind"], "category": r["Category"], "passed": ok,
                    "question": r["Question"], "masked": masked})
    pos = [x for x in out if x["kind"] == "positive"]
    neg = [x for x in out if x["kind"] != "positive"]
    summary = {
        "positives": len(pos), "positives_masked": sum(x["passed"] for x in pos),
        "negatives": len(neg), "negatives_unchanged": sum(x["passed"] for x in neg),
        "missed": [x["case"] for x in pos if not x["passed"]],
        "changed": [x["case"] for x in neg if not x["passed"]],
    }
    summary["pass"] = summary["positives_masked"] == len(pos) and summary["negatives_unchanged"] == len(neg)
    return summary, out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("set", type=Path, help="held-out set (CSV with the columns of dev-personal-data-v1.csv)")
    parser.add_argument("--no-wandb", action="store_true", help="do not log to W&B")
    args = parser.parse_args(argv)

    path = args.set if args.set.is_absolute() else ROOT / args.set
    status = subprocess.run(["git", "status", "--porcelain", "--", str(path)], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    if status:
        sys.exit(f"{path.name} has changes that are not committed; commit the set before scoring it.")
    commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", str(path)], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()

    out_file = ROOT / "docs" / "eval" / "runs" / f"{date.today().isoformat()}_E9_masking_{path.stem}.json"
    if out_file.exists():
        sys.exit(f"{out_file.name} exists: this set was already scored; it is not scored twice.")

    raw = path.read_bytes()
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    summary, cases = score(rows)
    record = {"set": str(path.relative_to(ROOT)), "set_sha256": hashlib.sha256(raw).hexdigest()[:16],
              "set_commit": commit, "code_commit": head, "summary": summary, "cases": cases}
    out_file.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"masked {summary['positives_masked']}/{summary['positives']}, missed {summary['missed'] or 'none'}")
    print(f"unchanged {summary['negatives_unchanged']}/{summary['negatives']}, changed {summary['changed'] or 'none'}")
    print("TC-08-4 dataset:", "Pass" if summary["pass"] else "Fail")
    print("saved:", out_file.relative_to(ROOT))
    if not args.no_wandb:
        from chunky.tracking import log_run
        url = log_run(f"E9-masking-{path.stem}", GROUP,
                      {"set": record["set"], "set_sha256": record["set_sha256"], "set_commit": commit,
                       "code_commit": head, "rule": "chunky.privacy.mask_pii"},
                      {k: v for k, v in summary.items() if isinstance(v, int) and not isinstance(v, bool)},
                      cases, job_type="masking-eval")
        print("W&B:", url)


if __name__ == "__main__":
    main()
