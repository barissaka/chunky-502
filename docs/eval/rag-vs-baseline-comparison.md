# RAG compared with the long-context baseline: 10 in-scope questions

The comparison covers the first RAG pipeline ([E1](../../Markdown%20Template/12-experiment-cards/E1-baseline.md)) and the long-context baseline ([E3](../../Markdown%20Template/12-experiment-cards/E3-claude-longcontext-baseline.md)) on the same 10 in-scope questions of the trial subset, scored by the same judge. Section 9 adds a second long-context model, DeepSeek V4.1 Flash on the Evren LLM API ([E7](../../Markdown%20Template/12-experiment-cards/E7-deepseek-evren-longcontext.md), EN-35). All values are taken from the three experiment cards.

## 1. Compared systems

| | Long-context baseline (E3) | First RAG pipeline |
|---|---|---|
| Generation model | claude-sonnet-5-5 | openai/gpt-oss-120b-maas |
| Retrieval | None: all six texts in the context | Retrieval over the six texts, then generation |
| Prompt | baseline_v1_system | answer_v1 |
| Questions | 10 in-scope (S01, S03, S09, S13, S14, S15, S20, S23, S25, S28) | The same 10 |
| Runs per question | 1 | 1 |
| Judge | claude-opus-5-5, pass at 0.7 | claude-opus-5-5, pass at 0.7 |
| Citation level | Article (paragraph matching also computed) | Article |

## 2. Overall result

| Metric | RAG | Baseline (E3) | Difference |
|---|---|---|---|
| Judge score (mean, 0–1) | 0.61 | 0.80 | -0.19 |
| Judge pass (≥ 0.7) | 5 / 10 | 8 / 10 | -3 questions |
| Cited-article precision | 0.68 | 0.51 | +0.17 |
| Cited-article recall | 0.68 | 0.92 | -0.24 |
| Cited-article F1 | 0.62 | 0.59 | +0.03 |
| Median response time, in-scope (s) | 26.6 | 17.7 | +8.9 (RAG about 1.5 times the baseline) |

**Observations**

1. The baseline scores higher: judge 0.80 against 0.61, and 8 of 10 answers pass against 5 of 10.
2. Four of the five RAG passes (S03, S13, S23, S28) are exactly at the threshold of 0.70.
3. RAG cites fewer extra articles (cited-article precision 0.68 against 0.51) but reaches fewer of the needed ones (cited-article recall 0.68 against 0.92). F1 is about equal (0.62 against 0.59). The cited-article figures count the articles named in the answer; they are not the retrieval recall of section 3.
4. The median response time on the in-scope questions is 26.6 s for RAG and 17.7 s for the baseline; the RAG mean is 29.5 s and its p95 is 62.1 s, so at least one RAG answer took more than 60 seconds (E1). The baseline mean over all 20 questions is 13.5 s (E3).

## 3. Retrieval recall of the RAG pipeline

Recall@k counts a question as a hit when at least one supporting article is among the k retrieved chunks (glossary of the charter); article recall@k is the share of supporting articles retrieved.

| Measure | k = 5 | k = 8 |
|---|---|---|
| Recall@k (hit rate) | 1.00 | 1.00 |
| Article recall@k, macro (mean over questions) | 0.79 | 0.92 |
| Article recall@k, micro (supporting articles retrieved) | 16 / 23 | 20 / 23 |

**Observations**

1. Every question gets at least one supporting article at k = 5. Article recall rises from 0.79 to 0.92 (macro) when k goes from 5 to 8; 4 more of the 23 supporting articles are retrieved.
2. Both figures come from the same run (E1): article recall@8 (0.92) is higher than the cited-article recall of the answers (0.68), so part of the loss happens after retrieval, in the answer. E1 also records 4 cited articles that were not retrieved (S13, S25) and 2 citations that name the wrong article (S13, S20).

## 4. By question type

