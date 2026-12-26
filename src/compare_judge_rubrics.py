"""Compare the judge rubrics v1 and v2 with a person's verdicts on the E12 answers (judge check).

Added by ekindenizozturk, 23 Dec 2026. Feedback on the beta run: a person checking the answers by hand
saw more correct answers than the judge (TC-02-6: 11 of 15 agree, every disagreement a short answer
the person accepts). Rubric v2 of `tests/baseline/eval.py` scores the case the question asks about.

Two sets of verdicts:
- tuning: the 15 answers of TC-02-6 (`2026-12-05_E12_tc0206.csv`); v2 was written after reading
  the four disagreements, so agreement here is expected to rise and proves little on its own.
- holdout: the other 15 in-scope answers (`2026-12-05_E12_judge_holdout_labels.csv`), marked by a
  person without any judge score. They must be committed before the v2 scores exist, and this
  script refuses to run if the file is not committed or a verdict is empty.

No model is called: the judge runs before, through eval.py.

Usage (from the repository root, `.venv` active):
    python src/compare_judge_rubrics.py \
        --v1 docs/eval/runs/2026-12-05_E12_final_scores.csv \
        --v2 docs/eval/runs/2026-12-23_judge_v2_E12_final_scores.csv
    add --no-wandb to skip logging.
"""
import argparse
import csv
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "docs" / "eval" / "runs"
TUNING = RUNS / "2026-12-05_E12_tc0206.csv"
HOLDOUT = RUNS / "2026-12-05_E12_judge_holdout_labels.csv"
THRESHOLD = 0.7
GROUP = "judge-check"


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def committed(path):
    """Return True when the file is tracked and has no uncommitted change."""
    rel = str(Path(path).resolve().relative_to(ROOT))
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT,
                             capture_output=True).returncode == 0
    dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    return tracked and not dirty


def in_scope_scores(path):
    """Map question id -> judge score for the in-scope rows of an eval.py score file."""
    return {r["id"]: float(r["judge_score"]) for r in read_csv(path)
            if r["scope"] == "in" and r.get("judge_score") not in (None, "", "nan")}


def verdicts(path):
    """Map question id -> True (correct) / False (incorrect) from a verdict file."""
    out = {}
    for r in read_csv(path):
        v = (r.get("human_verdict") or "").strip().lower()
        if v not in ("correct", "incorrect"):
            sys.exit(f"{path.name}: {r['id']} has no verdict (write correct or incorrect)")
        out[r["id"]] = v == "correct"
    return out


def agreement(scores, human, threshold=THRESHOLD):
    """Count where judge (score >= threshold) and person agree, and list the disagreements."""
    ids = sorted(human)
    missing = [i for i in ids if i not in scores]
    if missing:
        sys.exit(f"no judge score for {', '.join(missing)}")
    dis = [{"id": i, "score": scores[i], "person": "correct" if human[i] else "incorrect"}
           for i in ids if (scores[i] >= threshold) != human[i]]
    return {"n": len(ids), "agree": len(ids) - len(dis), "disagreements": dis}


def threshold_table(scores, human):
    return {f"{t / 10:.1f}": agreement(scores, human, t / 10 - 1e-9)["agree"] for t in range(1, 10)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--v1", type=Path, required=True, help="eval.py scores with rubric v1")
    ap.add_argument("--v2", type=Path, required=True, help="eval.py scores with rubric v2")
    ap.add_argument("--no-wandb", action="store_true")
    a = ap.parse_args(argv)

    if not committed(HOLDOUT):
        sys.exit(f"{HOLDOUT.name} is not committed: commit the verdicts before comparing")
    sets = {"tuning": verdicts(TUNING), "holdout": verdicts(HOLDOUT)}
    sets["all"] = {**sets["tuning"], **sets["holdout"]}
    s1, s2 = in_scope_scores(a.v1), in_scope_scores(a.v2)

    result = {"date": date.today().isoformat(), "threshold": THRESHOLD,
              "v1_file": str(a.v1), "v2_file": str(a.v2), "rubrics": {}}
    for name, scores in (("v1", s1), ("v2", s2)):
        correct = sum(s >= THRESHOLD for s in scores.values())
        result["rubrics"][name] = {
            "correct": correct, "in_scope": len(scores), "correct_rate": round(correct / len(scores), 3),
            "at_threshold_exactly": sorted(i for i, s in scores.items() if s == THRESHOLD),
            "agreement": {k: agreement(scores, h) for k, h in sets.items()},
            "threshold_table_all": threshold_table(scores, sets["all"]),
        }
    persons = sum(sets["all"].values())
    result["person_correct"] = {"correct": persons, "n": len(sets["all"])}
    result["changed"] = sorted(
        ({"id": i, "v1": s1[i], "v2": s2[i]} for i in s2 if i in s1 and (s1[i] >= THRESHOLD) != (s2[i] >= THRESHOLD)),
        key=lambda x: x["id"])

    out = RUNS / f"{result['date']}_judge_v1_vs_v2_E12.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    for name in ("v1", "v2"):
        r = result["rubrics"][name]
        ag = r["agreement"]
        print(f"{name}: {r['correct']}/{r['in_scope']} correct ({r['correct_rate']:.2f}); agreement "
              f"tuning {ag['tuning']['agree']}/{ag['tuning']['n']}, holdout {ag['holdout']['agree']}/{ag['holdout']['n']}, "
              f"all {ag['all']['agree']}/{ag['all']['n']}; exactly 0.7: {', '.join(r['at_threshold_exactly']) or '-'}")
        for d in ag["all"]["disagreements"]:
            print(f"    {d['id']}: judge {d['score']}, person {d['person']}")
    print(f"person: {persons}/{len(sets['all'])} correct")
    print("changed pass/fail v1 -> v2:", ", ".join(f"{c['id']} {c['v1']}->{c['v2']}" for c in result["changed"]) or "-")
    print("written:", out.relative_to(ROOT))

    if not a.no_wandb:
        sys.path.insert(0, str(ROOT / "src"))
        from chunky.tracking import log_run
        summary = {"person_correct": persons}
        for name in ("v1", "v2"):
            r = result["rubrics"][name]
            summary[f"{name}_correct"] = r["correct"]
            summary[f"{name}_correct_rate"] = r["correct_rate"]
            for k in ("tuning", "holdout", "all"):
                summary[f"{name}_agree_{k}"] = r["agreement"][k]["agree"]
        rows = [{"id": i, "set": "tuning" if i in sets["tuning"] else "holdout",
                 "person": "correct" if sets["all"][i] else "incorrect",
                 "v1": s1.get(i), "v2": s2.get(i)} for i in sorted(sets["all"])]
        url = log_run("judge-v1-vs-v2-E12", GROUP,
                      {"threshold": THRESHOLD, "judge": "claude-opus-5-5", "answers": "E12 final, in scope",
                       "v1_file": str(a.v1), "v2_file": str(a.v2)},
                      summary, rows, job_type="judge-check")
        print("W&B:", url)

if __name__ == "__main__":
    main()
