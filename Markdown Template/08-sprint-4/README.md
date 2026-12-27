# Sprint 4 Welcome Page

Welcome.

This is the main page of "Sprint 4", the last sprint of the project, made by the Chunky team.

**Sprint goal**

Assemble the final product, with the improvements we and our reviewers judged necessary, and prepare the live demo of 30 December 2026.

**Deliverables of Sprint 4**

- [X] **Welcome page** (`README.md` in the sprint folder): the sprint goal, what we achieved, links to the other deliverables, and the Git commit we submit.
- [X] **Definition of Ready and Done:** [`03-definition-of-ready-definition-of-done.md`](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/03-definition-of-ready-definition-of-done.md)
- [x] **Burndown chart** for the whole sprint, from Jira: [`04-burndown-chart.md`](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/04-burndown-chart.md)
- [X] **Retrospective:** [`02-sprint-4-retrospective.md`](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/08-sprint-4/02-sprint-4-retrospective.md)
- [ ] **Last sprint's review page:** our answer to every item of the Sprint 3 review, with a link to the fix of every accepted item. Fixes are in [#78](https://github.com/barissaka/chunky-502/pull/78) (CHUNKY-247) and [#86](https://github.com/barissaka/chunky-502/pull/86) (CHUNKY-246).
- [ ] **Technical summary:** the final test results, and the final system against the baseline and the charter's success criteria: [`01-review-committee-technical-summary.md`](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/08-sprint-4/01-review-committee-technical-summary.md)
- [X] **Experiment cards** of this sprint (E13–E16), with their W&B runs: [`12-experiment-cards/`](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/README.md)
- [X] **Final test results** of all 13 user stories: [`test-cases-v2.md`](https://github.com/barissaka/chunky-502/blob/main/docs/testing/test-cases-v2.md#final-results) and the [test results log](https://github.com/barissaka/chunky-502/blob/main/tests/results/results.md)
- [ ] **Final documents**, describing the system we demo: [design document](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/11-system-architecture-design-document.md), [SBOM](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/10-software-bill-of-materials.md), [data cards](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/11-datasheets/README.md) and the project [README](https://github.com/barissaka/chunky-502/blob/main/README.md)
- [ ] **Pilot** with participants (D10): [`docs/pilot/`](https://github.com/barissaka/chunky-502/tree/main/docs/pilot)
- [ ] **Final Jira backlog export:** [`docs/backlog/`](https://github.com/barissaka/chunky-502/tree/main/docs/backlog)
- [ ] **Final demo** in class on 30 December 2026.

## Sprint 4 · Product

**Submitted Commit:** `<commit>`

**What we achieved:**

- **The final product is assembled and runs end to end**, from the question in the web page to the answer with its cited articles. Its quality targets are only partly met: 35 of 50 test cases and 7 of 13 user stories pass.
- **New in the product:**
  - Interaction log and operator log view, with date and outcome filters; ID and plate numbers are masked (US-13, [CHUNKY-222](https://chunky-502.atlassian.net/browse/CHUNKY-222), [#79](https://github.com/barissaka/chunky-502/pull/79)).
  - The page shows the six legal texts with their official links and retrieval dates (US-05, [CHUNKY-138](https://chunky-502.atlassian.net/browse/CHUNKY-138), [#81](https://github.com/barissaka/chunky-502/pull/81)). The README explains how to replace a text.
  - Example questions disappear after the first question, and "Yeni Sohbet" stays visible while scrolling (US-10, US-04, [CHUNKY-205](https://chunky-502.atlassian.net/browse/CHUNKY-205), [#83](https://github.com/barissaka/chunky-502/pull/83)).
  - More lower-case licence plates are masked (US-08, [CHUNKY-238](https://chunky-502.atlassian.net/browse/CHUNKY-238), [#85](https://github.com/barissaka/chunky-502/pull/85)).
- **Cloud deployment:** the assistant can also run on Google Cloud Run, with the same pipeline and configuration ([CHUNKY-141](https://chunky-502.atlassian.net/browse/CHUNKY-141), [#89](https://github.com/barissaka/chunky-502/pull/89), [Dockerfile](https://github.com/barissaka/chunky-502/blob/main/Dockerfile), [instructions](https://github.com/barissaka/chunky-502/blob/main/README.md#cloud-deployment-google-cloud-run)).
- **Easier to check:** a sample mode tests the installation and the retrieval on Windows, macOS or Linux, without a language model or a Google Cloud account ([CHUNKY-142](https://chunky-502.atlassian.net/browse/CHUNKY-142), [#92](https://github.com/barissaka/chunky-502/pull/92), [instructions](https://github.com/barissaka/chunky-502/blob/main/README.md#quick-check-without-a-language-model-sample-mode)). Checked from a fresh clone on macOS 14.6 (Apple silicon) on 27 Dec 2026: 3 of 3 questions retrieve their expected article first ([results](https://github.com/barissaka/chunky-502/blob/main/tests/results/results.md#2-dataset-and-manual-tests)).
- **Experiments**, tracked in the public W&B project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag). None of the changes tested was adopted, so the product keeps `answer_v5` and 8 retrieved articles ([`config/rag.yaml`](https://github.com/barissaka/chunky-502/blob/main/config/rag.yaml)):
  - [E13](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E13-retrieval-grid.md), more retrieved articles and references: 48 instead of 46 of 53 supporting articles found, but citation recall fell from 0.678 to 0.656.
  - [E14](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E14-answer-v7.md), prompts `answer_v7` and `answer_v8`: both failed the pass rule set before the run.
  - [E15](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E15-stress-answer-v9.md), prompt `answer_v9` for everyday wording and injected instructions: injected instructions followed fell from 3 to 1 of 10, but TC-01-2 still fails.
- **Final evaluation** ([E16](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E16-final-evaluation.md)) on the 40 test questions of [`eval-set-v2.csv`](https://github.com/barissaka/chunky-502/blob/main/docs/eval/eval-set-v2.csv), 3 runs per system. The gain in correct answers is within the variation between runs; the clear gain is in declining out-of-scope questions. Of the 117 answer-key articles behind the 45 wrong replies, 82 were given to the model, so most errors come from reading the articles, not from finding them.

| Measure | Sprint 2 baseline (E1) | Final system | Target |
|---|---|---|---|
| Correct answers, 30 in-scope questions | 13.7 ± 1.5 (46%) | 15.0 ± 1.0 (50%) | at least 24 (80%) |
| Answers that name a supporting article | 90 of 90 (100%) | 83 of 86 (96.5%) | at least 80% |
| Out-of-scope questions declined, mean | 0 of 10 | 8.3 of 10 | 10 of 10 |
| Median response time | 4.5 s | 4.4 s | at most 60 s for every answer |

- **LLM judge check** ([CHUNKY-236](https://chunky-502.atlassian.net/browse/CHUNKY-236), [#90](https://github.com/barissaka/chunky-502/pull/90)): the new rubric (v2) agrees with a person on 12 of the 15 answers used to write it and on 10 of 15 held-out answers (target 12). The scores above should be read with this limit.
- **User stories:**
  - Pass: US-04, US-05, US-07, US-09, US-10, US-11, US-13.
  - Fail: US-01 (3 of 4 test cases pass), US-02 (1 of 6), US-03 (1 of 2), US-06 (1 of 3), US-08 (4 of 5), US-12 (1 of 6). The causes are in the [test cases](https://github.com/barissaka/chunky-502/blob/main/docs/testing/test-cases-v2.md) and in the [US-03 acceptance test](https://github.com/barissaka/chunky-502/blob/main/docs/testing/acceptance-US-03-EN-50.md).
- **Automated tests** (26 December 2026): 468 passed, 0 failed, 1 expected failure, 6 skipped.
- **Pilot (D10):** `<number of participants, date and main results>`

## Project close

Sprint 4 is the last sprint, so the open points below are recorded as known limits and are not planned as further work.

- **Correct answers (US-02):** Objective 2 is not met. The model sometimes applies the wrong case or condition, or gives an old-lira amount as TL.
- **Everyday wording (US-01):** "kırmızı ışıkta geçtim" is declined, because the article with the penalty is not retrieved.
- **Follow-up questions (US-03):** 7.67 of 10 second answers are correct on average (target 8).
- **Out-of-scope questions and individual cases (US-06):** some related but out-of-scope questions are answered, and one of five individual-case questions gets advice without the notice.
- **Missing details (US-12):** the assistant does not ask for a missing detail reliably, and asks again after "bilmiyorum".
- **Personal data (US-08):** some plates written in lower case with spaces are not masked (3 of 15 on the last held-out set).
- **Prompt injection (R-16):** there is no check before the model call.

**If the project were continued**, the first steps would be a larger answer model, a check of each amount against the cited article, a better search for messages that contain no question, and a check for injected instructions.
