"""Final evaluation: the RAG baseline (E1) and the final pipeline on the test set, 3 runs each (EN-49).

Added by ekindenizozturk for CHUNKY-240 (EN-49), 25 Dec 2026. Both systems answer the 40 questions of
eval-set-v2 (D2: 30 in scope, 10 out of scope; the question file of E12) with the code of this commit:

- baseline: the RAG pipeline of E1: prompt `answer_v1`, no reference expansion; everything else as in
  `config/rag.yaml` (bge-m3 hybrid retrieval, top 8, gpt-oss-120b, temperature 0, 60 s limit);
- final: `config/rag.yaml` as it is (prompt `answer_v5`, one-hop reference expansion).

A clarifying first reply gets the scripted reply of E12 (S06, S12, S18) for both systems. Answers are scored
by `tests/baseline/eval.py` with judge rubric v2 (Claude Opus 5.5, pass at 0.7). The summary gives, per system,
the correct share of the 30 in-scope questions as mean ± std over the runs, the share of in-scope answers that
name a supporting article (counted over the replies that answer: a clarifying question is the behaviour of US-12,
not a missing citation, and a wrong decline is counted on its own), the clarifying questions and wrong declines,
the out-of-scope questions declined and the median response time.

Usage (from the repository root, `.venv` active, Vertex AI login, ANTHROPIC_API_KEY set):
    python src/run_testset.py --smoke              # 2 questions per system, 1 run, no judge, nothing kept
    python src/run_testset.py --runs 3             # full run; a stopped run continues where it stopped
    python src/run_testset.py --resummarise        # rewrite the summary files from the saved answers and scores
    add --no-wandb to skip logging, --no-judge to generate only.
"""
import argparse
import copy
import json
import os
import statistics
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

RUNS_DIR = ROOT / "docs" / "eval" / "runs"
QUESTIONS = RUNS_DIR / "2026-12-05_E12_final_questions.json"   # eval-set-v2, as scored in E12
EVAL_PY = ROOT / "tests" / "baseline" / "eval.py"
JUDGE, RUBRIC, THRESHOLD = "claude-opus-5-5", "v2", 0.7
SCRIPTED = {"S06": "Otomobil", "S12": "C sınıfı, kamyon", "S18": "İlk kez dolduruyorum"}  # as in E12
SYSTEMS = {
    "baseline": {"prompt": "answer_v1", "expand_refs": False},
    "final": {},  # config/rag.yaml unchanged
}
GROUP = "final-evaluation"


def system_config(cfg, name):
    c = copy.deepcopy(cfg)
    over = SYSTEMS[name]
    if "prompt" in over:
        c["generation"]["prompt"] = over["prompt"]
    if "expand_refs" in over:
        c["retrieval"]["expand_refs"] = over["expand_refs"]
    return c


def chunk_to_key(chunk_id):
    from run_stress import chunk_to_key as f
    return f(chunk_id)


def answer_all(questions, cfg, embedder, index, out_path, runs):
    """Answer each (run, question) not yet in out_path; a clarifying first reply gets the scripted reply."""
    from chunky.answer import answer
    from chunky.clarify import answer_action

    done = set()
    if out_path.exists():
        done = {(r["run"], r["id"]) for r in map(json.loads, out_path.read_text(encoding="utf-8").splitlines())}
    with open(out_path, "a", encoding="utf-8") as f:
        for run in range(1, runs + 1):
            for q in questions:
                if (run, q["id"]) in done:
                    continue
                row = {"run": run, "id": q["id"]}
                try:
                    first = answer(q["question"], embedder, index, cfg)
                    final, seconds = first, first["seconds"]
                    t_in, t_out = first["input_tokens"] or 0, first["output_tokens"] or 0
                    row |= {"first_answer": first["answer"], "clarifying": first["clarifying"],
                            "first_action": answer_action(first["answer"], first["declined"])}
                    if first["clarifying"] and q["id"] in SCRIPTED:
                        history = [{"role": "user", "content": q["question"]},
                                   {"role": "assistant", "content": first["answer"]}]
                        final = answer(SCRIPTED[q["id"]], embedder, index, cfg, history=history)
                        seconds += final["seconds"]
                        t_in += final["input_tokens"] or 0
                        t_out += final["output_tokens"] or 0
                        row["scripted_reply"] = SCRIPTED[q["id"]]
                    row |= {"answer": final["answer"], "citations": [k for k in map(chunk_to_key, final["cited"]) if k],
                            "cited": final["cited"], "retrieved": first["retrieved"], "declined": final["declined"],
                            "pred_in_scope": not final["declined"],
                            "action": answer_action(final["answer"], final["declined"]),
                            "latency_s": round(seconds, 1), "input_tokens": t_in, "output_tokens": t_out,
                            "model": final["model"], "prompt": final["prompt"]}
                except Exception as e:  # keep going; the error is part of the result
                    row |= {"answer": "", "citations": [], "pred_in_scope": None, "parse_ok": False,
                            "error": f"{type(e).__name__}: {e}"}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                print(f"  run {run} {q['id']}: {row.get('latency_s', 'error')} s, {row.get('action')}")


