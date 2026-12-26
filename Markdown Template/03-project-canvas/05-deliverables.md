# Deliverables

**Project:** Traffic rules and penalties assistant · **Team:** Chunky

The deliverables below are the artifacts that prove the milestones in [Milestones](02-milestones.md). Each one carries the same number and name on both pages. Each is due by the upload deadline of its sprint (27/10, 14/11, 05/12 and 30/12/2026), so that the peer group can review it before the end-of-sprint presentation; in Sprint 4, D10, D11 and D12 are due earlier, before the live review on 30/12/2026. The product is delivered in three builds: alpha (D7), beta (D9) and release candidate (D11).

The team writes no model card: no model is trained or fine-tuned. The question set and answer key (D2) have a datasheet (D13) that logs every decision behind their creation. The legal texts have no datasheet: they are used as published by their official sources, and D1 records those sources.

## Overview

| # | Deliverable | Kind | Due Date | Milestone it supports |
|---|---|---|---|---|
| D1 | Document set and Dataset Report | Solution | 21/10/2026 | M1 |
| D2 | Q&A Generation-Dataset v1 | Solution | 26/10/2026 | M2 |
| D3 | Default-state measurement report | Project management | 26/10/2026 | M2 |
| D4 | Project Charter v1 | Project management | 27/10/2026 | M3 |
| D5 | Long-context baseline experiment card | Solution | 13/11/2026 | M4 |
| D6 | RAG baseline experiment card | Solution | 14/11/2026 | M5, M6 |
| D7 | Alpha prototype | Solution | 14/11/2026 | M5, M6 |
| D8 | MVP validation experiment card | Solution | 06/12/2026 | M7, M8 |
| D9 | Beta release | Solution | 06/12/2026 | M7, M8 |
| D10 | Pilot test report | Project management | 22/12/2026 | M9 |
| D11 | Release candidate | Solution | 27/12/2026 | M10 |
| D12 | Final report | Project management | 27/12/2026 | M10 |
| D13 | Datasheet for Q&A Generation-Dataset v1 | Solution | 14/11/2026 | M5 |
| D14 | [Project Charter v2](README.md) | Project management | 14/11/2026 | M6 |

## Sprint 1

| Project Deliverable #: | D1: Document set and Dataset Report |
|---|---|
| Description: | The final list of legal texts the assistant draws on (the Highway Traffic Law No. 2918, the Highway Traffic Regulation and the four regulations added to widen the document set (driver courses, health requirements for drivers, vehicle inspection, electric scooters)), the text of each stored as a file in the Git repository, and a report that records the source and size of each text. |
| Acceptance Criteria: | 1. Every text in the list is taken from its official source (the consolidated text on mevzuat.gov.tr or the Resmî Gazete), in its Word (.docx) version, and its URL and retrieval date are recorded. 2. Every text is stored in the repository as its original file and one clean plain-text file. 3. The report states the number of articles and the token count of each text. 4. A check of 20 articles, chosen at random across the texts, against the official source finds 20 of 20 identical. 5. The list of texts in the report is the same as the list in the Scope Definition of [Project Executive Summary](01-project-executive-summary.md). |
| Due Date: | 21/10/2026 |
| Stakeholders: | Project team (AI developer role); Data provider: EGM Legal Department, which would keep these texts up to date after deployment |
| Approving Stakeholder(s): | Product Owner |

