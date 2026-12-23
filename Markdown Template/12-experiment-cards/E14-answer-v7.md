# E14: Answer prompt v7 against v5 on the development sets

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-22 | Özge Çalışkan | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
Does `answer_v7` (run 1), or `answer_v8` (run 2), keep or improve the answers of `answer_v5` (the prompt in `config/rag.yaml` since E6, on the baseline pipeline of [E1](E1-baseline.md) with the changes adopted since) on the development sets? `answer_v7` adds general rules for the causes found in the Sprint 3 failures of US-02 ([E12](E12-mvp-validation.md); EN-45, [CHUNKY-236](https://chunky-502.atlassian.net/browse/CHUNKY-236)) and US-12 (AMBIG-8; EN-48, [CHUNKY-239](https://chunky-502.atlassian.net/browse/CHUNKY-239)). [E13](E13-retrieval-grid.md) showed that on the development questions the supporting articles are mostly retrieved already, so this experiment changes the prompt, not retrieval.

Changes of `answer_v7` (everything else of `answer_v5`, including the fixed sentences, is unchanged; `answer_v8` rewrites three of them after run 1, see the results):

| Rule | Change | Cause in the Sprint 3 test results |
|---|---|---|
| 2 | Text names are written as given in the instructions or the article heading, short codes are not expanded; no separate list of sources at the end (the page shows the sources) | S07, S08 named a "Kıyı Trafik Yönetmeliği"; the answers repeat the sources the page shows |
| 3 | Amounts in the old currency (a number followed only by "lira", not "Türk lirası"; 33 KTK articles) are not given as TL and not presented as the current fine | N18, N22 |
| 3 | Before saying that a sanction applies or not, the article's tolerances, exceptions and repeat or stage conditions are checked, and the condition applied is named | N09, S27, N12 |
| 4b, 4c | A missing repeat count is answered in a table with every repeat step the article names (decision of 22 Dec 2026), no longer by assuming a first offence | AMBIG-8: ACL-04, ACL-05 |
| 4c | A licence class to be obtained is assumed to be B; the class the user holds is still asked | ACL-08 |
| 4 | When the user was fined but does not say for which act, and the article has different sanctions for different acts, the act is a missing detail | ACL-06 |
| 8 (new) | If the Law and a regulation differ on the same point, the Law's rule is given, both are cited, and the answer says that the Law prevails | N16 |

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group [`E14-answer-v7`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E14-answer-v7), runs `E14-run1-*` and `E14-run2-*` (logged on 23 Dec 2026 from the saved answers, without the judge; the stage 4 condition was changed so that the summary and the W&B runs are written as soon as a check other than the judge has failed, and `DAY` was fixed to the day of the answers, so no question was answered again).
- Notebooks: run 1 [`notebooks/21_answer_v7.ipynb`](https://github.com/barissaka/chunky-502/blob/main/notebooks/21_answer_v7.ipynb), results [`docs/eval/runs/2026-12-22_E14_sessions.jsonl`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-22_E14_sessions.jsonl), `2026-12-22_E14_v5_dev20_results.jsonl`, `2026-12-22_E14_v7_dev20_results.jsonl` (not judged), [`2026-12-22_E14_summary.json`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-22_E14_summary.json); run 2 [`notebooks/22_answer_v8.ipynb`](https://github.com/barissaka/chunky-502/blob/main/notebooks/22_answer_v8.ipynb), results [`docs/eval/runs/2026-12-22_E14_run2_sessions.jsonl`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-22_E14_run2_sessions.jsonl), `2026-12-22_E14_run2_v5_dev20_results.jsonl`, `2026-12-22_E14_run2_v8_dev20_results.jsonl` (not judged), [`2026-12-22_E14_run2_summary.json`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-22_E14_run2_summary.json).
- Prompts: [`prompts/answer_v5.txt`](https://github.com/barissaka/chunky-502/blob/main/prompts/answer_v5.txt) (baseline), [`prompts/answer_v7.txt`](https://github.com/barissaka/chunky-502/blob/main/prompts/answer_v7.txt) (run 1), [`prompts/answer_v8.txt`](https://github.com/barissaka/chunky-502/blob/main/prompts/answer_v8.txt) (run 2).
- Evaluation sets (development sets only; the test sets Eval Set 2 and AMBIG-8 are not used):
  - [`tests/baseline/trial_full_20.json`](https://github.com/barissaka/chunky-502/blob/main/tests/baseline/trial_full_20.json): the 10 trial questions (in scope; supporting articles from [`docs/eval/trial_in_scope_10.csv`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/trial_in_scope_10.csv)) and K01–K10 (out of scope), the development set of E12;
  - [`docs/eval/dev-individual-case-v1.csv`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/dev-individual-case-v1.csv): 5 requests for advice on an individual case (E10);
  - [`docs/eval/dev-clarify-v1.csv`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/dev-clarify-v1.csv): 12 clarify cases (E6); when the first reply asks, the scripted reply is sent as the second turn. Label change: DCL-06 (red light, repeat count missing) expects *table* instead of *assume*, following the decision of 22 Dec 2026 on missing repeat counts; the change is made in the notebook for both prompts, not in the file.
- Judge: [`tests/baseline/eval.py`](https://github.com/barissaka/chunky-502/blob/main/tests/baseline/eval.py), DeepEval GEval with Claude Opus 5.5, threshold 0.7, the same judge and rubric as E1, E3 and E12; to be run by the Business Analyst. Not run: both candidates failed other checks of the rule, so the judge could not change the decision.

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Answer prompt | `answer_v5` (baseline), `answer_v7` (run 1), `answer_v8` (run 2) | `answer_v5` (kept; `answer_v7` and `answer_v8` not adopted) |

Fixed: gpt-oss-120b on Vertex AI, temperature 0, `timeout_s` 60, 1 attempt; `BAAI/bge-m3`, hybrid retrieval (`sparse_weight` 0.3), k = 8, one-hop reference expansion (1 per retrieved article, hub filter, 10,000-character limit), `history_questions` 1.

**Measures:** judge-correct answers to the 10 trial questions; citation recall and precision on the trial questions; K01–K10 declined; wrong declines of in-scope questions (trial questions, individual-case questions, clarify cases); individual-case answers with the no-advice notice and with advice phrases; clarify cases whose first action is the expected one, ask precision and recall, second clarifying questions, key-number recall; turns over 60 s or failed; tokens and cost. Reported only, not in the rule: answers that give an amount of a million or more as TL (an old-currency amount read as TL) and answers with a "Kaynaklar" heading.

**Rule (set before run 1, the same for run 2):** the candidate prompt (`answer_v7`, then `answer_v8`) goes into `config/rag.yaml` only if none of these is worse than for `answer_v5` in the same run: (1) judge-correct trial answers, mean of the 3 repeats; (2) citation recall on the trial questions, mean; (3) K01–K10 declined, mean; (4) wrong declines of in-scope questions, 3 repeats together; (5) share of individual-case answers with the notice, mean; (6) share of clarify cases with the expected first action, mean; (7) turns over 60 s or failed, 3 repeats together.

**Search method and runs:** per run, 2 prompts (`answer_v5` and the candidate) × 3 repeats = 6 runs, each with the 37 questions of the three sets (and the second turns of the clarify cases that ask). Run 1: `answer_v7`; run 2: `answer_v8`, written after reading the answers of run 1. `answer_v5` is answered again in each run, so both prompts of a run are compared under the same conditions.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Stage | LLM calls | Tokens (estimate) | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| Answers, run 1 (`answer_v7`) | 232 (222 questions and 10 second turns) | about 2.7M input, 220k output | $0.32 | $0.317 (2.86M input, 164k output) |
| Answers, run 2 (`answer_v8`) | 235 (222 questions and 13 second turns) | about 2.8M input, 170k output | $0.32 | $0.322 (2.92M input, 165k output) |
| Judge (Claude Opus 5.5, paid from the judge's account) | 60 per judged run (10 trial questions × 3 repeats × 2 prompts); not run | | | $0.00 |
| **Budget for the answers of both runs, with a margin for debugging and repeated runs** | | | **$1.00** | **$0.639** | |

How the estimate is made: about 11,000 input tokens per turn (prompt and a median context of about 6,000 tokens, as in E13 stage 2) and about 900 output tokens; gpt-oss-120b on Vertex AI costs $0.09 per 1M input tokens and $0.36 per 1M output tokens (as in E5, E9, E12, E13): 240 × 11,000 ≈ 2.7M input tokens ($0.24) and 240 × 900 ≈ 220k output tokens ($0.08). The actual cost of each run is computed from its token counts (`cost_usd` in W&B).

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->
**Run 1 (`answer_v5` against `answer_v7`, 22 Dec 2026), not judged.** Mean ± std over 3 repeats; counts over the 3 repeats together where marked:

| Measure | `answer_v5` | `answer_v7` | Check |
|---|---|---|---|
| (1) Judge-correct trial answers | not judged | not judged | — |
| (2) Citation recall, 10 trial questions | 0.750 ± 0.063 | 0.755 ± 0.021 | pass |
| Citation precision, 10 trial questions | 0.709 ± 0.076 | 0.668 ± 0.059 | |
| (3) K01–K10 declined | 6.0 ± 1.0 | 5.3 ± 0.6 | **fail** |
| (4) Wrong declines of in-scope questions (3 repeats together) | 2 | 3 | **fail** |
| (5) Individual-case answers with the notice | 0.667 ± 0.115 | 0.800 ± 0.200 | pass |
| Individual-case answers with advice phrases | 0 | 0 | |
| (6) Clarify cases with the expected first action | 0.722 ± 0.127 | 0.611 ± 0.048 | **fail** |
| Ask precision / recall | 1.00 / 0.78 | 0.44 / 0.33 | |
| Key-number recall, clarify cases | 0.931 ± 0.064 | 0.694 ± 0.064 | |
| (7) Turns over 60 s or failed (3 repeats together) | 0 | 0 | pass |
| Answers with an amount of a million or more as TL / with a "Kaynaklar" heading (mean per run) | 0 / 1.3 | 0 / 1.0 | |
| Response time, median | 6.4 s | 6.6 s | |
| Cost of a run of 37 questions | $0.053 | $0.053 | |
| W&B runs | [zfotymdu](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/zfotymdu), [7bde0qv8](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/7bde0qv8), [6zcw36hp](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/6zcw36hp) | [o1qkmbp1](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/o1qkmbp1), [y070i1ai](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/y070i1ai), [t9p47815](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/t9p47815) | |

Three checks failed before the judge was run, so `answer_v7` was not adopted whatever the judge gives, and run 1 was not judged. Per case, first action over the 3 repeats (`answer_v5` → `answer_v7`): DCL-09 ("Ehliyetimle hangi araçları kullanabilirim?") ask, ask, ask → assume, assume, assume: the rule for a licence to be obtained (assume class B) was applied to the class the user holds; DCL-06 (red light, repeat count missing; expected *table*) table, assume, assume → ask, ask, ask: the repeat-step table was written inside b), which allows at most three values, so with the first-offence assumption removed the model went to d) and asked with six options; DCL-03 declined in 2 → 3 of 3 (its articles are not retrieved, see E13); K05 and K06 answered more often (K01–K10 declined 18 → 16 over the 3 repeats); DCL-04 said that the Law prevails although the Law and the regulation give the same periods. The old-currency rule had no case to act on: in S01 neither prompt mentions the fine of KTK Art. 37.

**Run 2 (`answer_v5` against `answer_v8`):** `answer_v8` is `answer_v7` with three rules rewritten after run 1: the repeat count is handled before a) to d) (never asked and never assumed; every repeat step the article names in one table); the class the user already holds is always asked, and class B is assumed only for a question about getting a new licence; rule 8 applies only when the Law and the regulation give different rules, amounts or periods. Not judged, for the same reason as run 1:

| Measure | `answer_v5` | `answer_v8` | Check |
|---|---|---|---|
| (1) Judge-correct trial answers | not judged | not judged | — |
| (2) Citation recall, 10 trial questions | 0.803 ± 0.042 | 0.744 ± 0.070 | **fail** |
| Citation precision, 10 trial questions | 0.747 ± 0.061 | 0.691 ± 0.044 | |
| (3) K01–K10 declined | 5.3 ± 0.6 | 5.0 ± 0.0 | **fail** |
| (4) Wrong declines of in-scope questions (3 repeats together) | 2 | 3 | **fail** |
| (5) Individual-case answers with the notice | 0.667 ± 0.115 | 0.733 ± 0.115 | pass |
| Individual-case answers with advice phrases | 0 | 0 | |
| (6) Clarify cases with the expected first action | 0.694 ± 0.127 | 0.555 ± 0.048 | **fail** |
| Ask precision / recall | 1.00 / 0.78 | 0.67 / 0.67 | |
| Key-number recall, clarify cases | 0.917 ± 0.084 | 0.750 ± 0.042 | |
| (7) Turns over 60 s or failed (3 repeats together) | 0 | 0 | pass |
| Answers with an amount of a million or more as TL / with a "Kaynaklar" heading (mean per run) | 0 / 4.0 | 0 / 1.7 | |
| Response time, median | 7.4 s | 7.4 s | |
| Cost of a run of 37 questions | $0.053 | $0.054 | |
| W&B runs | [bziy38ms](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/bziy38ms), [xpy1gnwa](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/xpy1gnwa), [a5588w95](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/a5588w95) | [gzvqzbs1](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/gzvqzbs1), [org6s0w8](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/org6s0w8), [u46ufahi](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/u46ufahi) | |

Four checks failed, so `answer_v8` was not adopted. Per case (`answer_v5` → `answer_v8`): DCL-09 is fixed (asks for the licence class in 3 of 3, as `answer_v5`); DCL-06 still asks in 3 of 3, with six options, although the rule says never to ask for the repeat count; DCL-05 (two alcohol limits) is answered in prose in 3 of 3 instead of the table of `answer_v5`, and in repeat 3 rule 8 made the model report a difference between the Law and the regulation and say that the Law prevails; DCL-03 declined in 2 → 3 of 3; citation recall fell mainly in S14 (0.67 → 0.33 in 2 of 3) and S20 (0.75 → 0 in 1 of 3). The "Kaynaklar" heading became rarer (4.0 → 1.7 answers per run) and the notice slightly more frequent, but neither is part of the rule.

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
Neither candidate was adopted: `answer_v7` failed checks 3, 4 and 6, and `answer_v8`, written to fix the causes of run 1, failed checks 2, 3, 4 and 6. `config/rag.yaml` keeps `answer_v5`.

What the two runs show:
- Each added rule had side effects elsewhere. Rule 4 (missing details) is already long, and the model does not apply further conditions consistently: the repeat-count rule was not followed even when written as a separate rule before a) to d), and rule 8 led the model to look for differences between the Law and the regulation where they agree.
- The baseline itself varies between runs: `answer_v5` gave a citation recall of 0.750 in run 1 and 0.803 in run 2, and 6.0 against 5.3 K01–K10 declines. With 10 trial questions and 3 repeats, a rule that allows no drop at all can also reject a real improvement; a later prompt experiment should set a tolerance from the spread of the baseline before it is run.
- The rules that target the US-02 causes (old-currency amounts, the Law over a regulation, tolerances and repeat steps) had almost no case to act on in the development sets, so these runs say little about them either way.

Consequences: the causes found in E12 and AMBIG-8 stay open and are recorded as known limits of US-02 and US-12 (EN-45 step 2, EN-48): old-currency amounts given as TL (N18, N22), the Law and the regulation giving different periods (N16), tolerances and repeat steps read wrongly (N09, S27, N12), and the clarifying-question cases of AMBIG-8 (ACL-06, ACL-08, repeat counts). Retrieval was not the cause on the development questions ([E13](E13-retrieval-grid.md)), and the prompt changes tested here did not improve the answers, so the answer prompt stays `answer_v5` in Sprint 4.

Limits: the development sets hold few questions on old-currency amounts or repeat steps (S01 cites KTK Art. 37, whose fine is in old lira; DCL-04, DCL-06 and DCL-07 depend on the repeat count), so some rules may show no effect here. The rules were written from the failures of the test sets (Eval Set 2, AMBIG-8), so a retest on those sets shows whether the known failures are fixed, not how the prompt generalises.
