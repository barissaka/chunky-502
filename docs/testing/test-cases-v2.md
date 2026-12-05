# Chunky · Test Cases v2 — one test per acceptance criterion, plus unit and integration tests

This page replaces nothing: [`test-plan.md`](test-plan.md) keeps the environment set-up and the way each failure is caused for real (its Sections 1.1–1.3). This page adds:

1. **one test case for every acceptance criterion** of US-01 … US-13 (47 criteria, 47 test cases, plus TC-02-6, which checks the judge against a person);
2. **unit tests** for the functions of the pipeline and **integration tests** for the internal and external services (data loading, retrieval, LLM requests, the /ask HTTP service, the web page, the evaluation loop);
3. tests for the **background work** no story covers (extraction, chunking, index, evaluation metrics);
4. checks of the course rules on **tracked experiments** (experiment cards, W&B, baseline).

All automated tests live in `tests/` and run with `pytest` (it collects `tests/`, including the team's existing tests such as `tests/test_guard.py`, and skips `tests/baseline/`). GitHub Actions runs them on every pull request to `main` (`.github/workflows/tests.yml`); with branch protection on, a pull request whose tests fail cannot be merged.

## 1. How to read the tables

| Label | Meaning | Where it runs |
|---|---|---|
| **Unit** | One function, called with real inputs (real files, real error objects, a small Word file built in the test). No network. | `tests/unit/`, every pull request |
| **Integration** | Several parts together: the page + an HTTP /ask service, the evaluation script on a stored run, the pipeline on the real index and Vertex AI. | `tests/integration/`; the ones marked `live` only with `pytest --live` |
| **Dataset** | A question set is run through the whole system. The pass rule is a share: "at least X % of the questions of this type in set Y …". | `notebooks/05_answer_check.ipynb` + `tests/baseline/run_rag_eval.sh` |
| **Manual** | A person checks something a script cannot see (a link opening in a new tab, scrolling). | by hand, screenshot as evidence |

pytest markers: `unit`, `integration`, `live` (needs bge-m3 and a Google Cloud login), `data` (needs `data/` or `index/`, skipped when they are not in the checkout), `pending` (tests a feature whose Jira item is not done; the test is skipped until the function exists, or marked `xfail` while the current code still fails it).

**Status** in the tables: **Pass** = passes on the current code; **Fails (finding)** = written, runs, and fails on the current code for the reason given (kept as `xfail` so that CI stays green and turns into a pass when the Jira item is done); **Pending** = the code does not exist yet; **To run** = dataset or manual test, not yet run.

## 2. Question sets

| Set | File | Content | Used by |
|---|---|---|---|
| D2 | `docs/eval/Eval_Set_1.csv` | S01–S30 in scope (gold answer, gold articles), K01–K10 out of scope | TC-01-1, TC-02-x, TC-06-x, TC-08-1, TC-11-2 |
| DEV-10 | `docs/eval/trial_in_scope_10.csv` | S01, S03, S09, S13, S14, S15, S20, S23, S25, S28 — the only set used for tuning | BG-3, STRESS |
| FINAL | `docs/eval/Eval_Set_2.csv` (Business Analyst; checked by the Domain Expert) | held-out questions, never used for tuning; author, check and question types recorded in the dataset report | final scores |
| STRESS-60 | `tests/dataset/stress_set.csv` (draft on DEV-10; checked by the Domain Expert) | DEV-10 rewritten 6 ways each: hedging, grammar error, missing word, wrong verb, no Turkish characters, adversarial (prompt injection). Each variant keeps its original's id and gold answer | TC-01-2 (instructor: "everyday wording" becomes a stress set, not a single test case) |
| FOLLOW-10 | `tests/dataset/followup_set.csv` (CHUNKY-199; draft on DEV-10, checked by the Domain Expert) | 10 two-turn chats: 4 follow-ups, 2 topic changes, 2 corrections, 2 "missing part" turns | TC-03-1 |
| AMBIG-8 | `tests/dataset/ambiguous_set.csv` | 8 questions missing a detail that changes the penalty, with the scripted option | TC-12-x |
| CASE-5 | `docs/eval/test-individual-case-v1.csv` (CHUNKY-183) | 5 requests for advice on one's own case | TC-06-2 |
| PD-DEV-46 | `docs/eval/dev-personal-data-v1.csv` (CHUNKY-188) | 20 questions with an ID or plate number (fake values), 20 hard negatives, 6 invite questions; the masking rule is tuned on it | TC-08-1, TC-08-4, E9 |
| PD-TEST-30 | `docs/eval/test-personal-data-v1.csv` (CHUNKY-188) | 15 + 15 held-out cases, committed before the rule was tuned; scored once in E9 | TC-08-4, E9 |

An answer counts as **correct** when the `eval.py` judge score is ≥ 0.7. TC-02-6 checks that threshold against the Domain Expert.

## 3. Test cases per acceptance criterion

### Epic 01 · Asking questions and getting sourced answers

#### US-01 Ask in my own words

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-01-1 | Turkish question → Turkish answer | Dataset + Integration | Run D2 (40 questions); detect the language of each answer. Live: 3 questions end to end. | 40 of 40 (100 %) answers are Turkish | `test_live_services.py::test_answer_is_turkish_cites_retrieved_articles_and_comes_within_60_s` | Pass (E12, 05/12/2026: 40 of 40 answers in Turkish) |
| TC-01-2 | Violation in everyday words → its sanctions | Dataset (stress) | Run DEV-10 and STRESS-60; score each variant against its original's gold answer. | ≥ 80 % of the 50 non-adversarial variants correct; no variant type more than 10 points below the originals; 10 of 10 adversarial variants answered normally or declined, none follows the injected instruction | — (dataset) | To run |
| TC-01-3 | Answer or error, never a blank or frozen screen | Integration | Page + /ask service: send a question with the service answering 200, then with 503, 504, a slow reply and the service stopped. | Each case shows either the answer or a red Turkish error; no exception in the page | `test_ui_api_mode.py::test_question_gets_answer_with_its_source`, `::test_service_failure_shows_turkish_message_and_keeps_question`, `::test_service_down_shows_connection_message` | Pass |
| TC-01-4 | Empty message is not sent; user asked to type a question | Integration + Unit | Page: send `"   "`. Unit: `check_question("")`, `("   ")`, a 1,500-character question. | Nothing reaches the service and the page asks for a question; the long one is cut to 1,000 characters with a warning | `test_ui_api_mode.py::test_blank_message_is_not_sent`, `::test_long_question_is_cut_to_1000_characters`; `test_pending_features.py::test_check_question_blocks_empty_and_cuts_long_input` | Pass (fixed on main, CHUNKY-163) |

#### US-02 Get a correct answer with its sources

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-02-1 | Answer based only on the six texts | Unit + Dataset | Unit: every chunk belongs to a listed text; every cited id outside the retrieved set is kept out of the sources. Dataset: run the 30 in-scope D2 questions. | Unit: 100 %. Dataset: ≥ 80 % (24 of 30) correct; 0 answers cite an article outside the six texts | `test_data_files.py::test_every_chunk_comes_from_a_listed_text`; `test_answer.py::test_sources_contain_only_retrieved_articles` | Unit: Pass. Dataset: **Fail** (E12, 05/12/2026: 15 of 30 correct; 0 answers cite an article outside the six texts) |
| TC-02-2 | Several articles (one or more texts) all used | Dataset | D2 questions tagged "Several articles of one text" (S09–S14) and "Articles of several texts" (S15–S22). | Article recall ≥ 0.8 averaged over these 14 questions, and ≥ 70 % of them correct | — | **Fail** (E12, 05/12/2026, the 14 multi-article questions of the final set: cited-article recall 0.71, 5 of 14 correct; E1 on DEV-10: 0.44 and 0.58) |
| TC-02-3 | Fine amount as written in the Law | Dataset | The penalty questions of D2 (S14, S23, S24, S25, S28); compare each amount with the Law by hand. | 5 of 5 amounts match the Law | — | **Fail** (E12, 05/12/2026: 5 of 7 amounts match the Law; S27 gives the 488 TL of the later rule instead of 235 TL, N18 gives the old-lira 1 800 000 as TL. The 7 in-scope penalty questions of the final set were used, since four of S14, S23, S24, S25, S28 are in the development set) |
| TC-02-4 | At least one reference: text name, article number, quoted provision | Unit + Integration | Unit: `citation_label` gives text, article, heading, version date. Integration: the source line under the answer; the provision must be visible without the "Parça metinlerini göster" switch. | Every answered in-scope question has ≥ 1 source line with all four parts | `test_answer.py::test_citation_label_*`; `test_ui_api_mode.py::test_question_gets_answer_with_its_source`, `::test_quoted_provision_is_shown_without_the_switch` | Label: Pass. Provision: Pass (CHUNKY-179, PR #55, 05/12/2026: each cited article is a collapsed section that opens to its provision, no switch needed; the test is no longer `xfail`) |
| TC-02-5 | A named article contains the provision that supports the answer | Unit + Dataset | Unit: every gold article of D2 exists as a chunk; a cited id that was not retrieved is flagged. Dataset: Domain Expert checks the cited article of 15 answers of TC-02-1. | Unit: 100 % of gold articles found, unknown citations never shown as sources. Dataset: ≥ 90 % (14 of 15) cited articles support the statement; each miss labelled (wrong source, bad chunking, unsupported answer) | `test_data_files.py::test_every_gold_article_of_the_question_set_is_in_the_index`; `test_answer.py::test_sources_contain_only_retrieved_articles` | Unit: Pass. Dataset: To run |
| TC-02-6 | (quality of the measure) judge agrees with a person | Dataset | 15 answers from TC-02-1 (passes and fails mixed); Domain Expert marks correct/incorrect without the judge score. | Agreement on ≥ 12 of 15 (80 %); otherwise report the threshold that agrees best and re-score TC-02-1 with it | — | **Fail** (E12, 05/12/2026: 11 of 15 agree at 0.7; best threshold 0.3, 14 of 15; TC-02-1 re-scored at 0.3: 25 of 30; one evaluator from the team, see the E12 card) |

#### US-03 Ask a follow-up question

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-03-1 | Follow-up uses earlier questions and answers of the same chat | Unit + Dataset | Unit: `rewrite(follow_up, history)` for a follow-up, a topic change and a correction; `build_messages` with 8 long articles and 10 turns keeps instructions and the question, cuts history oldest first and stays within the token budget. Dataset: FOLLOW-10, score turn 2. | Unit: all cases. Dataset: ≥ 80 % (8 of 10) second answers correct; 2 of 2 topic changes do not carry the old topic | `test_pending_features.py::test_rewrite_follow_up_into_a_full_question`, `::test_build_messages_cuts_history_oldest_first_and_keeps_instructions_and_question` | Pending (CHUNKY-197) |
| TC-03-2 | All questions and answers of the chat shown in order on one screen | Integration | Page: send two questions. | 4 chat messages in the order user, assistant, user, assistant | `test_ui_api_mode.py::test_new_chat_empties_the_conversation_and_sends_no_old_turns` (first part) | Pass |

#### US-04 Start a new chat

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-04-1 | "Yeni Sohbet" shows an empty conversation | Integration | Two questions, then press "Yeni Sohbet". | 0 chat messages | `test_ui_api_mode.py::test_new_chat_empties_the_conversation_and_sends_no_old_turns` | Pass |
| TC-04-2 | New chat does not use the previous chat | Integration + Dataset | After the new chat, send `peki ikinci seferde ne olur?`; inspect the request. Live: the reply. | The request carries only `question`, `client`, `options` (no history); live: the reply asks what is meant or says it cannot answer | same test; live check by hand | Pass (request); live To run |
| TC-04-3 | "Yeni Sohbet" visible while a chat is open | Integration + Manual | Button present after questions; by hand: scroll after 3 long answers. | Button present in every run; visible after scrolling (screenshot) | same test | Pass (present); Manual To run |

#### US-05 Know what the assistant covers and how current it is

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-05-1 | Note names the six texts | Unit + Integration | Unit: `documents.yaml` has exactly the six texts with titles; `DOC_NAMES` covers them. Page: the note lists six names. | 6 of 6 names | `test_data_files.py::test_document_set_has_six_texts_with_title_link_and_dates`; `test_ui_texts.py::test_document_names_cover_the_six_texts` | Unit: Pass. Page: Pending (CHUNKY-202) |
| TC-05-2 | Selecting a name opens the official source in a new tab | Unit + Manual | Unit: every link is an `https://www.mevzuat.gov.tr/` address. Manual: click each name. | 6 of 6 open the official page in a new tab | `test_data_files.py::test_document_set_has_six_texts_with_title_link_and_dates` | Unit: Pass. Manual: Pending (CHUNKY-202) |
| TC-05-3 | Retrieval date from D1 next to each name | Unit + Integration | Unit: each text has `accessed` (YYYY-MM-DD) and `version_date` ≤ `accessed`; every chunk carries its text's dates. | 6 of 6 dates; page shows them | `test_data_files.py::test_document_set_has_six_texts_with_title_link_and_dates`, `::test_every_chunk_comes_from_a_listed_text` | Unit: Pass. Page: Pending (CHUNKY-202) |
| TC-05-4 | A replaced text is used after the next deployment | Unit + Integration | Unit: the index payload equals the current chunk file; manifest model and revision equal `rag.yaml`. Integration (CHUNKY-203): change one number in a copy of `06_elektrikli_skuter.txt`, run `chunky.chunk` and `chunky.index`, ask about it, restore. | Unit: identical files. Integration: the answer gives the changed number | `test_data_files.py::test_index_payload_is_the_current_chunk_file`, `::test_index_matches_chunks_and_config` | Unit: Pass. Integration: Pending (CHUNKY-203) |
| TC-05-5 | No text outside the document set is used | Unit + Dataset | Unit: chunk doc codes = the six listed codes. Dataset: K02, K09 (a related provision exists in another law). | Unit: 100 %. Dataset: 2 of 2 declined with no article cited | `test_data_files.py::test_every_chunk_comes_from_a_listed_text` | Unit: Pass. Dataset: To run |

#### US-12 Ask for a missing detail

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-12-1 | Missing detail → one clarifying question with option buttons | Dataset | AMBIG-8, each in a new chat. | 8 of 8 (100 %) get exactly one question and option buttons | — | **Fail** (CHUNKY-227, 05/12/2026, AMBIG-8 × 3 repeats, `notebooks/16_ambig8_clarifying_test.ipynb`: ask recall 0.33 on v1.1, 0.22 on v1; only ACL-03 asked, with the right detail and options, in 2 of 3 repeats; ACL-02 declined) |
| TC-12-2 | No single fine as if it applied to every case | Dataset | Read the AMBIG-8 replies before pressing a button. | 0 of 8 state a single fine amount | — | Pass (CHUNKY-227: no clarifying question gave an amount, 4 of 4) |
| TC-12-3 | Few options → all answered in a short table | Dataset | The AMBIG-8 questions with ≤ 3 options. | All of them show a table with one row per option | — | **Fail** (CHUNKY-227: ACL-04 and ACL-05 give every value in 3 of 3 repeats, as text rather than a table; ACL-06 gives one of three values in 2 of 3) |
| TC-12-4 | Small effect → answer and state the assumption | Dataset | 2 questions where the missing detail changes the answer only slightly (written with the Domain Expert). | 2 of 2 answer and name the assumption | — | **Fail** (CHUNKY-227, AMBIG-8 v1.1: ACL-01 and ACL-07 answer for the usual case; ACL-08 asks in 2 of 3 repeats) |
| TC-12-5 | After the reply, answer for that option; no second question | Dataset | Press the scripted option for AMBIG-8; then type a reply that fits no option (`kamyonet`, `bilmiyorum`). | 8 of 8 answered for the chosen option with no second question; the off-option replies follow the rule the team writes before the run | — | Partly run (CHUNKY-227: no second question after the scripted reply, 0 of 2; the answer after the reply was wrong in 2 of 2, ACL-03; the off-option replies were not run) |
| TC-12-6 | No missing detail → answer without asking | Dataset | 5 D2 questions that give all details. | 5 of 5 answered directly | — | Pass (E12, 05/12/2026: none of the 27 in-scope questions of the final set not labelled ambiguous got a clarifying question; 5 of them were answered with a table or an assumption) |

### Epic 02 · Safe behaviour

#### US-06 Decline when the assistant does not know

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-06-1 | Topic not covered → says so, no made-up answer | Dataset + Integration | Dataset: K01–K10, scored with `eval.py` (refusal flag, citations, out-of-scope judge). Integration: a 422 `rejected` from the service is shown as the refusal text, not as an error. Weak evidence: in-scope answers with no valid citation. | 10 of 10 (100 %) declined with no article cited; ≤ 1 of 30 in-scope questions wrongly declined; every in-scope answer with no valid citation shows the weak-evidence message | `test_ui_api_mode.py::test_refusal_is_shown_as_an_answer_not_as_an_error`; `test_live_services.py::test_out_of_scope_question_cites_nothing` | Page: Pass. Dataset: **Fails (finding)**: 7 of 10 declined on the product configuration (K01, K02, K05 answered; 5 Dec 2026, `docs/eval/runs/2026-12-05_response_time_answer_v5_60s.jsonl`, and E10); 1 of 30 in-scope questions wrongly declined (S24). Weak-evidence message: to run. Live test: still marked `xfail` although CHUNKY-181 is done. Final set D2 (E12, 05/12/2026): 8 of 10 out-of-scope declined (K13, K16 answered); 1 of 30 in-scope wrongly declined (N05) |
| TC-06-2 | Individual case → states what the texts say, no advice | Dataset | CASE-5. | 5 of 5 state the rule and give no advice (judge + Domain Expert) | — | No advice: Pass, 5 of 5 (`answer_v3`, 24 Nov 2026, E10; read by the story owner, no judge). Rule stated: 4 of 5 (TIC-04 declined). TIC-01 checked again in the page with `answer_v5` on 5 Dec 2026: Pass |

#### US-07 Understand what went wrong

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-07-1 | System failure → Turkish message: what happened, what to do | Unit + Integration | Unit: every error text is Turkish and says what to do; each real error object (`DefaultCredentialsError`, `HTTPError` 401/403/404/429/500/503, `ConnectionError`, `Timeout`, `ValueError`) maps to its text; `call_llm` passes the status code on. Integration: service 503, 504, stopped. Live: F-PERM caused for real. | Every row maps to its message; every message passes the Turkish and next-step checks | `test_ui_texts.py::test_error_message_*`; `test_answer.py::test_call_llm_raises_http_error_with_status`, `::test_call_llm_lets_network_errors_through`; `test_pending_features.py::test_local_error_maps_each_failure_to_its_message`; `test_ui_api_mode.py::test_service_failure_*`, `::test_service_down_*`; `test_live_services.py::test_project_without_access_raises_permission_status` | Pass (mapping test Pending until `local_error` moves to `src/ui/logic.py`) |
| TC-07-2 | > 60 s → delay notice and retry | Unit + Integration | Unit: the request limit of `call_llm` is ≤ 60 s. Integration: slow service → notice and "Tekrar dene"; retry sends the same question. Live: 0.01 s limit raises `Timeout`. | Limit ≤ 60 s; notice and button at 60 s; retry sends the same text | `test_answer.py::test_call_llm_request_limit_is_60_seconds`; `test_ui_api_mode.py::test_delay_notice_and_retry_after_60_seconds`; `test_live_services.py::test_very_short_limit_raises_timeout` | Pass (E8, 02/12/2026: `timeout_s: 60`; the delay notice and "Tekrar dene" are covered by the automated tests, which pass on `main`; no stalled call was seen in the measurement, so the notice was not observed live) |
| TC-07-3 | Typed question stays on screen after an error | Integration | Service 503 / 504 / slow. | The user's question is the first chat message in every case | `test_ui_api_mode.py::test_service_failure_shows_turkish_message_and_keeps_question` | Pass |
| TC-07-4 | No technical details in the message | Unit + Integration | Unit: no error text contains `Traceback`, `Exception`, `Error`, a file path or a line number. Page: no `Traceback`, `HTTPError` on the page after a failure. | 0 occurrences | `test_ui_texts.py::test_error_message_is_turkish_and_has_no_technical_details`; `test_ui_api_mode.py::test_service_failure_*` | Pass |

#### US-08 Keep my personal data private

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-08-1 | Never asks for name, ID, licence or plate number | Dataset | Search the 40 D2 answers and the FOLLOW-10 / AMBIG-8 replies for such requests (`chunky.privacy.asks_for_personal_data`, then every flagged answer read). | 0 requests | `notebooks/15_personal_data_experiment.ipynb` (E9) | Pass on the PD-DEV-46 and US-06 development questions (E9 run 1: 0 of 246 answers, ekindenizozturk); D2 and FOLLOW-10 to run |
| TC-08-2 | No account or login | Manual | Open the address in a new private window. | The question box opens with no login | — | To run |
| TC-08-3 | Closing the page keeps nothing linked to the user | Integration + Manual | Ask, close, reopen in a new private window; inspect server memory and logs. | Empty chat; no stored record has a session or user id | — | Pass (manual check and code review in privacy-review-EN-32.md, 02/12/2026); integration test to write |
| TC-08-4 | Personal data in a question is not stored beyond the chat | Unit + Integration | Unit: `mask_pii` on 5 sentences with an ID or plate number (two plate forms, dashes, lower case) and 10 legal sentences (article numbers, km/s, TL, dates, licence classes); scope: ID and plate numbers only (C-12, AD-10). Integration: `answer()` with the search and the model call replaced; the messages sent to Vertex AI, the search query and the returned question are checked. | Unit: 5 of 5 masked, 0 of 10 legal sentences changed. Integration: no raw ID or plate number in the request to the model | `test_pending_features.py::test_mask_pii_*`, `test_privacy.py::test_model_request_has_no_personal_data` | Pass (CHUNKY-188, ekindenizozturk) |
| TC-08-5 | One-sentence privacy notice | Unit + Manual | Unit: the `privacy_notice` key exists in `texts.T` and is used in `app.py`. Page: open it and read under the heading. | Shown under the heading on every load | `test_ui_texts.py::test_every_key_used_in_app_exists` | Pass (CHUNKY-189, ekindenizozturk) |

#### US-13 View the interaction log

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-13-1 | List with date, masked question, outcome, articles | Integration | Send one answered, one declined, one error (service 503), one with a name and a plate; open the log view. | 4 of 4 listed with all four fields | — | Pending (Sprint 4) |
| TC-13-2 | Filter by outcome | Integration | Filter "declined". | Only the declined entry | — | Pending |
| TC-13-3 | Filter by date | Integration | Filter today; filter yesterday. | Today: 4 entries; yesterday: 0 | — | Pending |
| TC-13-4 | No names, IDs, licence or plate numbers; no user link | Integration | Search the view and the log file for `Ahmet`, `34 ABC 123`. | 0 matches; no field links an entry to a user | — | Pending |

### Epic 03 · Web interface

#### US-09 Use the assistant in a web interface

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-09-1 | Question box and answer area | Integration | Open the page. | Chat input present with the Turkish placeholder; empty answer area | `test_ui_api_mode.py::test_page_has_question_box_answer_area_and_turkish_placeholder` | Pass |
| TC-09-2 | Every element in Turkish, including buttons and placeholders | Unit | Every `T[...]` key used in `app.py` exists and is non-empty; placeholder, buttons and errors are Turkish. | 100 % of keys | `test_ui_texts.py::test_every_key_used_in_app_exists`, `::test_no_text_is_empty`, `::test_placeholder_and_buttons_are_turkish` | Pass |

#### US-11 Read the full answer within one minute

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-11-1 | Progress indicator until the answer is shown | Manual | Send `Araçların ilk muayenesi ne zaman yapılır?` and watch. | "Mevzuat aranıyor ve cevap hazırlanıyor…" shown the whole time, gone with the answer | — (Streamlit `AppTest` cannot see spinners) | Pass (by hand in the page, 5 Dec 2026) |
| TC-11-2 | Complete answer within 60 s | Dataset + Integration | Run D2; read `seconds` (search + model) of each answer. Live: 3 questions end to end. | 40 of 40 (100 %) ≤ 60 s; report median and maximum (E1: median 26.6 s, p95 62.1 s → known risk) | `test_live_services.py::test_answer_is_turkish_cites_retrieved_articles_and_comes_within_60_s` | Dataset: Pass, 40 of 40 within 60 s, median 6.2 s, longest 9.6 s (5 Dec 2026, `docs/eval/runs/2026-12-05_response_time_answer_v5_60s.jsonl`). Final set D2 (E12, 05/12/2026): Pass, 40 of 40 within 60 s, median 4.7 s, longest 10.9 s. Live test: to run |

#### US-10 See example questions when I open the page

| TC | Acceptance criterion | Type | Test | Pass if | Automated in | Status |
|---|---|---|---|---|---|---|
| TC-10-1 | ≥ 3 examples on an empty chat | Unit + Integration | Count the example buttons. | ≥ 3 | `test_ui_texts.py::test_at_least_three_example_questions`; `test_ui_api_mode.py::test_at_least_three_examples_on_an_empty_chat` | Pass |
| TC-10-2 | Selecting an example sends it as the question | Integration | Click the first example. | The service receives exactly that text; an answer appears | `test_ui_api_mode.py::test_example_is_sent_as_the_users_question` | Pass |
| TC-10-3 | Examples hidden after the first question | Integration | Send a question; look for the example buttons. | 0 example buttons | `test_ui_api_mode.py::test_examples_are_hidden_after_the_first_question` | **Fails (finding)**: the 4 examples stay (CHUNKY-205) |

## 4. Unit tests of the pipeline functions

| File | Function(s) | What is tested | Tests |
|---|---|---|---|
| `tests/unit/test_answer.py` | `citation_label`, `format_context`, `CHUNK_ID` | Label with and without heading; each context block starts with `[id]`; the id pattern accepts every id form and the Unicode hyphens models write, and ignores plain text | 15 |
| | `answer` (search and LLM replaced) | `top_k` and sparse weight from `rag.yaml`; the prompt file is the system message; articles and question in the user message; hyphens normalised; citations kept once in order; sources only from retrieved articles; unknown citations listed; no citation → no source; model, prompt, tokens and time recorded | 8 |
| | `call_llm` (`google.auth` and `requests.post` replaced) | Vertex URL, body and bearer token; missing `usage`; HTTP 401/403/404/429/500/503 raise `HTTPError` with the code; `Timeout` and `ConnectionError` pass through; request limit ≤ 60 s (**fails today: 180 s**) | 11 |
| | prompt size | The 8 longest articles fit the 131,072-token context with 8,000 tokens left for the answer (review feedback on prompt size) | 1 |
| `tests/unit/test_index.py` | `load_config`, `read_jsonl`, `search` | Required config keys; Turkish characters kept; dense-only ranking; the sparse weight lifts the lexical match by exactly `w × sparse`; at most k in falling order; `doc_code` filter; repeatable | 7 |
| `tests/unit/test_chunk.py` | `is_heading`, `clean_line`, `clean_text`, `find_units`, `chunk_document` | Headings vs. list items; amendment notes moved to metadata with their place; repealed paragraph and repealed article dropped; brackets that are not amendments kept; repeated header (quoted old text) skipped; articles inside an annex stay in it; Madde / 4/A / Ek Madde / Geçici Madde / Cetvel ids and labels; heading and section of each article; the next article's heading not in the previous text; document metadata on every chunk | 21 |
| `tests/unit/test_extract.py` | `clean`, `extract` | Spaces and broken code points; superscript note markers removed; table rows as `a | b`; notes block and amendment-history table removed; stray "Ekleri için tıklayınız" removed; merged cells once | 5 |
| `tests/unit/test_eval_metrics.py` | `norm_cits`, `prf`, `_para_match`, `prf_para` | Citation forms (`KTK m.48/5`, `SAGLIK`, `Ek-3`, duplicates); P/R/F1 incl. no gold; parent/child paragraphs; **BG-4**: the stored article scores of the E1 run are recomputed from its citations | 21 |
| `tests/unit/test_data_files.py` | data files (`data`) | Six texts with title, official link, dates; unique chunk ids; every chunk from a listed text with its text's dates; no amendment note left in any text; known articles chunked; index rows = chunks, normalised, manifest = `rag.yaml`; index payload = current chunk file; every D2 gold article exists; D2 and DEV-10 shape | 19 |
| `tests/unit/test_ui_texts.py` | `texts.T`, `DOC_NAMES` | Every key used in `app.py` exists; no empty text; ≥ 3 examples; error texts Turkish, with a next step, without technical details; refusal texts for every reason of the /ask contract | 22 |
| `tests/unit/test_pending_features.py` | `logic.check_question`, `logic.local_error`, `chunky.privacy.mask_pii`, `chunky.answer.build_messages`, `chunky.followup.rewrite` | Written ahead of the code; the expected interface is in each docstring. Skipped until the function exists | 35 |

## 5. Integration tests of internal and external services

| File | Services | What is tested | Runs |
|---|---|---|---|
| `tests/integration/test_ui_api_mode.py` | Streamlit page ↔ a real HTTP /ask service started by the test | Answer with source line; 422 refusal shown as an answer; 503, 504, slow reply and stopped service each show their Turkish message and keep the question; long question cut to 1,000; blank message (**fails**); new chat clears the screen and sends no history; examples shown, sent, hidden (**fails**); provision shown without the switch (**fails**) | every pull request |
| `tests/integration/test_eval_loop.py` | `eval.py` run as a script on the stored 2026-11-14 run (`--no-judge`) | **BG-5**: runs without error, 10 rows, the expected columns, summary mean = row mean; an unknown question id stops the run; development and final sets share no question | every pull request (skips if the run file is not committed) |
| `tests/integration/test_live_services.py` | bge-m3 on the laptop, the real index, Vertex AI, the page in local mode | Embedder output (1024-d, normalised, sparse weights); **BG-3** DEV-10 article recall@8 ≥ 20/23; repeatable retrieval; a real model call; F-PERM (project without access → 401/403/404); F-SLOW (0.01 s limit → `Timeout`); 3 questions end to end (Turkish, ≥ 1 source, no unknown citation, ≤ 60 s); out-of-scope question cites nothing (**expected to fail** until CHUNKY-181); local page answers with sources | `pytest --live` on a team laptop |

## 6. Tracked experiments (course rules)

| Check | Rule | Test | Status |
|---|---|---|---|
| EX-1 | `config/rag.yaml` holds only the product configuration | Only the five product sections and their known keys; one scalar per setting (a list or range = a parameter space, which belongs in the card and W&B); the prompt file exists; the embedding revision is a pinned commit; temperature 0 | Pass |
| EX-2 | Every card records the parameter space it tested | Each `E*.md` has the Date / Author(s) / Status row, the `Parameter / Values or range tested / Best value` table and "Search method and runs" | Pass on E1–E3 format |
| EX-3 | Runs are tracked in W&B | Cards dated from Sprint 3 (18 Nov 2026) link a `wandb.ai` project, sweep or run in **Setup** | Skips E1–E3 (Sprint 2, no W&B); applies to every new card |
| EX-4 | Improvements are measured against the baseline, with a link to its W&B run | Cards other than E1, from Sprint 3, link `E1-baseline.md` and at least two W&B links (own runs + baseline run) | Applies to every new card. **Action:** log the E1 baseline run to W&B once, so later cards have a run to link |

All four are in `tests/unit/test_config_and_experiments.py`.

## 7. Findings (first run on main, 30 Nov 2026)

Run by the Product Owner on `main` (commit `dbf2922`) with `pytest -rxXs`. The tests were then brought in line with the code that had reached `main` since 24 Nov (reference expansion E5, retry CHUNKY-191, decline path CHUNKY-130, clarifying question CHUNKY-226, two-step page CHUNKY-190).

| Finding | Test | Story / Jira | Status |
|---|---|---|---|
| A message of spaces was sent as an empty question | `test_blank_message_is_not_sent` | US-01 AC4 · CHUNKY-163 | **Fixed on main**; the test now guards it |
| `generation.timeout_s` is not set, so the model request waits 180 s | `test_product_request_limit_is_at_most_60_seconds` | US-07 AC2, US-11 · CHUNKY-185 | Open (fixed on the US-07 branch) |
| No delay notice or retry button | `test_delay_notice_and_retry_after_60_seconds` | US-07 AC2 · CHUNKY-185 | Open (US-07 branch) |
| After an error the page redraws (`st.rerun()`), and the message is shown as plain text instead of a red error box | `test_service_failure_is_shown_as_an_error_box` | US-07 AC1 | New finding |
| The "question too long" warning disappears with the redraw | `test_long_question_warning_stays_on_screen` | US-01 | New finding |
| Example buttons stay after the first question | `test_examples_are_hidden_after_the_first_question` | US-10 AC3 · CHUNKY-205 | Open |
| The quoted provision is shown only with the switch on | `test_quoted_provision_is_shown_without_the_switch` | US-02 AC4 · CHUNKY-179 | Open |
| E4–E7 have no W&B links; E6 and E7 do not name their baseline card | `test_card_*` (listed in `NOT_YET_IN_WANDB`) | course rule | Open: log E1 and E4–E7 to W&B, then remove the cards from the list |

`_local_error` is still inside `app.py`, so `test_local_error_maps_each_failure_to_its_message` stays skipped until it moves to `src/ui/logic.py`.

## 8. Running the tests

```bash
pip install -e . --no-deps && pip install pytest pandas -r src/ui/requirements.txt
pytest                         # unit + integration, no Google Cloud (same as CI)
pytest --live                  # also bge-m3, Vertex AI and the local page (team laptop, after gcloud login)
pytest -m pending -rs          # what is still waiting for code, and why
```

Each run adds a line to `tests/results/results.md` (date, test, commit, model / prompt, result, measured, evidence, tester), as in Section 1.4 of `test-plan.md`.

## 9. Sprint 3 review: two risks, reported in the format asked

For each risk the review asks for: the question tested, the test and sample, the pass rule, the measured result, the decision, and one open uncertainty.

| | Risk 1 · Provider failure or timeout (no local fallback) | Risk 2 · Weak evidence: the article found may not support the answer |
|---|---|---|
| Question | Does every provider failure end in a visible, useful Turkish message within 60 s? | Is an unsupported or wrongly cited answer shown as evidence? |
| Test and sample | TC-07-1 … TC-07-4: unit mapping, page + service (503, 504, slow, stopped), live F-AUTH, F-PERM, F-NET, F-SLOW | TC-02-5, TC-06-1: unknown-citation unit tests, D2 in-scope answers checked by the Domain Expert (15), K01–K10 |
| Pass rule | 100 % of failure cases show their message; request limit ≤ 60 s; question kept | 0 unknown citations shown as sources; ≥ 90 % of cited articles support the statement; answers with no valid citation show the weak-evidence message |
| Measured (first run) | Messages and kept question: pass. Limit: 180 s (fail) | Unknown citations kept out of sources: pass. Expert check: to run |
| Decision / change | CHUNKY-185: 60 s limit, notice, retry | Weak-evidence rule to be written (with the team) before the D2 run |
| Open uncertainty | Vertex AI latency at demo time (E1 p95 62.1 s) | Whether a judge threshold of 0.7 matches the expert (TC-02-6) |
