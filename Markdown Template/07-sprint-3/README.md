# Sprint 3 Welcome Page

Welcome.

This is the main page of "Sprint 3" made by the Chunky team.

Sprint goal

The whole pipeline, user interface included, runs end to end and improves on the Sprint 2 baseline, with every experiment tracked.

Deliverables of Sprint 3

- [X] **Welcome page** (`README.md` in the sprint folder): the sprint goal, what we achieved, links to the other deliverables, and the Git commit we submit.
- [X] **Definition of Ready and Done** [`03-definition-of-ready-definition-of-done.md`](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/03-definition-of-ready-definition-of-done.md).
- [X] **Burndown chart** for the whole sprint, from Jira  [`04-burndown-chart.md`](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/04-burndown-chart.md)
- [X] **Retrospective** (sprint folder): every "what went bad" row has an action and an owner. [Retrospective](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/07-sprint-3/02-sprint-3-retrospective.md)
- [X] **Last sprint's review page** (sprint folder): our answer to every item of the [Sprint 2 review](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/05-sprint-2/04-sprint-2-review-page.md) and, for every accepted item, a link to its fix (CHUNKY-229).
- [X] **Technical summary** ([`01-review-committee-technical-summary.md`](01-review-committee-technical-summary.md)), and one experiment card for each experiment run this sprint (E4–E12), in [`12-experiment-cards/`](../12-experiment-cards/README.md), with their W&B runs.
- [X] **Design document** ([`11-system-architecture-design-document.md`](../11-system-architecture-design-document.md), v1.6): a record for every decision taken this sprint (AD-05, AD-10, AD-11, AD-13, AD-15, the new AD-16), and the diagram and RAG parameters as the system is now.
- [X] **SBOM** ([`10-software-bill-of-materials.md`](../10-software-bill-of-materials.md)): every model tried this sprint, including DeepSeek V4.1 Flash on Evren (E7).
- [X] **Jira backlog export** (`docs/backlog/`). The current export is [`chunky-jira-backlog-2026-12-06.xlsx`](https://github.com/barissaka/chunky-502/blob/main/docs/backlog/chunky-jira-backlog-2026-12-06.xlsx). The Markdown files in the same folder are earlier snapshots (27/10 and 10/11/2026) and their statuses are out of date (for example, EN-06 and EN-07 have been Done since Sprint 2); they are not edited, because any change to them is checked and synced to Jira by the Jira sync workflow. A final export follows at the end of Sprint 4. *(Added 23 Dec 2026, Sprint 3 review A.5, item #45; CHUNKY-246.)*
- [X] **Formal run (D8)** of the beta on the 40 test questions of D2, in [E12](../12-experiment-cards/E12-mvp-validation.md).
- [X] **User story test results** for the stories of this sprint, in section 4 of the technical summary and in [`docs/testing/test-cases-v2.md`](../../docs/testing/test-cases-v2.md).


## Sprint 3 · Beta

**Goal:** The whole pipeline, user interface included, runs end to end and improves on the Sprint 2 baseline, with every experiment tracked.

**Submitted Commit:** 18454f29a47361ea6f1742fa338416ef2968f677

**What we achieved:**

- **Sprint goal partly met:** the pipeline and the beta, user interface included, run end to end and every experiment is tracked in W&B; retrieval, citations and speed improve on the Sprint 2 baseline (E1), but the answers do not (development set of E12: 0.40 correct against 0.50 for E1).
- **The beta runs end to end** on the team laptop: Streamlit chat page in Turkish, bge-m3 hybrid retrieval with one-hop reference expansion, gpt-oss-120b on Google Cloud Vertex AI with the prompt `answer_v5`, a 60 s time limit with Turkish error messages and "Tekrar dene", masking of ID and plate numbers, a fixed decline sentence for questions outside the six texts, a clarifying question with option buttons when a detail is missing, and the cited articles under each answer, each opening to its quoted provision. Settings in `config/rag.yaml`; how to run it in the [README](../../README.md).
- **Every experiment is tracked** in the public W&B project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), including the Sprint 2 baselines, logged from their result files:
  - Retrieval: a reranker ([E4](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E4-reranker.md)) was not adopted; reference expansion ([E5](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E5-reference-expansion.md)) raised citation recall from 0.70 to 0.79 on the development set and was adopted.
  - Prompts: `answer_v5` ([E6](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E6-clarifying-question.md)) for the clarify-or-answer rule (ask precision 0.92, recall 1.00 on 12 development cases); decline prompt ([E10](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E10-decline-prompt.md)): 7 of 10 out-of-scope development questions declined (4 before); `answer_v6` for personal data ([E9](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E9-personal-data.md)) not adopted, because `answer_v5` never asked for personal data.
  - Reliability and privacy: 60 s × 1 time limit ([E8](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E8-error-handling.md)); masking rule measured on a held-out set ([E9](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E9-personal-data.md)).
  - Long-context baseline with a second model, DeepSeek V4.1 Flash on Evren ([E7](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E7-deepseek-evren-longcontext.md)): 6 of 10 correct, against 8 of 10 for Claude Sonnet 5.5 ([E3](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/12-experiment-cards/E3-claude-longcontext-baseline.md)).
- **Formal run D8** ([E12](../12-experiment-cards/E12-mvp-validation.md)) on the 40 test questions of D2 (`docs/eval/eval-set-v2.csv`, none used for tuning):
  - Objective 2 is **not met**: 15 of 30 in-scope answers correct at the judge threshold of 0.7 (target 24); 29 of 30 name a supporting article (target 24, met).
  - 8 of 10 out-of-scope questions declined; 40 of 40 answers in Turkish and within 60 s (median 4.7 s); 5 of 7 fine amounts as written in the Law.
  - Retrieval is not the bottleneck (a supporting article in the top 8 for every question). The losses are wrong rules or amounts and long answer keys covered in part, and a person agrees with the judge on 11 of 15 answers, so the measure is checked again in Sprint 4.
  - Clarification on the 8 ambiguous test cases ([AMBIG-8](https://github.com/barissaka/chunky-502/blob/main/docs/eval/ambiguous_set.csv)): the share of correct clarifying questions is 0.33 (target 0.70).
- **User stories:** US-07, US-09 and US-11 pass all their test cases; US-01 passes 3 of 4, US-06 1 of 3 and US-08 4 of 5 (TC-08-4 fails on held-out data; fix of 6 Dec still misses 4 of 15 plates); US-02 (1 of 6) and US-12 (2 of 6) do not meet their acceptance criteria. Every failure is listed with its cause in section 4 of [the technical summary](https://github.com/barissaka/chunky-502/blob/main/Markdown%20Template/07-sprint-3/01-review-committee-technical-summary.md).
- **Privacy review** of the logs and the model requests: [`privacy-review-EN-32.md`](../../docs/testing/privacy-review-EN-32.md). Pilot protocol and survey for Sprint 4: [`docs/pilot/`](../../docs/pilot/).
- **Tests:** unit and integration tests in `tests/`, run on every pull request by GitHub Actions.
- Documents: [technical summary](01-review-committee-technical-summary.md), [design document](../11-system-architecture-design-document.md), [experiment cards](../12-experiment-cards/README.md), [test cases and results](../../docs/testing/test-cases-v2.md), [US-01 acceptance test](../../docs/testing/acceptance-US-01-EN-38.md).

**Next (Sprint 4):** the wrong rules and amounts found in D8, a second check of the judge and the answer keys, a new development set for clarification, the prompt-injection check (R-16), a total time limit for the model call, and the pilot with 10 participants.
