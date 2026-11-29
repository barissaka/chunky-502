# E4: Reranker on the hybrid-retrieval candidates

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-11-29 | Özge Çalışkan | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
Does a reranker put the supporting articles higher among the hybrid-retrieval candidates, so that 5 articles instead of 8 can be sent to the LLM without losing supporting articles? Compared against the baseline [E1](E1-baseline.md) (hybrid retrieval, top 8, no reranker), whose retrieval numbers come from [E2](E2-retrieval-mode-and-k.md). Fewer articles in the prompt should shorten the answer time (median 26.6 s in E1) and leave the model fewer unrelated articles to cite (citation precision 0.62 in E1).

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group `E4-reranker`.
- Notebook: [`notebooks/09_reranker_experiment.ipynb`](../../notebooks/09_reranker_experiment.ipynb); results file [`docs/eval/runs/2026-11-29_E4_reranker_retrieval.json`](../../docs/eval/runs/2026-11-29_E4_reranker_retrieval.json).
- Evaluation set: [`docs/eval/trial_in_scope_10.csv`](../../docs/eval/trial_in_scope_10.csv), the 10 development questions (23 supporting articles), as in E2. The 30 fixed test questions are not used for this choice.
- Prompt: none in stage 1 (retrieval only); [`prompts/answer_v3.txt`](../../prompts/answer_v3.txt) in stage 2.

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Reranker | none (baseline); `BAAI/bge-reranker-v2-m3` (cross-encoder); `Qwen/Qwen3-Reranker-0.6B` (LLM reranker) | none |
| Candidates retrieved before reranking (N) | 20, 30 | — (best with a reranker: 20) |
| Articles kept after reranking (k) | 5, 8 | 8, without a reranker (unchanged) |

Fixed: `BAAI/bge-m3` (same revision as E1), hybrid score with `sparse_weight` = 0.3, numpy index of 472 chunks, at most 1,024 tokens per (question, article) pair for the reranker (longer articles are truncated). Both rerankers run locally on the CPU of the host laptop (16 logical cores); revisions: bge-reranker-v2-m3 `953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e`, Qwen3-Reranker-0.6B `e61197ed45024b0ed8a2d74b80b4d909f1255473`.

**Selection rule (set before the runs):** the reranker and N are chosen on their k = 5 results: highest article recall@5, ties broken by MRR@5, then by reranking time. Then k = 5 is adopted if its article recall@5 is at least the baseline's article recall@8 (0.92); otherwise k = 8 is adopted if its article recall@8 is above the baseline's; otherwise no reranker is adopted.

Added during the run, before the quality results were read: a configuration is adopted only if the reranking time keeps the full answer within 60 seconds (US-11 and the Sprint 3 Definition of Done). The first rule used time only to break ties; the reranking times printed during the run showed that the charter's response-time requirement had to be part of the rule.

**Search method and runs:**
- Stage 1 (retrieval only): grid over the 8 combinations above plus the baseline, 9 runs. Retrieval and reranking are deterministic, so each combination is run once.
- Stage 2 (answers): planned as the baseline and the adopted configuration answering the 10 questions with gpt-oss-120b, 3 times each (6 runs, 60 LLM calls). **Not run:** no configuration was adopted in stage 1, so there was nothing to compare with the baseline.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Stage | LLM calls | Tokens (estimate) | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| 1. Retrieval and reranking | 0 (local CPU) | — | $0.00 | $0.00 (about 25 minutes of CPU time for both rerankers) |
| 2. Answers | 60 (10 questions × 3 repeats × 2 configurations) | 469k input, 55k output | $0.06 | $0.00 (not run) |
| **Budget, with a margin of 3× for debugging and repeated runs** | | | **$0.20** | |

How the estimate is made: E1 used on average 7,816 input and 920 output tokens per question. gpt-oss-120b on Vertex AI (managed API) costs $0.09 per 1M input tokens and $0.36 per 1M output tokens (price checked on 29 Nov 2026), so one question costs about $0.0010 (7,816 × $0.09/1M + 920 × $0.36/1M). Sending 5 articles instead of 8 lowers the input tokens, so the stage 2 estimate is an upper bound for the reranked configuration. The notebook computes the actual cost of each run from its token counts (`cost_usd` in W&B); the total is checked against the Google Cloud billing report of project `di502-rag-chatbot`. The LLM judge of `eval.py` (Anthropic API) is not part of this budget.

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