| Project Deliverable #: | D2: Q&A Generation-Dataset v1 |
|---|---|
| Description: | 40 questions with an answer key, used to evaluate retrieval and answers in every sprint: 30 questions the document set can answer and 10 it cannot. The questions are collected from real user questions (institutional FAQ pages, forums found by keyword search) and from target users; synthetic questions fill only question types with too few real questions and are labelled as synthetic. The answer key is written from the legal texts before any system is tested. Each question carries one type tag: answered from a single article; needs two or more articles of one text; needs articles from two or more texts; a violation described in the user's own words; out of scope. Each question also carries an ambiguity label: whether the question is ambiguous, that is, whether the answer key gives different answers depending on a condition the question does not state. The missing condition is one of four types (vehicle type, driver status, location, repeat offence), following Zamani et al. (2020). An ambiguous question also records its missing condition, a scripted user reply to the clarifying question and the answer key entry for that reply. The ambiguity labels are the reference against which the assistant's decision to ask a clarifying question is scored (D6, D8; Risk R-15). Example: a question about the penalty for drunk driving that does not say whether the driver is a commercial driver or whether it is a repeat offence, when the Law gives different sanctions for these cases. Stored as a file in the Git repository; every decision behind the set is logged in its datasheet (D13). In Sprint 3 the 20 questions used to tune the pipeline and the decline prompt in Sprint 2 (in scope: S01, S03, S09, S13, S14, S15, S20, S23, S25, S28; out of scope: K01–K10) were moved to a separate development set and replaced by 20 new questions, so the test set again holds 30 in-scope and 10 out-of-scope questions; development-set questions are not counted in any formal score. |
| Acceptance Criteria: | 1. The file holds 30 in-scope and 10 out-of-scope questions, each with one type tag, and none of them is in the development set. 2. Diversity: each of the four in-scope types has at least 5 questions. 3. Representation: every text in D1 is the source of at least 3 questions, and at least 15 of the 30 in-scope questions are traced to a real user question whose source is recorded. 4. Every in-scope question has an answer key entry that names the supporting article or articles, and a second team member has checked 30 of 30 entries against the legal text. 5. Every out-of-scope question has the expected response "declines" recorded, together with the fixed reply it expects (the out-of-scope reply). Prompt-injection attempts are not in D2: they are tested with the 10 adversarial variants of the stress set STRESS-60 (TC-01-2). A request for advice on an individual case is not an out-of-scope question: it expects what the texts say, with no advice, ending with the fixed advice notice (C-11, C-13). 6. At least 5 of the 30 in-scope questions are follow-ups that depend on another question in the set. 7. Every question is labelled as ambiguous or not; 4 of the 30 in-scope questions are ambiguous, each with its missing condition and a scripted user reply to the clarifying question. 8. At most 10 of the 30 in-scope questions are synthetic, each labelled as such. |
| Due Date: | 26/10/2026 |
| Stakeholders: | Project team (AI developer role); Quality Team |
| Approving Stakeholder(s): | Business Analyst |

| Project Deliverable #: | D3: Default-state measurement report |
|---|---|
| Description: | Results of the timed test in which participants answer questions with the official texts and a web search, without the assistant. It holds the default-state value of Objective 1: a median of 77 seconds. |
| Acceptance Criteria: | 1. 10 participants took part, each a licensed driver or a driving-licence candidate. 2. Each participant answered 3 questions from D2, and the time of all 30 attempts is recorded. 3. Each attempt is marked correct or incorrect against the D2 answer key. 4. The report states the median time to a correct answer and the median number of places consulted. 5. The default-state value written under Objective 1 in [Project Executive Summary](01-project-executive-summary.md) equals the median time in this report. |
| Due Date: | 26/10/2026 |
| Stakeholders: | Project Review Committee; project team |
| Approving Stakeholder(s): | Product Owner |

| Project Deliverable #: | D4: Project Charter v1 |
|---|---|
| Description: | The Sprint 1 sign-off version of all Project Canvas pages: the charter as signed off by the Product Owner after the Sprint 1 review (M3). It is revised in Sprint 2 as D14 Project Charter v2. |
| Acceptance Criteria: | 1. Every cell marked as required in the canvas templates is filled. 2. Every objective has at least one numeric success criterion. 3. Every milestone in [Milestones](02-milestones.md) has an associated deliverable on this page under the same number and name. 4. The feedback given at the Sprint 0 pitch is listed item by item, each with the page that addresses it or the reason it is not addressed. |
| Due Date: | 27/10/2026 |
| Stakeholders: | Project Review Committee; project team |
| Approving Stakeholder(s): | Product Owner |

## Sprint 2