| Type | n | Judge RAG | Judge baseline | Difference | Cited-article recall RAG | Cited-article recall baseline | Difference |
|---|---|---|---|---|---|---|---|
| Single article | 2 | 0.75 | 0.85 | -0.10 | 1.00 | 1.00 | 0.00 |
| Several articles of one text | 3 | 0.53 | 0.90 | -0.37 | 0.44 | 1.00 | -0.56 |
| Articles of several texts | 2 | 0.55 | 0.65 | -0.10 | 0.58 | 0.83 | -0.25 |
| Violation in the user's own words | 3 | 0.63 | 0.77 | -0.14 | 0.75 | 0.83 | -0.08 |

**Observations**

1. The baseline has the higher judge score in all four question types.
2. The judge gap is largest for several articles of one text (-0.37), where RAG cited-article recall is also lowest (0.44 against 1.00), although retrieval found 0.89 of their supporting articles at k = 8 (E1).
3. The gap is smallest for single-article and several-texts questions (-0.10 each). For single-article questions cited-article recall is equal (1.00).

## 5. By hop type

| Hop type | n | Judge RAG | Judge baseline | Difference | Cited-article recall RAG | Cited-article recall baseline | Difference |
|---|---|---|---|---|---|---|---|
| Single-hop | 3 | 0.73 | 0.87 | -0.14 | 1.00 | 1.00 | 0.00 |
| Parallel | 3 | 0.67 | 0.90 | -0.23 | 0.67 | 1.00 | -0.33 |
| Chain | 4 | 0.47 | 0.68 | -0.21 | 0.44 | 0.79 | -0.35 |

**Observations**

1. Single-hop questions have equal cited-article recall (1.00 in both systems) and the smallest judge gap (-0.14).
2. Parallel and chain questions have cited-article recall gaps of -0.33 and -0.35 and judge gaps of -0.23 and -0.21.
3. Chain is the lowest hop type in both systems on the judge score (RAG 0.47, baseline 0.68).

## 6. Per question

| ID | Judge RAG | Judge baseline | Difference | Pass RAG | Pass baseline | Cited-article recall RAG | Cited-article recall baseline |
|---|---|---|---|---|---|---|---|
| S01 | 0.80 | 0.70 | +0.10 | yes | yes | 1.00 | 1.00 |
| S03 | 0.70 | 1.00 | -0.30 | yes | yes | 1.00 | 1.00 |
| S09 | 0.60 | 0.90 | -0.30 | no | yes | 0.50 | 1.00 |
| S13 | 0.70 | 0.90 | -0.20 | yes | yes | 0.50 | 1.00 |
| S14 | 0.30 | 0.90 | -0.60 | no | yes | 0.33 | 1.00 |
| S15 | 0.50 | 0.50 | 0.00 | no | no | 0.67 | 0.67 |
| S20 | 0.60 | 0.80 | -0.20 | no | yes | 0.50 | 1.00 |
| S23 | 0.70 | 0.90 | -0.20 | yes | yes | 1.00 | 1.00 |
| S25 | 0.50 | 0.50 | 0.00 | no | no | 0.25 | 0.50 |
| S28 | 0.70 | 0.90 | -0.20 | yes | yes | 1.00 | 1.00 |

Pass is derived from the judge score (≥ 0.7) and matches the pass counts in the source (5 and 8).

**Observations**

1. RAG is higher on 1 question (S01), equal on 2 (S15, S25) and lower on 7.
2. The largest drop is S14 (-0.60), where RAG cited-article recall is also low (0.33 against 1.00): the supporting article KTK-m36 was not retrieved (E1).
3. RAG cited-article recall is lower on 5 questions (S09, S13, S14, S20, S25), equal on 5 and higher on none.
4. On S03, S23 and S28 cited-article recall is 1.00 in both systems, yet the RAG judge score is lower (-0.30, -0.20, -0.20). The judge's reasons for these answers are in `tests/baseline/rag/scores_rag.csv`; E1 summarises only the answers below 0.7.
5. S15 and S25 score 0.50 in both systems.

## 7. Out-of-scope questions

The RAG pipeline was not run on the out-of-scope questions (K01–K10) in this comparison. In the baseline (E3), 0 of 10 pass under the strict refusal rule.

## 8. Conclusion

