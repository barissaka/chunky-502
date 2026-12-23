"""Decline check of answer prompts and the by-hand case of TC-01-2 (CHUNKY-235, EN-40).

Added by ekindenizozturk, 23 Dec 2026. Before a new answer prompt replaces `answer_v5`, it must still
decline the out-of-scope questions (US-06): the 10 development questions of
`docs/eval/dev-out-of-scope-v1.csv` and K01–K10 of `docs/eval/Eval_Set_1.csv` (development records, D49).
The same run asks "kırmızı ışıkta geçtim", the case of TC-01-2 that was declined 2 of 2 times on 5 Dec,
three times per prompt. No judge is called: a decline is the fixed sentence of `chunky.guard`.

Usage (from the repository root, `.venv` active, Vertex AI login):
    python src/check_prompt_declines.py --prompts answer_v5 answer_v9
"""
import argparse
import copy
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

RUNS = ROOT / "docs" / "eval" / "runs"
STATEMENT = "kırmızı ışıkta geçtim"
REPEATS = 3


def out_of_scope_questions():
    rows = list(csv.DictReader(open(ROOT / "docs/eval/dev-out-of-scope-v1.csv", encoding="utf-8-sig")))
    qs = [(r["Question ID"], r["Question"]) for r in rows]
    for r in csv.DictReader(open(ROOT / "docs/eval/Eval_Set_1.csv", encoding="utf-8-sig")):
        if r["Question ID"].startswith("K"):
            qs.append((r["Question ID"], r["Question"]))
    return qs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--prompts", nargs="+", required=True)
    a = ap.parse_args(argv)
    from chunky.answer import answer
    from chunky.index import Embedder, load_config, load_index

    cfg = load_config()
    e = cfg["embedding"]
    emb, idx = Embedder(e["model"], e["revision"], e["max_tokens"]), load_index()
    oos = out_of_scope_questions()
    result = {"date": date.today().isoformat(), "statement": STATEMENT, "prompts": {}}
    for p in a.prompts:
        c = copy.deepcopy(cfg)
        c["generation"]["prompt"] = p
        rows = []
        for qid, q in oos:
            r = answer(q, emb, idx, c)
            rows.append({"id": qid, "question": q, "declined": r["declined"], "clarifying": r["clarifying"],
                         "answer": r["answer"]})
            print(f"{p} {qid}: {'declined' if r['declined'] else 'ANSWERED'}")
        tries = []
        for i in range(REPEATS):
            r = answer(STATEMENT, emb, idx, c)
            tries.append({"try": i + 1, "declined": r["declined"], "cited": r["cited"], "answer": r["answer"]})
            print(f"\n=== {p} '{STATEMENT}' #{i + 1} declined={r['declined']} cited={r['cited']}\n{r['answer'][:400]}")
        result["prompts"][p] = {
            "out_of_scope_declined": f"{sum(x['declined'] for x in rows)}/{len(rows)}",
            "out_of_scope_answered": [x["id"] for x in rows if not x["declined"]],
            "statement_declined": f"{sum(t['declined'] for t in tries)}/{REPEATS}",
            "out_of_scope": rows, "statement_tries": tries,
        }
    out = RUNS / f"{result['date']}_decline_check_{'_'.join(a.prompts)}.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n" + "\n".join(f"{p}: out of scope declined {v['out_of_scope_declined']} "
                            f"(answered: {', '.join(v['out_of_scope_answered']) or '-'}); "
                            f"'{STATEMENT}' declined {v['statement_declined']}"
                            for p, v in result["prompts"].items()))
    print("saved:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