| Project Deliverable #: | D5: Long-context baseline experiment card |
|---|---|
| Description: | Results of a long-context model (Claude Sonnet 5.5 through the Anthropic API) that receives the full document set (D1), with no retrieval, on the 20 questions of the development set: 10 in-scope and 10 out-of-scope questions. It is the comparison point for the RAG results in D6 and for the development-set run in D8, for information only; it is not run again (C-15). Experiment cards: [E3](../12-experiment-cards/E3-claude-longcontext-baseline.md), and the same set-up with DeepSeek V4.1 Flash on Evren in [E7](../12-experiment-cards/E7-deepseek-evren-longcontext.md). |
| Acceptance Criteria: | 1. All 20 questions of the development set are run, and the model ID, prompt and settings are recorded. 2. Each in-scope answer is scored correct or incorrect automatically, against the D2 answer key (Architecture AD-12), and each named article is scored as supporting or not supporting the answer. 3. The card reports, by question type: share of correct answers, share of answers that name a supporting article, number of out-of-scope questions declined (of 10), mean cost per question in USD and median response time in seconds. |
| Due Date: | 13/11/2026 |
| Stakeholders: | Project team (AI developer role); Project Review Committee |
| Approving Stakeholder(s): | Business Analyst |

| Project Deliverable #: | D6: RAG baseline experiment card |
|---|---|
| Description: | Results of the first RAG pipeline (472 chunks, one for each unit of D1) on the 10 in-scope questions of the development set, set side by side with D5 on the same questions. It shows where the baseline stands against the Objective 2 levels; because the pipeline is tuned on these questions, it is not a formal score. Experiment cards: [E1](../12-experiment-cards/E1-baseline.md), with the retrieval settings chosen in [E2](../12-experiment-cards/E2-retrieval-mode-and-k.md). The out-of-scope and ambiguous questions are first run on the RAG pipeline in D8. |
| Acceptance Criteria: | 1. The 10 in-scope questions of the development set are run through the pipeline of D7, and the generation model, embedding model, reranking model (if used), number of retrieved chunks (k), number of chunks kept after reranking (if used) and prompt are recorded. 2. The card reports the share of correct answers by question type, and the share of answers that name a supporting article, the median response time and the input tokens per question, next to the D5 values on the same questions. 3. The card reports Recall@k: the share of in-scope questions for which at least one supporting article of the answer key is among the retrieved chunks, and article recall@k: the share of supporting articles retrieved. 4. For each of the two 80% levels of Objective 2, the measured value is stated next to the level. |
| Due Date: | 14/11/2026 |
| Stakeholders: | Project team (AI developer role); Project Review Committee; Quality Team |
| Approving Stakeholder(s): | Business Analyst |

| Project Deliverable #: | D7: Alpha prototype |
|---|---|
| Description: | First integrated build of the assistant: a web chat interface connected to the RAG pipeline over the document set of D1. It runs on a team laptop. |
| Acceptance Criteria: | 1. A question typed in Turkish into the web interface returns an answer in Turkish: the 10 in-scope questions of the development set return a response without an error. 2. Every answer to an in-scope question shows at least one article reference (name of the text and article number). 3. The index holds 472 chunks, one for each unit reported in D1 (462 articles in force and 10 other units (annexes, schedules and provisions of the Law that could not be incorporated)): every unit ID appears in exactly one chunk, and with bge-m3 no unit needs a retrieval-only sub-chunk (Major Activities row 7). 4. A second team member starts the alpha from a clean copy of the repository by following the README: yes or no. |
| Due Date: | 14/11/2026 |
| Stakeholders: | AI customer: General Directorate of Security (EGM); AI users: drivers and driving-licence candidates |
| Approving Stakeholder(s): | Product Owner |

