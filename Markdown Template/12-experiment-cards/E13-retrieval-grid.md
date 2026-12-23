# E13: Articles retrieved (k) and references added per article

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-21 | Özge Çalışkan | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
Does retrieving more articles (k) or adding more cross-referenced articles per retrieved article find more supporting articles on the development questions, at an acceptable growth of the context sent to the LLM? Compared against the product configuration, the baseline [E1](E1-baseline.md) with the one-hop reference expansion adopted in [E5](E5-reference-expansion.md) (hybrid retrieval, k = 8, at most 1 reference per retrieved article). In [E12](E12-mvp-validation.md) (D8) the questions that need several articles did worst (0.33 and 0.40 correct), and for some wrong answers a supporting article was not in the context. Part of EN-45 ([CHUNKY-236](https://chunky-502.atlassian.net/browse/CHUNKY-236)), US-02.

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group `E13-retrieval-grid`.
- Notebooks: stage 1 [`notebooks/19_retrieval_grid.ipynb`](https://github.com/barissaka/chunky-502/blob/main/notebooks/19_retrieval_grid.ipynb), results [`docs/eval/runs/2026-12-21_E13_retrieval_grid.json`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-21_E13_retrieval_grid.json); stage 2 [`notebooks/20_retrieval_grid_answers.ipynb`](https://github.com/barissaka/chunky-502/blob/main/notebooks/20_retrieval_grid_answers.ipynb), results [`docs/eval/runs/2026-12-21_E13_answers.jsonl`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-21_E13_answers.jsonl) and [`_summary.json`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/runs/2026-12-21_E13_answers_summary.json).
- Code: the expansion of `answer()`, `expand_by_references` in [`src/chunky/answer.py`](https://github.com/barissaka/chunky-502/blob/main/src/chunky/answer.py), with [`src/chunky/refs.py`](https://github.com/barissaka/chunky-502/blob/main/src/chunky/refs.py); settings `retrieval.top_k` and `retrieval.expand_per_hit` in [`config/rag.yaml`](https://github.com/barissaka/chunky-502/blob/main/config/rag.yaml).
- Evaluation sets (development sets only; the test sets Eval Set 2 and AMBIG-8 are not used), 27 questions with 53 supporting articles:
  - [`docs/eval/trial_in_scope_10.csv`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/trial_in_scope_10.csv): the 10 trial questions of E2, E4 and E5 (23 articles), reported on their own as well;
  - [`docs/eval/dev-clarify-v1.csv`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/dev-clarify-v1.csv): the 12 clarify cases of E6, first turn only (20 articles);
  - [`docs/eval/dev-individual-case-v1.csv`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/dev-individual-case-v1.csv): the 5 individual-case questions of E10 (10 articles).
- Supporting articles: the articles named in "Legal Article Reference" (trial questions, clarify cases) or in "What the texts say" (individual-case questions). In the last column "Art. 34-35" counts as Art. 34 and 35, and "Art. 97 and 160" as Art. 97 and 160; a text named without an article number ("the inspection regulation") and texts outside the document set (Law 5326) are not counted.
- Prompt: none in stage 1 (retrieval only); [`prompts/answer_v5.txt`](https://github.com/barissaka/chunky-502/blob/main/prompts/answer_v5.txt) in stage 2.

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Retrieved articles before expansion (k) | 8 (baseline), 10, 12, 15 | 8 (unchanged; 12 selected in stage 1, not adopted in stage 2) |
| References added per retrieved article (`expand_per_hit`) | 1 (baseline), 2, 3 | 1 (unchanged; 2 selected in stage 1, not adopted in stage 2) |

Fixed: `BAAI/bge-m3` (same revision as E1), hybrid score with `sparse_weight` = 0.3, numpy index of 472 chunks; one-hop expansion with the hub filter on (articles referred to by 10 or more articles are not added) and referenced articles longer than 10,000 characters never added, as in E5.

**Selection rule (set before the run):** only combinations that find more supporting articles than the baseline on the 27 questions and whose median context (bge-m3 tokens of the article texts) is at most 1.5 times the baseline's are eligible; among them, the highest article recall, ties broken by the smaller median context. If none is eligible, the baseline is kept. The 10 trial questions are reported separately for comparison with E5 and are not part of the rule.

**Search method and runs:**
- Stage 1 (retrieval only): grid over the 12 combinations above (the baseline is one of them), 12 runs. Retrieval and expansion are deterministic, so each combination is run once.
- Stage 2 (answers), only if a combination is selected in stage 1: the baseline and the selected combination answer 15 of the development questions (the 10 trial questions and the 5 individual-case questions) with gpt-oss-120b and `answer_v5`, 3 times each (6 runs, 90 LLM calls). The 12 clarify cases are left out, because their first answer is usually a clarifying question, which cites no article. Reported as mean ± std of citation recall (also for the trial and the individual-case questions separately), citation precision, invented citations, declined answers, response time, tokens and cost.
- **Pass rule of stage 2 (set before the run):** the selected combination is adopted in `config/rag.yaml` only if its mean citation recall is not lower than the baseline's, and, counted over the 3 repeats together, it has no more invented citations, no more declined answers (all 15 questions are in scope) and no more answers that took over 60 seconds or failed than the baseline. A failed call counts with the slow answers, because with `timeout_s` 60 a call that takes longer fails.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Stage | LLM calls | Tokens (estimate) | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| 1. Retrieval and expansion | 0 (local CPU) | — | $0.00 | $0.00 |
| 2. Answers | 90 (15 questions × 3 repeats × 2 configurations) | about 1.1M input, 80k output | $0.13 | $0.128 (1.09M input, 82k output tokens; `cost_usd` in W&B) |
| **Budget, with a margin of 3× for debugging and repeated runs** | | | **$0.40** | |

How the estimate is made: about 11,000 input tokens per question for the baseline (prompt and a median context of about 6,000 tokens) and about 14,000 for the selected combination (stage 1: 1.4 to 1.6 times the baseline's median context on these questions), and about 900 output tokens per answer. gpt-oss-120b on Vertex AI costs $0.09 per 1M input tokens and $0.36 per 1M output tokens (as in E5, E9, E12): 45 × 11,000 + 45 × 14,000 ≈ 1.1M input tokens ($0.10) and 90 × 900 ≈ 80k output tokens ($0.03). The actual cost of each run is computed from its token counts (`cost_usd` in W&B).

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->
Stage 1, all 27 development questions (median context limit of the rule: 1.5 × 6,006 = 9,009 tokens):

| Combination | Articles found (of 53) | Article recall | Precision | MRR@k | Articles in the context (mean) | Added (mean) | Context tokens, median / max | Selection rule | W&B run |
|---|---|---|---|---|---|---|---|---|---|
| k = 8, 1 per article (baseline) | 46 | 0.89 | 0.17 | 0.77 | 9.8 | 1.8 | 6,006 / 18,967 | — | [t7763uxi](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/t7763uxi) |
| k = 8, 2 per article | 47 | 0.90 | 0.17 | 0.77 | 10.5 | 2.5 | 6,211 / 18,967 | eligible | [qef61avj](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/qef61avj) |
| k = 8, 3 per article | 47 | 0.90 | 0.16 | 0.77 | 10.9 | 2.9 | 6,337 / 18,967 | eligible | [v2wreaku](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/v2wreaku) |
| k = 10, 1 per article | 46 | 0.89 | 0.14 | 0.77 | 12.2 | 2.2 | 6,421 / 19,878 | not eligible | [m8apuf3d](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/m8apuf3d) |
| k = 10, 2 per article | 47 | 0.90 | 0.14 | 0.77 | 13.1 | 3.1 | 6,966 / 19,878 | eligible | [z0xag9dn](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/z0xag9dn) |
| k = 10, 3 per article | 47 | 0.90 | 0.13 | 0.77 | 13.4 | 3.4 | 6,966 / 19,878 | eligible | [1482rrzm](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/1482rrzm) |
| k = 12, 1 per article | 47 | 0.90 | 0.12 | 0.77 | 14.5 | 2.5 | 8,245 / 21,631 | eligible | [mn0fabyh](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/mn0fabyh) |
| **k = 12, 2 per article** | 48 | 0.92 | 0.12 | 0.77 | 15.3 | 3.3 | 8,518 / 21,631 | selected | [jkblqkdu](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/jkblqkdu) |
| k = 12, 3 per article | 48 | 0.92 | 0.12 | 0.77 | 15.7 | 3.7 | 8,644 / 21,631 | eligible | [sn7cqc3q](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/sn7cqc3q) |
| k = 15, 1 per article | 48 | 0.92 | 0.10 | 0.77 | 18.3 | 3.3 | 9,819 / 25,253 | not eligible | [qrkakczi](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/qrkakczi) |
| k = 15, 2 per article | 49 | 0.94 | 0.10 | 0.77 | 19.3 | 4.3 | 10,092 / 25,253 | not eligible | [8t83v4ia](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/8t83v4ia) |
| k = 15, 3 per article | 49 | 0.94 | 0.09 | 0.77 | 19.8 | 4.8 | 10,218 / 26,522 | not eligible | [401qcw02](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/401qcw02) |

The 10 trial questions of E5 (not part of the selection rule). The baseline gives the E5 result again (22 of 23):

| Combination | Articles found (of 23) | Article recall | Precision | MRR@k | Articles in the context (mean) | Added (mean) | Context tokens, median / max |
|---|---|---|---|---|---|---|---|
| k = 8, 1 per article (baseline) | 22 | 0.97 | 0.23 | 0.76 | 10.0 | 2.0 | 5,646 / 13,754 |
| k = 8, 2 per article | 22 | 0.97 | 0.22 | 0.76 | 10.7 | 2.7 | 5,646 / 13,754 |
| k = 8, 3 per article | 22 | 0.97 | 0.21 | 0.76 | 11.0 | 3.0 | 5,674 / 13,754 |
| k = 10, 1 per article | 22 | 0.97 | 0.18 | 0.76 | 12.5 | 2.5 | 6,024 / 15,271 |
| k = 10, 2 per article | 22 | 0.97 | 0.17 | 0.76 | 13.3 | 3.3 | 6,024 / 15,271 |
| k = 10, 3 per article | 22 | 0.97 | 0.17 | 0.76 | 13.6 | 3.6 | 6,058 / 15,271 |
| k = 12, 1 per article | 22 | 0.97 | 0.15 | 0.76 | 14.5 | 2.5 | 6,508 / 15,958 |
| **k = 12, 2 per article** | 22 | 0.97 | 0.15 | 0.76 | 15.2 | 3.2 | 6,508 / 15,958 |
| k = 12, 3 per article | 22 | 0.97 | 0.15 | 0.76 | 15.5 | 3.5 | 6,908 / 15,958 |
| k = 15, 1 per article | 22 | 0.97 | 0.12 | 0.76 | 18.2 | 3.2 | 8,319 / 17,115 |
| k = 15, 2 per article | 22 | 0.97 | 0.12 | 0.76 | 19.1 | 4.1 | 8,542 / 17,184 |
| k = 15, 3 per article | 22 | 0.97 | 0.12 | 0.76 | 19.5 | 4.5 | 8,570 / 18,665 |

By development set, baseline → selected: trial questions 22 → 22 of 23 articles (median context 5,646 → 6,508 tokens), clarify cases 15 → 16 of 20 (6,678 → 8,907), individual-case questions 9 → 10 of 10 (7,673 → 12,047). Per-question results are in the W&B tables (`per_question`) and the results file.

Articles gained by the selected combination: KTK-m51 for DCL-01 (added as the second reference of a retrieved article) and KTK-m81 for DIC-05 (retrieved at rank 11). Still missing with the selected combination: KTK-m36 for S25 (no retrieved article refers to it, as in E5), KTK-m51 and KTY-m100 for DCL-03 ("90 ile giderken ceza alır mıyım?", a short question with no vehicle or road type; k = 15 finds KTK-m51), KTY-m86 for DCL-09 and KTY-m160 for DIC-02. Apart from KTK-m51 for DCL-03, these are missing with every combination of the grid.

Stage 2, 15 development questions, 3 repeats (mean ± std over the repeats; counts over the 3 repeats together where marked):

| Metric | Baseline (k = 8, 1 per article) | Selected (k = 12, 2 per article) |
|---|---|---|
| Citation recall | 0.678 ± 0.035 | 0.656 ± 0.020 |
| Citation recall, 10 trial questions | 0.766 ± 0.052 | 0.667 ± 0.029 |
| Citation recall, 5 individual-case questions | 0.500 ± 0.000 | 0.633 ± 0.058 |
| Citation precision | 0.767 ± 0.056 | 0.746 ± 0.048 |
| Invented citations (3 repeats together) | 1 | 3 |
| Declined answers (3 repeats together) | 0 | 0 |
| Answers over 60 s or failed (3 repeats together) | 0 | 0 |
| Response time, median / longest | 8.6 ± 0.2 s / 15.8 ± 2.7 s | 8.8 ± 0.2 s / 11.9 ± 0.3 s |
| Input / output tokens per question | 10,379 / 912 | 13,844 / 911 |
| Cost per run of 15 questions | $0.019 | $0.024 |
| W&B runs | [61a2ink2](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/61a2ink2), [ce0svjon](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/ce0svjon), [jj9lfrx3](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/jj9lfrx3) | [c2eizbm5](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/c2eizbm5), [35glk9yo](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/35glk9yo), [4vpn7no8](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/4vpn7no8) |

**Pass rule: not met** (citation recall 0.656 < 0.678, and 3 invented citations against 1).

Per question (citation recall in the 3 repeats, baseline → selected): better for DIC-05 (0.5 → 1.0 in all 3; KTK-m81, which only the selected combination retrieves, is cited), DIC-02 (0 → 0.5 in 2 of 3) and S28 (1.0, 0.5, 0.5 → 1.0 in all 3); worse for S09 (0.5, 0, 1.0 → 0 in all 3), S14 (0.67 → 0.33 in all 3; KTK-m36 not cited), S20 (0.75, 0.75, 0.5 → 0.5, 0.5, 0), S13 (1.0 → 0.5 in 1 of 3) and DIC-04 (0.5 → 0 in 1 of 3); the other seven questions did not change. In S09, S14 and S20 all supporting articles were in the context of both configurations (stage 1), so the drop comes from the model citing other articles of the larger context, not from retrieval. The invented citations are MUAYENE-m24 (S09, twice) and KTY-m45 (S14) for the selected combination and MUAYENE-m24 (S09, once) for the baseline. Answer correctness (the `eval.py` judge) was not measured.

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
Stage 1: more retrieved articles and more references find few additional supporting articles on the development questions: at most 3 of 53 (k = 15), and 2 with the selected combination, while the context grows by 42 % at the median and precision falls from 0.17 to 0.12. On the 10 trial questions no combination finds more than the baseline. A smaller step, k = 8 with 2 references, finds 1 more article at 3 % more context; it was eligible but not selected, because the rule prefers the highest article recall. Whether the larger context helps or hurts the answers is decided by stage 2.

Stage 2: with the larger context the model cites the supporting articles less often on the trial questions (0.766 → 0.667), although they are in the context, and makes more invented citations; the gain on the individual-case questions (0.500 → 0.633) comes mainly from one article (KTK-m81 for DIC-05). Response time does not change, and the input grows by a third. **Decision: not adopted**; `config/rag.yaml` keeps k = 8 with 1 reference per retrieved article (AD-04, AD-15). For US-02 (EN-45) this points away from retrieval: on the development questions the supporting articles are mostly retrieved already, and more context makes the answers worse, so the next step is the answer prompt.

Limits: 27 development questions, most of them on a few articles (KTK Art. 48 and 51, KTY Art. 97 and 100); with the baseline the 10 trial questions already give 22 of 23 articles (E5), so a small difference is expected; the questions that showed the problem in E12 are in the test set and are not used here. Stage 2 has 15 questions and 3 repeats, holds only one of the two articles gained in stage 1 (KTK-m81 for DIC-05; DCL-01 is a clarify case), tests only the selected combination (k = 8 with 2 references, also eligible, was not answered), and does not judge correctness.
