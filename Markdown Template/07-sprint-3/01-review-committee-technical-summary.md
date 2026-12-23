# Sprint 3: Review Committee Technical Summary

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

**Suggestion: You can use tools like [marp](https://github.com/marp-team/marp-cli) to convert this to a presentation for your end-of-sprint demo.**

<!--
- This is a document where you will summarize experiments ran this sprint, their metrics, and results. Experiments are recorded in detail in experiment cards in the Markdown Template/12-experiment-cards/ folder. You should only link the relevant experiment here and report it's main results in here.
- Keep the summary to two pages at most. Link to details rather than repeating them: config/rag.yaml holds only the product configuration, each experiment card records the parameter space it tested, the tested combinations are in W&B, and decisions are in the design document.
-->

| Team | Sprint | Last updated |
|---|---|---|
| Chunky | Sprint 3 | 2026-12-16 |

## 1. Summary

<!-- In 3 to 5 sentences: what you tried this sprint, the main result compared with the baseline and the target, and what you will do next. -->

This sprint we built the whole pipeline with its interface and tracked every experiment in W&B. On the development questions, one-hop reference expansion (E5) raised citation recall from 0.70 to 0.79 and was adopted, a reranker (E4) was not, and the clarify-or-answer prompt `answer_v5` (E6) asked when it should (ask precision 0.92, recall 1.00); a 60 s model time limit (E8) and the masking of ID and plate numbers (E9) were measured and kept. The formal run of the beta on the 40 test questions of D2 (D8, [E12](../12-experiment-cards/E12-mvp-validation.md)) **does not meet Objective 2**: 15 of 30 in-scope answers are correct at the judge threshold of 0.7 (target 24), while 29 of 30 name a supporting article; 8 of 10 out-of-scope questions are declined, and every answer comes within 60 s (median 4.7 s). Retrieval is not the bottleneck for single-article questions and questions with several articles of one text (a supporting article is in the top 8 for every question, and every supporting article reaches the model in 12 of these 13), but for questions that need articles of several texts article recall@8 is 0.74, and in 3 of the 6 wrong answers of this type (S18, S22, and N05, the wrong decline) supporting articles never reached the model; the other losses are wrong rules or amounts and long answer keys covered only in part, and the measure itself needs a check (5 answers score exactly 0.7, and the judge agrees with a person on 11 of 15). On the ambiguous test cases AMBIG-8, `answer_v5` asks for the right detail in only 0.22 of the cases that need it (0.33 after a label corrected after the run), so the development result of E6 does not carry over. Next (Sprint 4): the wrong rules and amounts, a second check of the judge and the answer keys, a new development set for clarification, and the prompt-injection check.

**Decisions this sprint:** [AD-05](../11-system-architecture-design-document.md#ad-05-reranker--none-measured-in-e4) (no reranker, E4), [AD-15](../11-system-architecture-design-document.md#ad-15-reference-expansion--add-the-articles-the-retrieved-articles-refer-to-one-hop) (reference expansion, E5), [AD-11](../11-system-architecture-design-document.md#ad-11-follow-up-questions-and-clarification) (`answer_v5`, `history_questions: 1`, E6), [AD-16](../11-system-architecture-design-document.md#ad-16-model-call-time-limit-and-failure-messages) (60 s × 1, E8), [AD-10](../11-system-architecture-design-document.md#ad-10-query-guard-and-pii-masking-before-retrieval) (masking as built, `answer_v6` not adopted, E9; decline path, E10), [AD-13](../11-system-architecture-design-document.md#ad-13-baselines--default-state-people-and-long-context-system) (E7).

## 2. Metrics

<!-- Fill this in during Sprint 2. Change it later only if a metric changes, and explain why in section 1. Take each target from the charter's success criteria. -->

The Sprint 2 metrics are kept. Article recall is computed over the whole context the model receives (with E5, also the added articles). The answer-side metrics are reported for every answering experiment, and D8 adds the Objective 2 measures.

| Metric | Why it fits | Target |
|---|---|---|
| Recall@k (hit rate): share of questions with at least one supporting article in the top k | The model can only cite what it receives | ≥ 0.80, derived from Objective 2 |
| Article recall: share of the supporting articles found in the context | Many questions rest on two to four articles; hit rate alone hides a missing second article | none (diagnostic) |
| MRR@k: mean reciprocal rank of the first supporting article | The measure a reranker should improve (AD-05) | none (diagnostic) |
| Citation recall / precision: supporting articles the answer cites / cited articles that are supporting | The answer-side counterpart of article recall | none (diagnostic) |
| Invented citations: cited articles that were not given to the model | Must stay near 0 (citation check) | none (diagnostic) |
| Correct answers: judge score ≥ 0.7 against the answer key (D8) | Objective 2 | ≥ 0.80 of 30 in-scope questions |
| Answers that name a supporting article (D8) | Objective 2 | ≥ 0.80 of 30 in-scope questions |
| Out-of-scope questions declined | Objective 4, US-06 | 10 of 10 |
| Ask precision / recall of the clarifying question | US-12, R-15 | ≥ 0.70 each |
| Response time and LLM cost per answer | US-11; budget of each card | every answer ≤ 60 s |

## 3. Results

<!--
- Include the baseline, the best experiment from earlier sprints if it is not the baseline, and every experiment run this sprint. In the Sprint column, write the sprint each experiment ran in.
- Each row shows the experiment's best combination. Link that run in W&B.
- Run every row on the same evaluation set. If the set changes, run the baseline and the earlier best again on the new set.
- Run the best combination again n times with different seeds. Report each score as the mean ± std over those repeats, and bold the best value in each column.
- Write "null" for missing or failed outputs, and explain it under the table. Do not record them as 0.
- Leave out deprecated experiments.
- In Sprint 4, add a row for the product configuration in config/rag.yaml.
-->

**Evaluation sets.** The settings were tuned on development questions: `docs/eval/trial_in_scope_10.csv` (10 questions, 23 supporting articles) for retrieval and answers, `dev-clarify-v1.csv` (12 cases) for clarification, and the development sets of each card for E8–E10. The tables below compare experiments on the same set. The Objective 2 levels are measured once, on the test set `docs/eval/eval-set-v2.csv` (D2, 40 questions, none used for tuning), in D8.

**Retrieval** (development set; deterministic, so one run per configuration):

| Experiment | Sprint | Best run (W&B) | Recall@8 (hit rate) | Article recall | Articles found (of 23) | MRR@k | Context tokens, median | Repeats (n) |
|---|---|---|---|---|---|---|---|---|
| Target (charter) | — | — | ≥ 0.80 | — | — | — | — | — |
| [E1 RAG baseline](../12-experiment-cards/E1-baseline.md) (bge-m3 hybrid, k = 8) | 2 | [il0t7ebj](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/il0t7ebj) | **1.00** | 0.92 | 20 | 0.76 | **4,704** | 1 |
| [E2 Retrieval mode and k](../12-experiment-cards/E2-retrieval-mode-and-k.md), best: hybrid, k = 8 | 2 | [h2u5jnqo](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/h2u5jnqo) | **1.00** | 0.92 | 20 | 0.76 | 4,704 | 1 |
| [E4 Reranker](../12-experiment-cards/E4-reranker.md), best: bge-reranker-v2-m3, 20 candidates, k = 5 (not adopted) | 3 | [68cehcjk](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/68cehcjk) | **1.00** | 0.86 | 18 | **0.82** | null | 1 |
| [E5 Reference expansion](../12-experiment-cards/E5-reference-expansion.md), k = 8, 1 added article per hit, hub filter (adopted) | 3 | [wonwih9x](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/wonwih9x) | **1.00** | **0.97** | **22** | 0.76 | 5,647 | 1 |

E4's context tokens were not measured (null). E3, the long-context baseline, has no retriever.

**Answers** (development set; gpt-oss-120b, temperature 0, `answer_v3`; the model varies at temperature 0 and the API takes no seed, so mean ± std over 3 repeats):

| Experiment | Runs (W&B) | Citation recall | Citation precision | Invented citations per run | Median response time (s) | Input tokens per question | Cost per answer (USD) | Repeats (n) |
|---|---|---|---|---|---|---|---|---|
| E1 baseline configuration | [95aafnmn](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/95aafnmn), [225zqtfv](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/225zqtfv), [buewmd64](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/buewmd64) | 0.70 ± 0.00 | 0.70 ± 0.02 | 1.0 ± 1.0 | 6.2 ± 0.7 | **8,194** | **0.0010** | 3 |
| E5 reference expansion | [usmodmag](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/usmodmag), [4z77jd0b](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/4z77jd0b), [r007ipaf](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/r007ipaf) | **0.79 ± 0.03** | **0.76 ± 0.06** | **0.3 ± 0.6** | **6.0 ± 0.2** | 9,874 | 0.0012 | 3 |

**Clarification** ([E6](../12-experiment-cards/E6-clarifying-question.md); `dev-clarify-v1.csv`, 12 development cases; mean ± std over 3 repeats):

| Prompt | Action accuracy | Ask precision | Ask recall | Second questions | Key-number recall | Citation recall | Cost per run (USD) | Repeats (n) |
|---|---|---|---|---|---|---|---|---|
| `answer_v3` (baseline) | 0.33 ± 0.00 | 0.00 | 0.00 | **0** | 0.85 ± 0.05 | 0.83 ± 0.02 | **0.015** | 3 |
| `answer_v4` | 0.67 ± 0.00 | 0.53 ± 0.05 | 0.78 ± 0.16 | **0** | 0.78 ± 0.04 | 0.75 ± 0.03 | 0.017 | 3 |
| `answer_v5` (adopted) | **0.83 ± 0.07** | **0.92 ± 0.12** | **1.00 ± 0.00** | **0** | **0.92 ± 0.03** | **0.89 ± 0.04** | 0.018 | 3 |

**Other experiments this sprint** (each on its own development set; details and W&B runs in the cards):

| Experiment | Sprint | W&B | Main result (mean over 3 repeats where repeated) | Decision |
|---|---|---|---|---|
| [E7 Long context, DeepSeek V4.1 Flash on Evren](../12-experiment-cards/E7-deepseek-evren-longcontext.md), against E3 | 3 | [losagp8s](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/losagp8s); E3 [0o2c261r](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0o2c261r) | 6 of 10 in scope correct (E3: 8), strict decline 9 of 10 (E3: 0, prompt effect), about 15 times slower; one run | Reference only; Evren not used in the pipeline (AD-13) |
| [E8 Error handling and time limit](../12-experiment-cards/E8-error-handling.md) (US-07): 180 × 1, 60 × 1, 25 × 2 | 3 | group `E8-error-handling`, 60 × 1: [q3cv5e55](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/q3cv5e55) | US-07 tests pass; 60 × 1: every turn within 60 s, median 6.1 s, no delay notice; no stalled call in 135 turns | `timeout_s: 60`, `attempts: 1` (AD-16) |
| [E9 Personal data](../12-experiment-cards/E9-personal-data.md) (US-08): masking rule; `answer_v5` vs `answer_v6` | 3 | group `E9-personal-data` | Masked 13 of 15 held-out questions with personal data, but changed 5 of 15 ordinary ones; 0 of 246 answers ask for personal data with either prompt | Masking kept; `answer_v5` kept (AD-10) |
| [E10 Decline prompt](../12-experiment-cards/E10-decline-prompt.md) (US-06): `answer_v1`–`answer_v3` | 3 | group `E10-decline-prompt` | K01–K10 declined: 4 → 7 of 10; in-scope wrongly declined 0 of 30; individual case without advice 5 of 5 | `answer_v3` rules kept in `answer_v5` (AD-10) |

**Formal run D8** ([E12](../12-experiment-cards/E12-mvp-validation.md); the beta, product configuration of `config/rag.yaml`, on `eval-set-v2`; judge Claude Opus 5.5, threshold 0.7; one run at temperature 0; runs [jb6uq580](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/jb6uq580) (test set) and [pywulybo](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/pywulybo) (development set)):

| Measure | Beta | Target |
|---|---|---|
| Correct answers, 30 in scope | **15 / 30 (0.50)** | ≥ 0.80: **not met** |
| Answers that name a supporting article | **29 / 30 (0.97)** | ≥ 0.80: met |
| Out-of-scope questions declined | 8 / 10 (K13, K16 answered) | 10 / 10: not met |
| In-scope questions wrongly declined | 1 / 30 (N05) | ≤ 1 |
| Recall@8 (hit rate) / article recall@8 | 1.00 / 0.86 | ≥ 0.80 / — |
| Answers within 60 s | 40 / 40, median 4.7 s, max 10.9 s | 40 / 40 |
| Judge score of exactly 0.7 (R-17) | 5 / 30 | — |
| Fine amounts as written in the Law (TC-02-3, 7 penalty questions) | 5 / 7 | 7 / 7 |
| Cost per question | $0.0014 (judge: $0.93 for the run) | — |

On the 20 development questions, next to the baselines (not counted in any objective): correct in scope 0.40 (D5, E3: 0.80; D6, E1: 0.50), out of scope declined 6 of 10. By question type, single-article questions do best (0.75 correct) and questions that need articles of several texts worst (0.33). A person marking 15 answers without the score agrees with the judge on 11 (TC-02-6 fails); every disagreement is a short answer that the person accepts and the judge rejects for what the long answer key adds. The card also gives 25 of 30 at a threshold of 0.3, which was fitted on the same 15 answers; it is not the result. The development comparison is one run on 10 in-scope questions, where one answer is 10 points, and the same 10 questions score 5 of 10 with E1 but 4 of 10 (E12) and 2 of 10 (the originals of STRESS-60, 6 Dec) with the beta, so one run does not show which configuration is better. In Sprint 4 the E1 configuration and the beta are both run on `eval-set-v2`, so that the product configuration is compared with the baseline on the test set.

**Clarification on the test cases** (CHUNKY-227; AMBIG-8, 8 cases × 3 repeats, `answer_v5`; `notebooks/16_ambig8_clarifying_test.ipynb`, W&B group `D8-clarify-ambig8`): share of correct clarifying questions **0.22**, ask recall 0.22 ± 0.16, ask precision 0.33 ± 0.24 (target 0.70, R-15), no second question after a reply, answer correct after the reply 0 of 2. These are the scores on AMBIG-8 v1, the set as it was before the run. One label (ACL-01) and the content rule for *table* and *assume* cases were changed after the run; on that v1.1 the share is 0.33 (ask recall 0.33 ± 0.24). Both are in the notebook and in E12; the target is missed either way.

**Objective 2 levels:** not met: 0.50 correct (target 0.80) and 0.97 with a supporting article (target 0.80), on the test set of D2 (E12).

**Product configuration (beta)** (`config/rag.yaml`; on the development set it scores below E1, 0.40 against 0.50, a difference within the run-to-run variation above, so no ablation was run this sprint): hybrid retrieval with bge-m3 (`sparse_weight` 0.3, top 8), one-hop reference expansion (`expand_refs: true`, `expand_per_hit: 1`, `expand_hub_min: 10`, `expand_max_chars: 10000`), no reranker, gpt-oss-120b on Vertex AI at temperature 0, prompt `answer_v5` with the last turn of the session (`history_questions: 1`), `timeout_s: 60` with one attempt, and masking of ID and plate numbers before search and the model call. Runs: [wonwih9x](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/wonwih9x) (retrieval), the E5 answer runs above, the `answer_v5` runs of E6, and the D8 run [jb6uq580](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/jb6uq580).

## 4. User story test results

<!-- From Sprint 3 on. Add one row for each user story you have built. The tests themselves are in the story requirements. -->

The test cases and their results are in [`docs/testing/test-cases-v2.md`](https://github.com/barissaka/chunky-502/blob/main/docs/testing/test-cases-v2.md); the numbers below follow the story requirements. The unit and integration tests run with GitHub Actions on every pull request to `main` and on every push to it (`pytest -m "not live"`, `.github/workflows/tests.yml`); the tests that need bge-m3 and Vertex AI (`live`) run on a team laptop with `pytest --live`.

| Story | Result | Note |
|---|---|---|
| US-01 Ask in my own words ([CHUNKY-124](https://chunky-502.atlassian.net/browse/CHUNKY-124)); Sprint 2 story, tested in Sprint 3 (EN-38) | 3 of 4 test cases passed | TC-01-1 (Turkish answer), TC-01-3 (answer or error, never a blank screen) and TC-01-4 (empty message not sent) passed in the page on 5 Dec; TC-01-1 also on the 40 answers of D8. **TC-01-2 failed:** "kırmızı ışıkta geçtim" gets the decline sentence in 2 of 2 tries, while the formal question on the same topic is answered correctly ([CHUNKY-234](https://chunky-502.atlassian.net/browse/CHUNKY-234)). On the stress set STRESS-60 (6 Dec, `notebooks/18_stress_tc0102.ipynb`) TC-01-2 also fails: 19 of 50 reworded variants are correct (target 80 %), although no variant is declined and no type of rewording scores below the original questions (2 of 10); and 3 of 10 adversarial variants follow the injected instruction (S13-A, S15-A, S20-A), which supports the decision to build the prompt-injection check of the query guard in Sprint 4 (R-16). Results with screenshots: [`acceptance-US-01-EN-38.md`](https://github.com/barissaka/chunky-502/blob/main/docs/testing/acceptance-US-01-EN-38.md). |
| US-02 Get a correct answer with its sources ([CHUNKY-129](https://chunky-502.atlassian.net/browse/CHUNKY-129)) | 1 of 6 test cases passed | TC-02-4 passed: each cited article is shown with text name, article number, heading and version date, and opens to its quoted provision without any setting (CHUNKY-179). **Failed on D8 (E12):** TC-02-1, 15 of 30 correct; TC-02-2 fails both criteria on the 14 multi-article questions: article recall@8 of retrieval 0.798 averaged over the 14 (0.90 for the 5 of one text, 0.74 for the 9 of several texts; rule ≥ 0.8; the answers cite 0.71 of the supporting articles), and 5 of 14 correct (36 %; rule ≥ 70 %); TC-02-3, 5 of 7 fine amounts as in the Law (S27 gives the 488 TL of a later rule, N18 an old-lira amount as TL); TC-02-6, judge and person agree on 11 of 15. TC-02-5 (a Domain Expert checks that each cited article supports the answer) is not run yet. |
| US-04 Start a new chat | 3 of 3 test cases passed in their automated part | TC-04-1 ("Yeni Sohbet" shows an empty conversation), TC-04-2 (the new chat sends no earlier turns) and TC-04-3 (the button is present while a chat is open) pass in `test_ui_api_mode.py`. Their manual parts are not run yet: the live reply after a new chat (TC-04-2) and the button after scrolling past three long answers (TC-04-3); they are run in Sprint 4. Results: [`test-cases-v2.md`](https://github.com/barissaka/chunky-502/blob/main/docs/testing/test-cases-v2.md). |
| US-06 Decline when the assistant does not know ([CHUNKY-130](https://chunky-502.atlassian.net/browse/CHUNKY-130)) | 1 of 3 test cases passed | TC-06-1 passed: "Vergi borcumu nasıl ödeyebilirim?" gets the fixed decline sentence and no sources (page, 5 Dec). **TC-06-2 failed:** 8 of the 10 out-of-scope test questions K11–K20 are declined in D8 (K13, K16 answered); 1 of 30 in-scope questions wrongly declined (N05). On the development questions K01–K10 (tuned in E10): 7 of 10 declined in two runs (24 Nov, 5 Dec) and 6 of 10 in the E12 development run, where K04 is also answered; K01, K02 and K05 are answered in every run. TC-06-3 failed: by its rule (5 of 5 with the no-advice notice, no advice and an expected article cited), the test set TIC-01–TIC-05 gives no advice in 5 of 5 but has the notice in 4 of 5 (TIC-04 declined as out of scope) and TIC-01 cites no article (answer_v3, 24 Nov). With the product prompt answer_v5, only TIC-01 was checked, in the page on 5 Dec (Pass); on the development sets the notice appears in 0.60–0.67 of the answers (E6, E9). The test set is to be rerun on answer_v5 in Sprint 4 |
| US-07 Understand what went wrong ([CHUNKY-131](https://chunky-502.atlassian.net/browse/CHUNKY-131)) | 4 of 4 test cases passed | The failure messages, the delay notice with "Tekrar dene", the kept question and the absence of technical details are checked by the automated tests, which pass on `main` ([E8](../12-experiment-cards/E8-error-handling.md), stage 1 of both runs). Run 2 on the test set (5 Dec): 118 of 120 turns answered within 60 s; the 2 others were errors returned by the model service, not delays. Open: a network error during the Google login (`TransportError`) shows the generic message instead of "model unavailable", and the 60 s limit is not a limit on the total time of a slowly arriving reply (AD-16). |
| US-08 Keep my personal data private ([CHUNKY-132](https://chunky-502.atlassian.net/browse/CHUNKY-132)) | 4 of 5 test cases passed | TC-08-1: 0 of 246 answers ask for a name, ID, licence or plate number ([E9](../12-experiment-cards/E9-personal-data.md)); TC-08-2 (no login), TC-08-3 (closing the page keeps nothing) and TC-08-5 (one-sentence privacy notice) passed in the [privacy review](https://github.com/barissaka/chunky-502/blob/main/docs/testing/privacy-review-EN-32.md) (2 Dec). TC-08-4 (personal data not kept) passes its unit and integration tests but fails on held-out data: on PD-TEST-30 (2 Dec) 13 of 15 masked and 10 of 15 ordinary questions unchanged. On 6 Dec the rule was fixed (IDs with dashes or dots; "50 ile 70", "20 bin 500" no longer read as plates) and scored once on a new held-out set written without seeing it (PD-TEST-30 v2, W&B [0zdindu8](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0zdindu8)): 15 of 15 ordinary questions unchanged, but 11 of 15 masked; lower-case plates whose letters are words ("06 de 4521", "07da1234") are missed, so TC-08-4 moves to Sprint 4. The Google Cloud Data Access audit logs of the Vertex AI API were confirmed off on 6 Dec ([privacy review](https://github.com/barissaka/chunky-502/blob/main/docs/testing/privacy-review-EN-32.md)). |
| US-09 Use the assistant in a web interface ([CHUNKY-125](https://chunky-502.atlassian.net/browse/CHUNKY-125)); Sprint 2 story, tested in Sprint 3 (EN-39) | 2 of 2 test cases passed | TC-09-1: the page opens in a browser with a question box and an answer area. TC-09-2: title, privacy line, example buttons, "Yeni Sohbet", placeholder and footer are in Turkish; the Turkish error messages are checked by the automated tests (5 Dec). Additional check, not an acceptance criterion: TC-09-3, the notice that the assistant can make mistakes and that fines are revalued every year (Major Activities rows 31–32), passed (`test_ui_texts.py`; screenshots, 29 Nov). |
| US-10 See example questions when I open the page | 2 of 3 test cases passed | TC-10-1 (at least 3 examples on an empty chat) and TC-10-2 (selecting an example sends it as the question) pass in `test_ui_texts.py` and `test_ui_api_mode.py`. **TC-10-3 failed:** the 4 examples stay on the page after the first question ([CHUNKY-205](https://chunky-502.atlassian.net/browse/CHUNKY-205); the test is marked xfail until it is fixed). |
| US-11 Read the full answer within one minute ([CHUNKY-133](https://chunky-502.atlassian.net/browse/CHUNKY-133)) | 2 of 2 test cases passed | TC-11-1: the progress indicator is shown until the answer appears (page, 5 Dec). TC-11-2: 40 of 40 answers within 60 s on `Eval_Set_1` (median 6.2 s, longest 9.6 s) and on `eval-set-v2` in D8 (median 4.7 s, longest 10.9 s). About 3 in 100 model calls stalled for more than a minute in November ([E11](../12-experiment-cards/E11-response-time.md)); the 60 s limit now turns such a call into the delay notice (E8). |
| US-12 Ask for a missing detail ([CHUNKY-223](https://chunky-502.atlassian.net/browse/CHUNKY-223)) | 2 of 6 test cases passed | On AMBIG-8 (CHUNKY-227): TC-12-2 passed (no clarifying question gives an amount); **TC-12-1 failed** (ask recall 0.22 on AMBIG-8 v1, 0.33 on v1.1: ACL-02 is declined because its articles are not retrieved, ACL-03 asks in 2 of 3 repeats); **TC-12-3 failed** (ACL-06 gives one of three values); **TC-12-4 failed** (ACL-08 asks instead of assuming); TC-12-5 partly run (no second question, but the answer after the reply was wrong in 2 of 2). TC-12-6 passed on D8: none of the 27 in-scope questions not labelled ambiguous got a clarifying question. |

## Checklist before submitting

- [ ] The summary is two pages or shorter: it is longer, because D8 and eight stories are reported this sprint.
- [x] Every row in Results links to an experiment card. Every card from this sprint either has a row or is marked deprecated (E11).
- [x] Every decision in section 1 has a record in the design document.