| Project Deliverable #: | D13: Datasheet for Q&A Generation-Dataset v1 |
|---|---|
| Description: | A datasheet for the question set and answer key of D2, kept in the [Datasheets](../11-datasheets/README.md) pages, that logs every decision that led to the dataset: why it was created, where the questions came from, how they were selected, labelled and checked, and what its limits are. It follows the questions of Gebru et al., "Datasheets for Datasets" (2021). |
| Acceptance Criteria: | 1. Motivation: the purpose of the set (measurement of Objectives 2 and 4) and who created it are stated. 2. Collection: every source is listed with its URL, access date, the keywords used to search it and the result of the terms-of-use check (A-05). 3. Selection: the numbers of questions collected, rejected and kept are stated, with the reason for each group of rejected questions (for example, procedural FAQ questions that the six texts cannot answer). 4. Composition: one table gives the number of questions by question type, by source text, real or synthetic, follow-up or not, and ambiguous or not with the type of missing condition; every number matches the D2 file. 5. Synthetic questions: for each, how it was written (by hand, or with a named model and prompt) and which question type needed it. 6. Labelling and answer key: the definitions of the five question types and of the ambiguity label, who wrote the answer key and the result of the second member's check (30 of 30). 7. Privacy: forum questions are stored without user names or licence plates (C-12). 8. Versioning and maintenance: the freeze date of v1 (26/10/2026), the D1 retrieval dates the answer key rests on and the effect of an amendment (C-02, R-05). 9. Known limitations, including how far the set represents the questions of real users. 10. The split into a development set and the test set is recorded: the 20 development questions, why they were moved (used to tune the pipeline and the decline prompt in Sprint 2) and the 20 questions that replaced them. |
| Due Date: | 14/11/2026 |
| Stakeholders: | Project team (AI developer role); Quality Team; Project Review Committee |
| Approving Stakeholder(s): | Product Owner |

| Project Deliverable #: | D14: [Project Charter v2](README.md) |
|---|---|
| Description: | The revised charter: all Project Canvas pages updated to address the feedback given at the Sprint 1 review on D4. The revised charter is the [Project Canvas](README.md) and its subpages. |
| Acceptance Criteria: | 1. The feedback given at the Sprint 1 review is listed item by item, each with the page that addresses it or the reason it is not addressed. 2. A change log lists every page changed since D4, with what changed. 3. The Objective 2 levels are the same as in D4. 4. Every milestone in [Milestones](02-milestones.md) has an associated deliverable on this page under the same number and name, and every deliverable has the same number, name and sprint in [Release Plan](10-release-plan.md) and the [Project Canvas](README.md). |
| Due Date: | 14/11/2026 |
| Stakeholders: | Project Review Committee; Quality Team; project team |
| Approving Stakeholder(s): | Product Owner |

## Sprint 3

| Project Deliverable #: | D8: MVP validation experiment card |
|---|---|
| Description: | Results of the beta (D9) on the fixed set of 30 in-scope questions and the 10 out-of-scope questions of D2. It holds the measurement of Objective 2. Experiment card: [E12](../12-experiment-cards/E12-mvp-validation.md). |
| Acceptance Criteria: | 1. All 40 questions are run on the build delivered as D9, and the settings are recorded. 2. Each in-scope answer is scored automatically against the D2 answer key by the judge model of D5 and D6 (Claude Opus 5.5 through the Anthropic API, Architecture AD-13); the scoring configuration and threshold are recorded. 3. The card states the share of correct answers and the share of answers that name a supporting article, each next to its Objective 2 target. 4. The card reports the five measures of D5 and Recall@k by question type for the beta; the beta is also run on the 20 questions of the development set, and those values stand in a separate table next to the D5 and D6 values, marked as not counted in any objective. 5. The card reports how the assistant handles the questions of D2 labelled ambiguous: the precision and recall of the decision to handle the missing condition (ask a clarifying question, answer every case in a table, or answer for the usual case and state the assumption; Architecture, section 5, step 6) instead of giving a plain answer, against the ambiguity labels of D2, and the share of those answers that are correct (after the scripted reply when the assistant asks). 6. The card reports how many of the 30 in-scope answers have a judge score of exactly 0.7, the pass threshold (Risk R-17). 7. D2 holds no follow-up questions: follow-up questions are in the FOLLOW-10 set and are measured in Sprint 4 with US-03 (TC-03-1); the card states this, and the two Objective 2 shares are given on all 30 in-scope questions. |
| Due Date: | 06/12/2026 (moved from 05/12/2026 with the Sprint 3 upload deadline) |
| Stakeholders: | AI customer: General Directorate of Security (EGM); Project Review Committee; Quality Team |
| Approving Stakeholder(s): | Business Analyst |