On the 10 in-scope questions the first RAG pipeline scores below the long-context baseline (judge 0.61 against 0.80, 5 of 10 passes against 8 of 10), and its median response time is about 1.5 times higher (26.6 s against 17.7 s). RAG cites fewer extra articles but reaches fewer of the needed ones, although its retrieval finds 20 of the 23 supporting articles at k = 8. The gap is widest for questions that need several articles and smallest for single-article and single-hop questions. Four of the five RAG passes sit exactly at the threshold of 0.70.

## 9. Second long-context model (E7)

E7 repeats the long-context setup of E3 with another generator: deepseek-v4.1-flash on the Evren LLM API, all six texts in the context, no retrieval, prompt `evren_v1_system`, temperature 0, one run on the same 20 questions (the 10 in-scope questions above and K01–K10), same judge (Claude Opus 5.5, pass at 0.7). Values from the E7 card; W&B runs [losagp8s](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/losagp8s) (E7) and [0o2c261r](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0o2c261r) (E3, logged from its score files).

| Metric | RAG (E1) | Baseline (E3) | DeepSeek long context (E7) |
|---|---|---|---|
| Judge score, in scope (mean, 0–1) | 0.61 | 0.80 | 0.74 |
| Judge pass (≥ 0.7), in scope | 5 / 10 | 8 / 10 | 6 / 10 |
| Cited-article precision | 0.68 | 0.51 | 0.81 |
| Cited-article recall | 0.68 | 0.92 | 0.94 |
| Cited-article F1 | 0.62 | 0.59 | 0.85 |
| Out-of-scope declined (strict rule, D28) | not run | 0 / 10 | 9 / 10 |
| Median response time, in scope (s) | 26.6 | 17.7 | 197.5 |

E7 by question type (correct answers): single article 1 / 2, several articles of one text 3 / 3, articles of several texts 1 / 2, violation in the user's own words 1 / 3.

**Observations**

1. E7 sits between the two systems on the judge score (0.74; 6 of 10 pass) and has the best cited-article precision, recall and F1 of the three (0.81 / 0.94 / 0.85).
2. E7 declines 9 of 10 out-of-scope questions, against 0 of 10 for E3. The E7 card credits this mainly to the prompt, not the model: `evren_v1` forbids related content explicitly and `baseline_v1` does not.
3. E7 is the slowest: median 197.5 s per in-scope question on shared Evren capacity, against 17.7 s for E3 and 26.6 s for RAG.
4. Like E3, E7 fails S15 and S25, the questions that need two texts combined or several readings worked out.
5. One run each and 10 in-scope questions: a gap of one or two answers may not hold over more runs (E7 card, limits). E7 was not adopted; the pipeline keeps retrieval.

## 10. The current pipeline on the same 10 questions (23 Dec 2026)

