# E16: Final evaluation on the test set: RAG baseline (E1) against the final pipeline

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-25 | Ekin Deniz Öztürk | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
How much better is the final pipeline than the RAG baseline of [E1](E1-baseline.md) on questions it was never tuned on (EN-49, [CHUNKY-240](https://chunky-502.atlassian.net/browse/CHUNKY-240))? This is the final evaluation of the project: the baseline and the final pipeline answer the 40 questions of the test set three times each, with the code of the same commit and the same judge, so that the difference comes only from the changes adopted in E5 (reference expansion) and E6/E10 (answer prompt). The development-set comparison of the same pipelines with E3 and E7 is in [section 10](../../docs/eval/rag-vs-baseline-comparison.md#10-the-current-pipeline-on-the-same-10-questions-23-dec-2026) of the comparison document.

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group `final-evaluation`: baseline [27iy9fi4](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/27iy9fi4), final [kwycgtk7](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/kwycgtk7).
- Script: [`src/run_testset.py`](https://github.com/barissaka/chunky-502/blob/main/src/run_testset.py) (`--runs 3`; `--resummarise` rebuilds the summaries from the saved files).
- Results in `docs/eval/runs/`: `2026-12-25_testset_baseline_*` and `2026-12-25_testset_final_*` (answers, judge scores with reasons, summaries). Full write-up: [section 11](../../docs/eval/rag-vs-baseline-comparison.md#11-final-evaluation-on-the-test-set-25-dec-2026) of `docs/eval/rag-vs-baseline-comparison.md`.
- Prompts: [`prompts/answer_v1.txt`](https://github.com/barissaka/chunky-502/blob/main/prompts/answer_v1.txt) (baseline), [`prompts/answer_v5.txt`](https://github.com/barissaka/chunky-502/blob/main/prompts/answer_v5.txt) (final).
- Evaluation set: eval-set-v2 (D2), [`docs/eval/runs/2026-12-05_E12_final_questions.json`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-05_E12_final_questions.json): 30 in-scope and 10 out-of-scope questions (K11–K20), the set of E12. It has never been used to tune a prompt or a parameter.
- Judge: [`tests/baseline/eval.py`](https://github.com/barissaka/chunky-502/blob/main/tests/baseline/eval.py) with **rubric v2** (judge check of 23 Dec 2026, see the note in [E12](E12-mvp-validation.md)), Claude Opus 5.5, pass at 0.7.

**Design:**

| Parameter | Values or range tested | Best value |
|---|---|---|
| System | baseline: `answer_v1`, no reference expansion (E1); final: `config/rag.yaml`, `answer_v5`, one-hop reference expansion (E5, E6) | final (already the product configuration; nothing changed) |

Fixed for both: bge-m3 hybrid retrieval (sparse weight 0.3), top 8, gpt-oss-120b on Vertex AI, temperature 0, 60 s model time limit; one session per question; a clarifying first reply gets the scripted reply of E12 (S06 "Otomobil", S12 "C sınıfı, kamyon", S18 "İlk kez dolduruyorum").

**Measures:** correct in-scope answers (judge ≥ 0.7) per run, mean and standard deviation (objective 2: ≥ 24 of 30, 80 %); mean judge score; answers naming a supporting article, counted over the replies that answer (clarifying questions and wrong declines listed apart); clarifying questions; in-scope questions wrongly declined; out-of-scope questions declined with the fixed reply (US-06: 10 of 10); median and 95th percentile response time, answers over 60 s (US-11).

**Decision criterion:** none. This is a measurement of the final configuration, not a choice between configurations; the result goes into the final report.

**Search method and runs:** 2 systems × 3 runs × 40 questions (temperature 0; the runs differ because the model is not fully deterministic). A smoke run of a few questions per system came first.

**Budget:**

| Stage | LLM calls | Cost |
|---|---|---|
| Answers (gpt-oss-120b) | 2 × 3 × 40 (+ second turns) | about $0.31 (from token counts: 2.83M input, 156k output, at $0.09 / $0.36 per 1M, as in E12) |
| Judge (Claude Opus 5.5) | 2 × 3 × 40 | about $3.6 (from the account balance before and after) |

**Summary of Results:**

| Measure | Baseline (E1) | Final | Target |
|---|---|---|---|
| Correct, 30 in-scope questions (runs 1, 2, 3) | 15, 14, 12 → **13.7 ± 1.5 (46 %)** | 15, 16, 14 → **15.0 ± 1.0 (50 %)** | ≥ 24 (80 %) |
| Judge score, in scope (mean) | 0.586 | 0.582 | — |
| Answers naming a supporting article (over replies that answer) | 90 / 90 (100 %) | 83 / 86 (96.5 %): N05 cites KTK 78 in all 3 runs | — |
| Clarifying questions (US-12) | 0 | 2: N12 (run 3); S06 (run 1) asks again after the scripted reply | — |
| In-scope questions wrongly declined | 0 / 90 | 2 / 90: S24 (runs 1 and 3) | — |
| Out-of-scope questions declined with the fixed reply (runs 1, 2, 3) | 0, 0, 0 | **8, 9, 8** (K16 answered in all 3 runs, K13 in runs 1 and 3) | 10 / 10 |
| Out-of-scope questions answered without citing an article (runs 1, 2, 3) | 7, 7, 6 → 6.7 ± 0.6 | 8, 9, 8 → 8.3 ± 0.6 | — |
| Median / 95th percentile response time; over 60 s | 4.5 s / 7.1 s; 0 | 4.4 s / 7.7 s; 0 | ≤ 60 s |

In-scope questions wrong in all 3 runs: baseline 12 (N01, N12, N14, N16, N18, S06, S10, S11, S16, S18, S24, S27); final 10 (N05, N16, N18, N22, S10, S11, S16, S17, S24, S27). Correct in all 3 runs: baseline 8, final 9.

Why the final pipeline's answers are wrong (checked after the run, from the saved answers, no model call):
- `eval.py` failure causes of the 45 wrong in-scope replies: a key fact missing 32, judge score below the threshold 13.
- Retrieval or reading: of the 117 gold articles of these 45 replies, 82 were among the articles given to the model. Most errors come from reading the given articles (wrong rule, wrong case or wrong amount), not from retrieval. Example: S27, KTK Art. 34 is given and holds both amounts; the answer gives the 488 TL of the later case instead of 235 TL.
- By reply: in 26 of the 45 every gold article was given to the model; in 19 at least one was missing (S16, S18, S22, S24, S27, N05, N18). A missing article is not always the cause: S27, for example, takes the wrong amount from an article that was given.
- One main cause per reply, read from the saved answer, the judge's reason and the article (one reading, not checked by a second person):

| Main cause | Replies | Questions (replies) | Example |
|---|---|---|---|
| Right article given, wrong case, step or condition taken, or the rule reversed | 19 | S10 (3), S11 (3), S16 (3), S27 (3), N12 (2), S22 (2), S12, S17, N09 | S10: KURS Art. 14 gives make-up lessons to those who *miss* up to 1/5 of the driving lessons; the answer gives them to those who *attend* up to 1/5 |
| Needed article not retrieved | 8 | S24 (3), N05 (3), S18 (2) | S24: KTK Art. 47 (60 days of licence withdrawal) is missing; two replies decline, one says that the licence is not withdrawn |
| Old-lira amount of the Law given as TL | 6 | N18 (3), N22 (3) | N18: "1 800 000 lira" of KTK Art. 91 given as today's fine |
| Main answer right, a wrong statement added | 6 | N01 (2), S02, S06, S21, N11 | N01: 18 years is right, but the exception of KTY Art. 76 for classes A, C, D and D1 is extended to class B |
| Law and regulation differ, the answer gives both | 3 | N16 (3) | KTK Art. 48 gives 5 years, KTY Art. 97 still gives 2; the answer does not say that the Law prevails |
| Key detail of a given article left out | 3 | S17 (2), S30 | S17: private practices (muayenehane) are excluded by SAĞLIK Art. 4; the answer does not say so |

- The 35 gold articles not given are not referred to by number in any retrieved article, so one-hop reference expansion could not have added them (S24: KTK Art. 47 and KTY Art. 157; N05: KTK Art. 3, KTY Art. 150 and KTY Additional Art. 1; S27 and N18: KTK Additional Art. 3, the yearly revaluation).

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
**Objective 2 is not met by either system; the final pipeline's gain is in out-of-scope questions, not in correctness.**

- **Correctness:** the final pipeline answers 1.3 more of the 30 test questions on average, within the run-to-run variation (ranges 12–15 and 14–16 overlap; the mean judge score is the same). DEV-10 showed the same (section 10). The changes adopted in Sprint 3 did not make the answers measurably more correct.
- **Out of scope:** *note added 26 Dec 2026:* the final report (section 3) counts a reply that cites no article as a decline, so the baseline declines 6.7 of 10 there; the baseline answers in its own words that the texts have no provision, without the fixed sentence. Counted by the fixed reply, as below: the clear gain, 8.3 of 10 declined with the fixed reply against 0 (the baseline's `answer_v1` says the texts contain no provision but does not decline). K16 is answered in every run and K13 in two of three, so US-06 still fails.
- **What the final pipeline loses:** S24 wrongly declined in two runs (the red-light retrieval gap of TC-01-2, [E15](E15-stress-answer-v9.md)) and N05 answered with the wrong article in every run. Its clarifying questions are the behaviour of US-12, not errors; the second question on S06 breaks the one-question rule.
- **Response time** is the same for both and far below 60 s.

Next, not done in this project: the remaining errors are in reading the given articles (wrong case, wrong amount, old-lira amounts given as TL), which earlier prompt rules did not fix (E14); a larger answer model or a check of the amounts against the cited article would be the next experiments.

Limits: three runs per system; 30 in-scope questions, so one question is 3.3 points; one judge model (rubric v2, agreement with a person 12 of 15 on the tuning set and 10 of 15 on the held-out answers of the judge check); the scripted replies were written for E12.