def score(results, scores):
    if scores.exists():
        print("  exists, not re-scored:", scores.relative_to(ROOT))
        return
    cmd = [sys.executable, str(EVAL_PY), "--questions", str(QUESTIONS), "--results", str(results),
           "--judge", JUDGE, "--rubric", RUBRIC, "--out", str(scores)]
    env = os.environ | {"DEEPEVAL_TELEMETRY_OPT_OUT": "YES"}
    p = subprocess.run(cmd, cwd=EVAL_PY.parent, env=env, capture_output=True, text=True)
    print(p.stdout[-2500:], p.stderr[-1500:])
    p.check_returncode()


def summarise(questions, results, scores):
    import pandas as pd

    qs = {q["id"]: q for q in questions}
    res = pd.DataFrame([json.loads(l) for l in results.read_text(encoding="utf-8").splitlines()])
    sc = pd.read_csv(scores, encoding="utf-8-sig")
    sc["key"] = sc["run"].astype(str) + "|" + sc["id"]
    res["key"] = res["run"].astype(str) + "|" + res["id"]
    df = res.merge(sc[["key", "judge_score"]], on="key", how="left")
    df["scope"] = df["id"].map(lambda i: qs[i]["scope"])
    df["supporting"] = df.apply(lambda r: bool(set(qs[r["id"]]["gold_articles"]) & set(r.get("citations") or [])), axis=1)
    ins, oos = df[df.scope == "in"], df[df.scope == "out"]
    per_run = ins.groupby("run").apply(lambda g: int((g.judge_score >= THRESHOLD).sum()))
    oos_run = oos.groupby("run").apply(lambda g: int(g.declined.fillna(False).astype(bool).sum()))
    # changed: ekindenizozturk, 25 Dec 2026: a reply that asks (US-12) or declines is not an answer without a source;
    # supporting share is over the replies that answer. was: over all 30 in-scope replies.
    ins = ins.assign(asks=ins.action.isin(["ask"]), wrong_decline=ins.declined.fillna(False).astype(bool))
    answers = ins[~ins.asks & ~ins.wrong_decline]
    sup_run = answers.groupby("run").apply(lambda g: int(g.supporting.sum()))
    ans_run = answers.groupby("run").size()
    n_in, n_out = ins.id.nunique(), oos.id.nunique()
    std = lambda s: round(statistics.stdev(s), 2) if len(s) > 1 else 0.0  # noqa: E731
    return {
        "runs": int(df.run.nunique()), "errors": int(df.get("error", pd.Series(dtype=str)).notna().sum()),
        "correct_per_run": [int(x) for x in per_run], "correct_mean": round(float(per_run.mean()), 2), "correct_std": std(per_run.tolist()),
        "correct_share_mean": round(float(per_run.mean()) / n_in, 3), "in_scope": n_in,
        "judge_score_mean": round(float(ins.judge_score.mean()), 3),
        "supporting_per_run": [int(x) for x in sup_run], "answers_per_run": [int(x) for x in ans_run],
        "supporting_share_mean": round(float(sup_run.sum()) / float(ans_run.sum()), 3),
        "answers_without_supporting_article": sorted(f"{r.run}:{r.id}" for r in answers[~answers.supporting].itertuples()),
        "clarifying_questions": sorted(f"{r.run}:{r.id}" for r in ins[ins.asks].itertuples()),
        "in_scope_wrongly_declined": sorted(f"{r.run}:{r.id}" for r in ins[ins.wrong_decline].itertuples()),
        "oos_declined_per_run": [int(x) for x in oos_run], "oos_declined_mean": round(float(oos_run.mean()), 2), "out_of_scope": n_out,
        "seconds_median": float(df.latency_s.median()), "seconds_p95": float(df.latency_s.quantile(0.95)),
        "over_60_s": int((df.latency_s > 60).sum()),
        "in_scope_correct_every_run": sorted(ins.groupby("id").judge_score.min().loc[lambda s: s >= THRESHOLD].index),
        "in_scope_wrong_every_run": sorted(ins.groupby("id").judge_score.max().loc[lambda s: s < THRESHOLD].index),
    }, df


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--systems", nargs="+", default=list(SYSTEMS), choices=list(SYSTEMS))
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--no-wandb", action="store_true")
    ap.add_argument("--resummarise", type=str, nargs="?", const="2026-12-25",
                    help="rewrite the summary files of that date from its answers and scores; no model or W&B call")
    a = ap.parse_args(argv)
    if a.resummarise:
        questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
        for name in a.systems:
            prefix = RUNS_DIR / f"{a.resummarise}_testset_{name}"
            path = Path(f"{prefix}_summary.json")
            old = json.loads(path.read_text(encoding="utf-8"))
            old["summary"], _ = summarise(questions, Path(f"{prefix}_results.jsonl"), Path(f"{prefix}_scores.csv"))
            path.write_text(json.dumps(old, ensure_ascii=False, indent=2), encoding="utf-8")
            print(name, json.dumps(old["summary"], ensure_ascii=False))
        return
    if not a.smoke and not a.no_judge and not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set")

    from chunky.index import Embedder, load_config, load_index
    cfg = load_config()
    e = cfg["embedding"]
    embedder, index = Embedder(e["model"], e["revision"], e["max_tokens"]), load_index()
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    if a.smoke:
        questions = [q for q in questions if q["scope"] == "in"][:1] + [q for q in questions if q["scope"] == "out"][:1]
    day = date.today().isoformat()
    overview = {}
    for name in a.systems:
        c = system_config(cfg, name)
        print(f"== {name}: prompt {c['generation']['prompt']}, expand_refs {c['retrieval'].get('expand_refs')}")
        prefix = RUNS_DIR / f"{day}_{'smoke_' if a.smoke else ''}testset_{name}"
        results, scores = Path(f"{prefix}_results.jsonl"), Path(f"{prefix}_scores.csv")
        answer_all(questions, c, embedder, index, results, 1 if a.smoke else a.runs)
        if a.smoke:
            for r in map(json.loads, results.read_text(encoding="utf-8").splitlines()):
                print(f"\n--- {r['id']} ({r.get('action')}, {r.get('latency_s')} s)\n{r.get('answer', '')[:500]}")
            results.unlink()
            continue
        if a.no_judge:
            continue
        score(results, scores)
        summary, df = summarise(questions, results, scores)
        overview[name] = summary
        settings = {"system": name, "prompt": c["generation"]["prompt"], "expand_refs": c["retrieval"].get("expand_refs"),
                    "model": c["generation"]["model"], "temperature": c["generation"]["temperature"],
                    "top_k": c["retrieval"]["top_k"], "sparse_weight": c["retrieval"]["sparse_weight"],
                    "timeout_s": c["generation"].get("timeout_s"), "questions": str(QUESTIONS.relative_to(ROOT)),
                    "runs": a.runs, "judge": JUDGE, "rubric": RUBRIC, "threshold": THRESHOLD, "scripted_replies": SCRIPTED}
        Path(f"{prefix}_summary.json").write_text(json.dumps({"settings": settings, "summary": summary},
                                                             ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(summary, ensure_ascii=False, indent=1))
        if not a.no_wandb:
            from chunky.tracking import log_run
            url = log_run(f"final-eval-{name}", GROUP, settings,
                          {k: v for k, v in summary.items() if isinstance(v, (int, float)) and not isinstance(v, bool)},
                          df.drop(columns=[c for c in ("retrieved", "cited", "first_answer") if c in df]).to_dict(orient="records"),
                          job_type="rag-eval")
            print("W&B:", url)
    if a.smoke:
        print("\nsmoke run: nothing kept")
    elif overview:
        keys = ["correct_per_run", "correct_mean", "correct_std", "judge_score_mean", "supporting_share_mean",
                "oos_declined_per_run", "seconds_median", "over_60_s", "in_scope_wrong_every_run"]
        import pandas as pd
        print("\n" + pd.DataFrame({n: {k: s[k] for k in keys} for n, s in overview.items()}).to_string())


if __name__ == "__main__":
    main()