| Project Deliverable #: | D9: Beta release |
|---|---|
| Description: | Build of the assistant that the pilot participants use in the Sprint 4 test. It contains the four features of the Scope Definition: questions in the user's own words, article reference, sanctions for a violation and out-of-scope handling. Follow-up questions within a session are not yet supported: they are built in Sprint 4 (US-03) and delivered with D11. Its settings were chosen in the experiment cards [E4](../12-experiment-cards/E4-reranker.md) (reranker, not adopted), [E5](../12-experiment-cards/E5-reference-expansion.md) (reference expansion) and [E6](../12-experiment-cards/E6-clarifying-question.md) (clarifying question). |
| Acceptance Criteria: | 1. On the 30 in-scope questions of D2, at least 80% of answers are correct and at least 80% of answers name an article that supports the answer (Objective 2; results in D8). 2. Every answer to an in-scope question shows the article reference, the quoted provision and the version date of the text. 3. 40 of 40 D2 questions return a response without an error. 4. Every item recorded in the go/no-go decision of M6 is closed or has a recorded reason for staying open. |
| Due Date: | 06/12/2026 (moved from 05/12/2026 with the Sprint 3 upload deadline) |
| Stakeholders: | AI customer: General Directorate of Security (EGM); AI users: pilot participants (drivers and driving-licence candidates) |
| Approving Stakeholder(s): | Product Owner; Business Analyst |

## Sprint 4

| Project Deliverable #: | D10: Pilot test report |
|---|---|
| Description: | Results of the timed usability test and the post-test survey with the pilot participants, and of the out-of-scope test. It holds the measurements of Objectives 1, 3 and 4 and the survey counts for the business outcomes. |
| Acceptance Criteria: | 1. 10 participants completed 3 timed questions each with the beta (30 attempts) and the post-test survey, and the report states how many of them also took part in D3. 2. The report states the median time to a correct answer, next to the target of under 77 seconds, the default-state value of D3 (Objective 1). 3. The report states how many participants would use the assistant again and how many rate the answers 4 or 5 for clarity on the 5-point scale, each next to the target of 7 of 10 (Objective 3). 4. The report states how many of the 10 out-of-scope questions were declined with the expected response, as checked automatically against the fixed reply recorded in D2 (Objective 4). 5. The report gives the survey count for each business outcome of Objectives 1 to 4. 6. Every survey question cites the published instrument or source it is taken from. |
| Due Date: | 22/12/2026 |
| Stakeholders: | AI customer: General Directorate of Security (EGM); Project Review Committee |
| Approving Stakeholder(s): | Product Owner |

| Project Deliverable #: | D11: Release candidate |
|---|---|
| Description: | Final build of the assistant, with the changes made after the pilot. It is the build shown in the live demo, on the host laptop and, as an option added in Sprint 4, on Google Cloud Run (CHUNKY-141). |
| Acceptance Criteria: | 1. Re-run after the last change, on the 30 in-scope questions of D2: at least 80% of answers are correct and at least 80% name an article that supports the answer. 2. 10 of 10 out-of-scope questions of D2 are declined with the fixed reply recorded for them in D2 (Objective 4). 3. The question set supplied by the Project Review Committee, not seen by the team before, is run in full and every answer is recorded. 4. In the live demo, every question of the demo script returns a response without an error. 5. At least 4 of the 5 follow-up questions of D2, each asked after the question it depends on in the same session, are answered correctly (US-03; Risk R-14). |
| Due Date: | 27/12/2026 |
| Stakeholders: | AI customer: General Directorate of Security (EGM); AI users: drivers and driving-licence candidates |
| Approving Stakeholder(s): | Project Review Committee, acting for the AI customer; Product Owner |

| Project Deliverable #: | D12: Final report |
|---|---|
| Description: | Report of the project's results against its objectives, with the lessons learned. |
| Acceptance Criteria: | 1. For each of the four objectives, the report states the target, the measured value and the deliverable that holds the measurement (D3, D8, D10 or D11). 2. Every metric in the report links to an experiment card (D5, D6 or D8) or to D10. 3. The lessons learned section has at least one entry for each of the four sprints. 4. A known-limitations section lists at least the hosting conditions of the AI customer that the build does not meet (A-06, R-19) and the questions affected by amendments (R-05). |
| Due Date: | 27/12/2026 |
| Stakeholders: | Project Review Committee; AI customer: General Directorate of Security (EGM) |
| Approving Stakeholder(s): | Project Review Committee |
