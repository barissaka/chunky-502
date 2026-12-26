# Story Requirements for Epic 03 · Web interface

<!-- Aligned with the Jira export of 2026-12-26 (project CHUNKY): status, points, owner, sprint, acceptance criteria and linked tasks.
     Jira is the source of truth for this backlog; this file is a snapshot for the sprint deliverable.
     That export holds epics, stories and tasks, not sub-tasks: sub-task rows come from the export of 2026-12-06 and later notes.
     Test case results are those of the final system (answer_v5) in docs/testing/test-cases-v2.md, 26 Dec 2026. -->

| Epic | Web interface |
|---|---|
| Summary | The web page through which users use the assistant: question box and answer area, Turkish interface texts, example questions, progress indicator and response time. Done when: US-09 to US-11 are done and every question of the live demo script returns a response without an error. |
| Document Owner |  |
| Release Target (Sprint) |  |
| Status | Done |
| Jira | [CHUNKY-118](https://chunky-502.atlassian.net/browse/CHUNKY-118) |

## Requirements

| # | User story title | User story description | Priority | Points | Owner | Sprint | Status | Jira |
|---|---|---|---|---|---|---|---|---|
| S1 | US-09 Use the assistant in a web interface | As a driver, I want to use the assistant in my web browser, so that I need to install nothing. | Highest | 5 | Barış SAKA | Sprint 2 | Done | [CHUNKY-125](https://chunky-502.atlassian.net/browse/CHUNKY-125) |
| S2 | US-11 Read the full answer within one minute | As a driver, I want to see that the assistant is working on my question and to read the full answer within one minute, so that I do not wonder whether the page is stuck while I am preparing or checking a rule. | High | 5 | Barış SAKA | Sprint 3 | Done | [CHUNKY-133](https://chunky-502.atlassian.net/browse/CHUNKY-133) |
| S3 | US-10 See example questions when I open the page | As a driving-licence candidate, I want to see example questions when I open the page, so that I know what to ask. | Low | 3 | Barış SAKA | Sprint 4 | Done | [CHUNKY-139](https://chunky-502.atlassian.net/browse/CHUNKY-139) |

## S1 · US-09 Use the assistant in a web interface

**User story:** As a driver, I want to use the assistant in my web browser, so that I need to install nothing.

**Result (26 Dec 2026):** Done in Jira. 3 of 3 test cases pass.

**Acceptance criteria**

- When the user opens the web address, the interface shall show a question box and an answer area.
- The system shall display all interface elements, including buttons and placeholders in Turkish.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Write all interface texts in Turkish and check them | Zehranur KUTLUYER |  | Done | [CHUNKY-166](https://chunky-502.atlassian.net/browse/CHUNKY-166) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-15 Set up the interface project and build the question box and answer area | Barış SAKA | 3 | Done | [CHUNKY-165](https://chunky-502.atlassian.net/browse/CHUNKY-165) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-09-1 | Question box and answer area | Integration | Open the page. | A question box with the Turkish placeholder and an empty answer area | **Pass.** · `test_ui_api_mode.py::test_page_has_question_box_answer_area_and_turkish_placeholder` |
| TC-09-2 | Everything in Turkish | Unit | Every text key the page uses exists in `texts.py`, is not empty, and buttons, placeholder and error messages are Turkish. | 100 % of keys | **Pass.** · `test_ui_texts.py::test_every_key_used_in_app_exists`, `::test_no_text_is_empty`, `::test_placeholder_and_buttons_are_turkish` |
| TC-09-3 | Mistakes and fine-revaluation notice on every page (additional check, not an acceptance criterion; Major Activities rows 31–32) | Unit + Manual | Unit: `T["ai_notice"]` says the assistant can make mistakes ("hata yapabilir") and that fines are revalued every year ("yeniden değerleme"), and `app.py` draws it under the question box. Manual: open the page, ask one question, look under the question box. | Unit passes; the notice is shown before and after an answer | **Pass.** Unit: Pass. Manual: Pass (screenshots 29 Nov) · `test_ui_texts.py::test_mistakes_and_revaluation_notice_is_on_every_page` |

## S2 · US-11 Read the full answer within one minute

**User story:** As a driver, I want to see that the assistant is working on my question and to read the full answer within one minute, so that I do not wonder whether the page is stuck while I am preparing or checking a rule.

**Result (26 Dec 2026):** Done in Jira. 2 of 2 test cases pass.

**Acceptance criteria**

- When the user submits a question, the interface shall show a progress indicator until the answer is displayed.
- When the user submits a question, the assistant shall display the complete answer within 60 seconds.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Add the progress indicator | Barış SAKA |  | Done | [CHUNKY-190](https://chunky-502.atlassian.net/browse/CHUNKY-190) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-33 Measure the response time on the 40 questions and optimise if needed | Barış SAKA | 3 | Done | [CHUNKY-191](https://chunky-502.atlassian.net/browse/CHUNKY-191) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-11-1 | Progress indicator | Manual | Send `Araçların ilk muayenesi ne zaman yapılır?` and watch. | "Mevzuat aranıyor ve cevap hazırlanıyor…" shown the whole time, gone with the answer | **Pass.** (by hand in the page, 5 Dec 2026) · — (Streamlit `AppTest` cannot see spinners) |
| TC-11-2 | Complete answer within 60 seconds | Dataset + Integration | Run D2; read `seconds` (search + model) of each answer. Live: 3 questions end to end. | 40 of 40 (100 %) ≤ 60 s; report median and maximum (E1: median 26.6 s, p95 62.1 s → known risk) | **Pass.** Dataset: Pass, 40 of 40 within 60 s on Eval_Set_1 (median 6.2 s, longest 9.6 s; 5 Dec, `2026-12-05_response_time_answer_v5_60s.jsonl`) and on the final set (median 4.7 s, longest 10.9 s; E12). Live (6 Dec 2026): Pass, every end-to-end answer within 60 s. See the E8 finding under TC-07-2. Final evaluation (25 Dec 2026, [E16](../12-experiment-cards/E16-final-evaluation.md), 3 runs): Pass, 120 of 120 within 60 s (median 4.4 s, 95th percentile 7.7 s, longest 9.1 s) · `test_live_services.py::test_answer_is_turkish_cites_retrieved_articles_and_comes_within_60_s` |

## S3 · US-10 See example questions when I open the page

**User story:** As a driving-licence candidate, I want to see example questions when I open the page, so that I know what to ask.

**Result (26 Dec 2026):** Done in Jira. 3 of 3 test cases pass.

**Acceptance criteria**

- When the user opens the interface with an empty chat, the interface shall show at least 3 example questions.
- When the user selects an example question, the interface shall send it as the user's question.
- When the user sends the first question, the interface shall hide the examples.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Add the example buttons that send the question and hide after the first question | Barış SAKA |  | Done | [CHUNKY-205](https://chunky-502.atlassian.net/browse/CHUNKY-205) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-53 Test US-10 "See example questions when I open the page" | Barış SAKA | 3 | Done | [CHUNKY-243](https://chunky-502.atlassian.net/browse/CHUNKY-243) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-10-1 | At least 3 examples | Unit + Integration | Open the interface with an empty chat. | ≥ 3 example questions shown | **Pass.** · `test_ui_texts.py::test_at_least_three_example_questions`; `test_ui_api_mode.py::test_at_least_three_examples_on_an_empty_chat` |
| TC-10-2 | Example is sent | Integration | Select the first example question. | The service receives exactly that text and an answer appears | **Pass.** · `test_ui_api_mode.py::test_example_is_sent_as_the_users_question` |
| TC-10-3 | Examples hidden after first question | Integration | Send the first question. | 0 example buttons on screen | **Pass.** (CHUNKY-205, PR #83, 23 Dec 2026; `main` at `8826f75`, 26 Dec 2026). Was: Fails (finding), the 4 examples stayed · `test_ui_api_mode.py::test_examples_are_hidden_after_the_first_question` |