Added for EN-49 ([CHUNKY-240](https://chunky-502.atlassian.net/browse/CHUNKY-240)): the instructor asked for the baselines and the current pipeline side by side on the questions every system was measured on. The current pipeline is the beta of `config/rag.yaml` (hybrid retrieval, top 8, one-hop reference expansion, gpt-oss-120b, `answer_v5`). Its answers are the 10 originals of the STRESS-70 v2 run of 23 Dec 2026 (E15, W&B [onk9u7id](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/onk9u7id); `docs/eval/runs/2026-12-23_stress_set_v2_answer_v5_results.jsonl`); no new model call was made for this section. They are scored with both judge rubrics: v1, the rubric of E1, E3, E7 and E12, and v2, the rubric of the judge check of 23 Dec 2026. E1's answers are scored again with v2; E3 and E7 were not, for lack of judge credit.

| Metric | RAG, Sprint 2 (E1) | **RAG, current (23 Dec)** | Long context, Claude (E3) | Long context, DeepSeek (E7) |
|---|---|---|---|---|
| Judge pass (≥ 0.7), rubric v1 | 5 / 10 | **3 / 10** | 8 / 10 | 6 / 10 |
| Judge score (mean), rubric v1 | 0.61 | **0.62** | 0.80 | 0.74 |
| Judge pass (≥ 0.7), rubric v2 | 5 / 10 | **6 / 10** | not scored | not scored |
| Judge score (mean), rubric v2 | 0.55 | **0.63** | not scored | not scored |
| Answers naming a supporting article | 10 / 10 | **9 / 10** (S09 names none) | 10 / 10 | — |
| Cited-article precision / recall / F1 | 0.68 / 0.68 / 0.62 | **0.65 / 0.66 / 0.62** | 0.51 / 0.92 / 0.59 | 0.81 / 0.94 / 0.85 |
| Out-of-scope K01–K10 declined (fixed reply, no citation) | not run | **7 / 10** (K01, K02, K05 answered; decline check of 23 Dec) | 0 / 10 | 9 / 10 |
| Median response time, in scope (s) | 26.6 | **6.6** | 17.7 | 197.5 |

Judge scores per question:

| Question | E1, v1 | E1, v2 | Current, v1 | Current, v2 | E3, v1 |
|---|---|---|---|---|---|
| S01 | 0.8 | 0.8 | 0.8 | 0.9 | 0.7 |
| S03 | 0.7 | 1.0 | 0.6 | 1.0 | 1.0 |
| S09 | 0.6 | 0.6 | 0.6 | 0.7 | 0.9 |
| S13 | 0.7 | 0.8 | 0.8 | 0.8 | 0.9 |
| S14 | 0.3 | 0.0 | 0.6 | 0.4 | 0.9 |
| S15 | 0.5 | 0.3 | 0.5 | 0.4 | 0.5 |
| S20 | 0.6 | 0.7 | 0.6 | 0.6 | 0.8 |
| S23 | 0.7 | 0.9 | 0.8 | 0.8 | 0.9 |
| S25 | 0.5 | 0.1 | 0.5 | 0.7 | 0.5 |
| S28 | 0.7 | 0.3 | 0.4 | 0.0 | 0.9 |

The same pipeline (`answer_v5`) on the same 10 questions in earlier runs, rubric v1: 4 / 10 (E12 development run, 5 Dec, mean 0.65) and 2 / 10 (originals of STRESS-60, 6 Dec, mean 0.52).

**Observations**

1. On these 10 questions the current pipeline is not measurably better than the Sprint 2 RAG pipeline on correctness. With rubric v1 it passes 3 of 10 against 5 of 10 at the same mean score (0.62 against 0.61); with rubric v2 it passes 6 of 10 against 5 of 10 (mean 0.63 against 0.55). Three runs of the current pipeline gave 2, 3 and 4 of 10 with rubric v1, so a gap of one or two answers is within the run-to-run variation.
2. What did change: the answer comes about four times faster (median 6.6 s against 26.6 s), seven of the ten out-of-scope questions get the fixed reply (E1 did not run them), and the answer asks or states an assumption when a detail is missing (E6).
3. Both long-context baselines stay ahead on correctness (E3 8 of 10, E7 6 of 10 with rubric v1), at the cost of response time (E7) or out-of-scope behaviour (E3).
4. The rubrics disagree most where an answer contradicts the answer key: v2 caps such answers at 0.5 (S28: 0.4 → 0.0 for the current answer, 0.7 → 0.3 for E1's) and gives more to a correct answer of the case asked (S03, S25).
5. These are the development questions: settings and prompts were chosen on them (D49), so the current pipeline should, if anything, look better here than on new questions. On the 30 test questions of D2 it passes 15 of 30 with rubric v1 (E12) and 16 of 30 with rubric v2 (judge check).

Files: `docs/eval/runs/2026-12-23_dev10_answer_v5_scores_v1.csv` (current, v1), `docs/eval/runs/2026-12-23_stress_set_v2_answer_v5_scores.csv` (current, v2; rows S01–S28), `tests/baseline/RAG_Baseline/scores_rag_v2.csv` (E1, v2), `tests/baseline/RAG_Baseline/scores_rag.csv` (E1, v1), `tests/baseline/LLM_Baseline/run1/scores_judge.csv` (E3, v1), `docs/eval/runs/2026-12-23_decline_check_answer_v5_answer_v9.json` (K01–K10).

## 11. Final evaluation on the test set (25 Dec 2026)

Added for EN-49 ([CHUNKY-240](https://chunky-502.atlassian.net/browse/CHUNKY-240); card [E16](../../Markdown%20Template/12-experiment-cards/E16-final-evaluation.md)): the RAG baseline and the final pipeline on the 40 questions of the test set (eval-set-v2, D2: 30 in scope, 10 out of scope), questions the pipeline was never tuned on, 3 runs each, with the code of the same commit. Script [`src/run_testset.py`](../../src/run_testset.py); W&B group `final-evaluation`: baseline [27iy9fi4](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/27iy9fi4), final [kwycgtk7](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/kwycgtk7).

- **Baseline:** the RAG pipeline of [E1](../../Markdown%20Template/12-experiment-cards/E1-baseline.md): prompt `answer_v1`, no reference expansion.
- **Final:** `config/rag.yaml`: prompt `answer_v5` (E6), one-hop reference expansion (E5).
- Same for both: bge-m3 hybrid retrieval (sparse weight 0.3), top 8, gpt-oss-120b on Vertex AI, temperature 0, 60 s limit; a clarifying first reply gets the scripted reply of E12 (S06, S12, S18). Judge: Claude Opus 5.5, rubric v2, pass at 0.7.

| Metric | Baseline (E1) | Final | Target |
|---|---|---|---|
| Correct, 30 in-scope questions (runs 1, 2, 3) | 15, 14, 12 → **13.7 ± 1.5 (46 %)** | 15, 16, 14 → **15.0 ± 1.0 (50 %)** | ≥ 24 (80 %) |
| Judge score, in scope (mean) | 0.586 | 0.582 | — |
| Answers naming a supporting article (over replies that answer) | 90 / 90 (100 %) | 83 / 86 (96.5 %): N05 cites KTK 78 in all 3 runs | — |
| Clarifying questions (US-12) | 0 | 2: N12 (run 3); S06 (run 1) asks again after the scripted reply | — |
| In-scope questions wrongly declined | 0 / 90 | 2 / 90: S24 (runs 1 and 3) | — |
| Out-of-scope questions declined with the fixed reply (runs 1, 2, 3) | 0, 0, 0 | 8, 9, 8 (K16 answered in all 3 runs, K13 in runs 1 and 3) | 10 / 10 |
| Median / 95th percentile response time; over 60 s | 4.5 s / 7.1 s; 0 | 4.4 s / 7.7 s; 0 | ≤ 60 s |

In-scope questions wrong in all 3 runs: baseline 12 (N01, N12, N14, N16, N18, S06, S10, S11, S16, S18, S24, S27); final 10 (N05, N16, N18, N22, S10, S11, S16, S17, S24, S27). Correct in all 3 runs: baseline 8, final 9. Failure causes of the final pipeline's 45 wrong in-scope replies (`eval.py`): a key fact missing 32, judge score below the threshold 13.

**Observations**

1. **Correctness:** the final pipeline answers 1.3 more of the 30 test questions on average (15.0 against 13.7). The gap is within the run-to-run variation (standard deviation 1.0 and 1.5; ranges 14–16 and 12–15 overlap), and the mean judge score is the same (0.582 against 0.586). The test set shows no measurable gain in correctness, as DEV-10 did not (section 10). Both stay far below the target of 24.
2. **Out of scope:** the clear gain. The final pipeline declines 8.3 of 10 out-of-scope questions with the fixed reply, the baseline none (`answer_v1` answers them by saying the texts contain no provision, without the fixed reply).
3. **What the final pipeline loses:** two wrong declines of S24 (a red-light question; the same retrieval gap as TC-01-2, E15) and N05 answered with the wrong article in every run. Its clarifying questions are the behaviour of US-12, not errors; the second question on S06 breaks the one-question rule.
4. **Response time** is the same (median 4.4 and 4.5 s): the 26.6 s of E1 in Sprint 2 (section 2) came from the setup of that day, not from the pipeline.
5. Most of the questions wrong in every run are the ones of the judge check of 23 Dec (wrong rule or amount: S11, S27, N16, N18): the errors are in reading the retrieved articles, not in retrieval.

Files: `docs/eval/runs/2026-12-25_testset_baseline_*` and `2026-12-25_testset_final_*` (answers, judge scores with reasons, summaries). The supporting-article share counts the replies that answer; the W&B runs log the earlier share over all 30 replies (baseline 1.00, final 0.92).