| Configuration | Article recall@5 | Article recall@k | MRR@k | Precision@k | Articles found (of 23) | Reranking time per question, mean / max | W&B run |
|---|---|---|---|---|---|---|---|
| **Baseline: hybrid, k = 8, no reranker** | 0.79 | **0.92** | 0.76 | 0.25 | **20** | — (retrieval 0.2 s) | [h2u5jnqo](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/h2u5jnqo) |
| bge-reranker-v2-m3, N = 20, k = 5 | **0.86** | 0.86 | 0.82 | 0.36 | 18 | 43.2 s / 48.4 s | [68cehcjk](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/68cehcjk) |
| bge-reranker-v2-m3, N = 20, k = 8 | 0.86 | 0.89 | 0.82 | 0.24 | 19 | 43.2 s / 48.4 s | [ptetet0b](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/ptetet0b) |
| bge-reranker-v2-m3, N = 30, k = 5 | 0.83 | 0.83 | **0.86** | 0.36 | 18 | 66.4 s / 72.2 s | [tbx3ymza](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/tbx3ymza) |
| bge-reranker-v2-m3, N = 30, k = 8 | 0.83 | 0.92 | 0.86 | 0.25 | 20 | 66.4 s / 72.2 s | [gy7ymwo3](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/gy7ymwo3) |
| Qwen3-Reranker-0.6B, N = 20, k = 5 | 0.73 | 0.73 | 0.64 | 0.32 | 16 | 77.9 s / 83.2 s | [flf3tw89](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/flf3tw89) |
| Qwen3-Reranker-0.6B, N = 20, k = 8 | 0.73 | 0.73 | 0.64 | 0.20 | 16 | 77.9 s / 83.2 s | [pl103j51](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/pl103j51) |
| Qwen3-Reranker-0.6B, N = 30, k = 5 | 0.71 | 0.71 | 0.64 | 0.30 | 15 | 117.6 s / 123.5 s | [mvsqf6w0](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/mvsqf6w0) |
| Qwen3-Reranker-0.6B, N = 30, k = 8 | 0.71 | 0.73 | 0.64 | 0.20 | 16 | 117.6 s / 123.5 s | [kvl7wcms](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/kvl7wcms) |

The baseline reproduces E2 (article recall@5 0.79, article recall@8 0.92, 20 of 23 articles, MRR 0.76). Recall@k (hit rate) is 1.00 for the baseline and every bge-reranker-v2-m3 configuration and 0.90 for every Qwen3-Reranker-0.6B configuration (S28: neither KTK-m66 nor SKUTER-m5 in the top k). Retrieval and reranking are deterministic, so each configuration was run once (std 0). With 10 questions and 23 articles, one article more or less changes the mean article recall by 0.025 to 0.10, so differences of one or two articles are not conclusive.

bge-reranker-v2-m3 (N = 20) moved the first supporting article to rank 1 in S01 and S13, brought MUAYENE-m14 (S09) and KTK-m45 and SAĞLIK-m4 (S20) into the top 5, and pushed KTK-m118 (S14) out of the top 5.

| Failure cause (best k = 5 configuration: bge-reranker-v2-m3, N = 20) | Articles | % of misses |
|---|---|---|
| Not among the 20 candidates, so no reranker can recover it: KTK-m36 (S14, S25), KTY-m100 (S25); both are relevant only through another article that refers to them | 3 | 60% |
| Among the candidates but ranked below 5 by the reranker: KTK-m118 (S14), KTY-m90 (S20) | 2 | 40% |

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
bge-reranker-v2-m3 orders the candidates better than hybrid retrieval alone (article recall@5 0.86 against 0.79, MRR 0.82 to 0.86 against 0.76), but it does not meet the selection rule: with 5 articles it keeps 18 of the 23 supporting articles, two fewer than the baseline with 8, and with 8 articles it does not beat the baseline. It also adds 43 to 66 seconds per question on the host CPU, on top of a median full answer of 26.6 s in E1, so no configuration fits the 60-second limit. Qwen3-Reranker-0.6B ranks worse than the baseline and is slower. **Decision: no reranker** (AD-05 updated; `config/rag.yaml` keeps `rerank: false`).

Three of the five misses are articles that hybrid retrieval does not return even among 30 candidates (candidate recall@30 0.94), because the question does not name them and they matter only through a cross-reference. A reranker cannot fix this; the next experiment (E5) adds the articles referred to by the retrieved articles (one hop), the approach planned for questions that need several articles (CHUNKY-179). A reranker would be reconsidered only with a much faster setup (fewer candidates, shorter pairs, or a GPU), which is not planned for this project.
