# E11: Response time on the 40 questions and the model time limit (US-11)

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-11-24 | Barış Saka | deprecated |

Superseded by [E8](E8-error-handling.md) (2 Dec 2026), which tested the same two settings and 60 s × 1 with repeats and set the product value. This card keeps the first measurement.

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
US-11 asks that the full answer is on screen within one minute (AC2). Two questions: (1) how long does the pipeline take from question to full answer on the 40 questions of the evaluation set; (2) does a shorter time limit on the model request with one retry bring every answer under 60 s? Compared against the setting of the baseline pipeline [E1](E1-baseline.md): the model request waits up to 180 s and is tried once.

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group [`E11-response-time`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E11-response-time) (2 runs; the baseline run is `E11-eval-set-1-v3-180s-x1`). Measured on 24 Nov 2026, before the team used W&B, and logged on 5 Dec 2026 from the result files with [`src/import_past_runs_to_wandb.py`](../../src/import_past_runs_to_wandb.py); each run says so in its config.
- Notebook: [`notebooks/08_response_time.ipynb`](../../notebooks/08_response_time.ipynb); results `docs/eval/runs/2026-11-24_response_time.jsonl` and `2026-11-24_response_time_with_retry.jsonl`.
- Code: `call_llm` in [`src/chunky/answer.py`](../../src/chunky/answer.py) (`timeout_s`, `attempts`).
- Evaluation set: [`docs/eval/Eval_Set_1.csv`](../../docs/eval/Eval_Set_1.csv), 40 questions, each asked once.
- Prompt: [`prompts/answer_v3.txt`](../../prompts/answer_v3.txt).

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Time limit of the model request × attempts (`timeout_s` × `attempts`) | 180 s × 1 (baseline), 25 s × 2 | not decided here; E8 set 60 s × 1 |

Fixed: the pipeline as it was on 24 Nov 2026 (bge-m3 hybrid retrieval, top 8, no reference expansion, gpt-oss-120b on Vertex AI, temperature 0, prompt `answer_v3`).

Metrics: answers within 60 s; median and longest time from question to full answer (search + model); retried calls; cost from the token counts.

**Search method and runs:** the 2 settings, one run of 40 questions each (2 runs, 80 model calls), no repeats.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Run | LLM calls | Tokens | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| 180 s × 1 | 40 | ≈ 382k input, 28k output | — (not estimated beforehand) | $0.044 (from token counts) |
| 25 s × 2 | 40 | ≈ 382k input, 27k output | — | $0.044 |

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

| Setting | Answers within 60 s (TC-11-2, target 40 of 40) | Median | Longest | Retried calls |
|---|---|---|---|---|
| 180 s × 1 (baseline) | 38 / 40 | 7.1 s | 83.3 s (S01); S25 75.1 s | — |
| 25 s × 2 | **40 / 40** | 6.5 s | 9.5 s | 0 / 40 |

The two slow answers of the first run were stalled model calls: an ordinary call took 5–11 s, and about 3 in 100 calls on 23–24 Nov took 65–125 s, with no link to the question or the answer length (S01 and S14 were also slow once in [E10](E10-decline-prompt.md)).

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
The pipeline answers in about 7 s; the risk for the one-minute target is the occasional stalled call at the provider, not the pipeline. With 25 s × 2 all 40 answers came within 60 s, but **no call stalled in that run, so the retry was never triggered**: the run shows that the shorter limit does no harm, not that the retry works. For that reason the product setting was put back to 180 s × 1 on 29 Nov (CHUNKY-191) and the decision was left open; [E8](E8-error-handling.md) then measured the limit with repeats, and `config/rag.yaml` now has `timeout_s: 60`.

Open points:
- **TC-11-2 on the current pipeline:** timed on 5 Dec 2026 with reference expansion (E5), prompt `answer_v5` (E6) and the 60 s limit (E8): 40 of 40 within 60 s, median 6.2 s, longest 9.6 s (`docs/eval/runs/2026-12-05_response_time_answer_v5_60s.jsonl`). This is a test of the product, not a new setting, so it is reported in the technical summary and not logged as an experiment run.
- **Limits:** one run per setting, no repeats; times depend on the provider's load at the time of the run.
