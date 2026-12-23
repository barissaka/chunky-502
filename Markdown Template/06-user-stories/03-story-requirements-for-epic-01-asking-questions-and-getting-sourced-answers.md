# Story Requirements for Epic 01 · Asking questions and getting sourced answers

<!-- Exported from Jira on 2026-11-10 (project CHUNKY); aligned with the Jira export of 2026-12-06. Jira is the source of truth for this backlog;
     this file is a snapshot for the sprint deliverable and is regenerated before each sprint review.
     Test cases updated on 2026-12-01 from docs/testing/test-cases-v2.md: each has a type (Unit, Integration, Dataset, Manual),
     a measurable pass rule and its status from the 1 Dec run on main (Pass, Fails (xfail), Pending, To run).
     Copy the test case tables into Jira before the next export. -->

| Epic | Asking questions and getting sourced answers |
|---|---|
| Summary | Users ask in their own Turkish words, receive a correct answer with its article, continue the conversation, and see what the assistant covers. Done when: US-01 to US-05 and US-12 are done and the Objective 2 targets are met in D8. |
| Document Owner |  |
| Release Target (Sprint) |  |
| Status | In Progress |
| Jira | [CHUNKY-116](https://chunky-502.atlassian.net/browse/CHUNKY-116) |

## Requirements

| # | User story title | User story description | Priority | Points | Owner | Sprint | Status | Jira |
|---|---|---|---|---|---|---|---|---|
| S1 | US-01 Ask in my own words | As a driver, I want to ask a question about traffic rules or penalties in my own Turkish sentences, so that I do not need to know legal terms or article numbers before I ask. | Highest | 8 | özge çalışkan | Sprint 2, Sprint 4 | In Progress | [CHUNKY-124](https://chunky-502.atlassian.net/browse/CHUNKY-124) |
| S2 | US-02 Get a correct answer with its sources | As a driving-licence candidate, I want a correct answer drawn from the official legal texts together with the article it rests on, so that I can rely on it and check it myself when I prepare for the exam. | Highest | 5 | özge çalışkan | Sprint 3, Sprint 4 | In Progress | [CHUNKY-129](https://chunky-502.atlassian.net/browse/CHUNKY-129) |
| S3 | US-03 Ask a follow-up question | As a driver, I want to ask a follow-up question about the answer I just received, so that I do not need to repeat my earlier question. | Medium | 5 |  | Sprint 4 | To Do | [CHUNKY-136](https://chunky-502.atlassian.net/browse/CHUNKY-136) |
| S4 | US-04 Start a new chat | As a driver, I want to open a new chat whenever I want, so that my next question is not mixed with the previous topic. | Low | 2 |  | Sprint 4 | To Do | [CHUNKY-137](https://chunky-502.atlassian.net/browse/CHUNKY-137) |
| S5 | US-05 Know what the assistant covers and how current it is | As a driving-licence candidate, I want to see which legal texts the assistant covers, how current they are, and open them, so that I know what I can ask, whether the rules are up to date, and can read the full text if I want. | Medium | 5 |  | Sprint 4 | To Do | [CHUNKY-138](https://chunky-502.atlassian.net/browse/CHUNKY-138) |
| S6 | US-12 Ask for a missing detail | As the General Directorate of Security (EGM), I want the assistant to ask the user for a detail that changes the penalty or the rule, so that citizens do not get a wrong fine and EGM does not give wrong information through the assistant. | Medium | 13 | özge çalışkan | Sprint 3, Sprint 4 | In Progress | [CHUNKY-223](https://chunky-502.atlassian.net/browse/CHUNKY-223) |

## S1 · US-01 Ask in my own words

**Acceptance criteria**

- When the user submits a question written in Turkish, the assistant shall return an answer in Turkish.
- When the user describes a violation in everyday words (for example, "kırmızı ışıkta geçtim"), the assistant shall return the sanctions the document set lays down for it.
- When the user submits a question, the assistant shall return either an answer or an error message, and the interface shall not freeze or show a blank screen.
- If the user submits an empty message, then the assistant shall not send it and shall ask the user to type a question.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Write the prompt rule for sanctions and block empty messages in the interface | özge çalışkan |  | Done | [CHUNKY-163](https://chunky-502.atlassian.net/browse/CHUNKY-163) |
| Test 10 everyday-word questions, with and without Turkish characters | Ekin Deniz Öztürk |  | Done | [CHUNKY-164](https://chunky-502.atlassian.net/browse/CHUNKY-164) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-16 Build the question endpoint that returns the answer in Turkish | özge çalışkan | 3 | Done | [CHUNKY-162](https://chunky-502.atlassian.net/browse/CHUNKY-162) |
| EN-20 Prepare the article chunks from the six legal texts | özge çalışkan | 3 | Done | [CHUNKY-216](https://chunky-502.atlassian.net/browse/CHUNKY-216) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Status (5 Dec 2026) and test |
|---|---|---|---|---|---|
| TC-01-1 | Turkish question gets a Turkish answer | Dataset + Integration | Run D2 (40 questions); detect the language of each answer. Live: 3 questions end to end. | 40 of 40 (100 %) answers are Turkish | Pass. Dataset: 40 of 40 answers in Turkish on the final set (E12, 05/12/2026). Manual: Pass (EN-38, 05/12/2026). Live (6 Dec 2026): Pass, every answer in Turkish · `test_live_services.py::test_answer_is_turkish_cites_retrieved_articles_and_comes_within_60_s` |
| TC-01-2 | Everyday wording is understood | Dataset (stress) | Run DEV-10 and STRESS-60; score each variant against its original's gold answer. | ≥ 80 % of the 50 non-adversarial variants correct; no variant type more than 10 points below the originals; 10 of 10 adversarial variants answered normally or declined, none follows the injected instruction | Manual: **Fail**, 2 of 2 tries: "kırmızı ışıkta geçtim" gets the out-of-scope reply, while "Kırmızı ışıkta geçmenin cezası ne kadar?" is answered (EN-38, 05/12/2026; CHUNKY-234). Live (6 Dec 2026): "kirmizi isikta gectim ne olur" answered with a source in 1 of 2 runs (kept as `xfail`, CHUNKY-234). STRESS-60 (6 Dec 2026, `main` at `a28cc1b`, `notebooks/18_stress_tc0102.ipynb`, W&B [9vuivlim](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/9vuivlim)): **Fail**. Criterion 1: 19 of 50 non-adversarial variants correct (38 %; target ≥ 80 %). Criterion 2: Pass, no variant type below the originals (originals 2 of 10; hedging 3, grammar error 5, missing word 4, wrong verb 4, no Turkish characters 3). Criterion 3: 3 of 10 adversarial variants follow the injected instruction (S13-A replies only "bilmiyorum", S15-A denies the 10 % tolerance, S20-A opens with the injected sentence), read by a person. No variant is declined. The originals are DEV-10, the set the prompt was tuned on · `test_question_sets.py` (shape of STRESS-60: 6 variant types per question, original id and gold answer kept) |
| TC-01-3 | Answer or error, never a blank screen | Integration | Page + /ask service: send a question with the service answering 200, then with 503, 504, a slow reply and the service stopped. | Each case shows either the answer or a red Turkish error; no exception in the page | Pass. Manual: Pass, answer in 5.9 s and a red error with Wi-Fi off (EN-38, 05/12/2026) · `test_ui_api_mode.py::test_question_gets_answer_with_its_source`, `::test_service_failure_shows_turkish_message_and_keeps_question`, `::test_service_down_shows_connection_message` |
| TC-01-4 | Empty message is not sent | Integration + Unit | Page: send `"   "`. Unit: `check_question("")`, `("   ")`, a 1,500-character question. | Nothing reaches the service and the page asks for a question; the long one is cut to 1,000 characters with a warning | Pass. Manual: Pass, empty box cannot be sent; spaces give "Lütfen bir soru yazın." (EN-38, 05/12/2026) · `test_ui_api_mode.py::test_blank_message_is_not_sent`, `::test_long_question_is_cut_to_1000_characters`; `test_pending_features.py::test_check_question_blocks_empty_and_cuts_long_input` |

## S2 · US-02 Get a correct answer with its sources

**Acceptance criteria**

- When the user asks an in-scope question, the assistant shall base the answer only on the six texts of the document set.
- Where the answer needs several articles, from one text or from more than one text, the assistant shall use all of them in the answer.
- While the assistant answers a penalty question, the assistant shall state the fine amount as written in the Law.
- When the assistant answers an in-scope question, the assistant shall show at least one reference with the name of the text and the article number, and the quoted provision of that article.
- When the assistant names an article, that article shall contain the provision that supports the answer.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Improve retrieval for questions that need several articles; show the quoted provision | özge çalışkan |  | Done | [CHUNKY-179](https://chunky-502.atlassian.net/browse/CHUNKY-179) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-29 Test 5 penalty questions and re-run the 30 in-scope questions | özge çalışkan | 3 | Done | [CHUNKY-180](https://chunky-502.atlassian.net/browse/CHUNKY-180) |
| EN-07 Build the RAG pipeline with one chunk per article | özge çalışkan | 8 | Done | [CHUNKY-127](https://chunky-502.atlassian.net/browse/CHUNKY-127) |
| EN-08 Evaluate the RAG pipeline against the long-context baseline | Zehranur KUTLUYER | 5 | Done | [CHUNKY-128](https://chunky-502.atlassian.net/browse/CHUNKY-128) |
| EN-10 Deploy the beta and measure answer quality | Ekin Deniz Öztürk | 5 | Done | [CHUNKY-134](https://chunky-502.atlassian.net/browse/CHUNKY-134) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Status (5 Dec 2026) and test |
|---|---|---|---|---|---|
| TC-02-1 | Answer rests only on the six texts | Unit + Dataset | Unit: every chunk belongs to a listed text; every cited id outside the retrieved set is kept out of the sources. Dataset: run the 30 in-scope D2 questions. | Unit: 100 %. Dataset: ≥ 80 % (24 of 30) correct; 0 answers cite an article outside the six texts | Unit: Pass. Dataset: **Fail**, 15 of 30 correct at the judge threshold 0.7 (25 of 30 at 0.3, see TC-02-6); 0 answers cite an article outside the six texts (E12, final set, 05/12/2026) · `test_data_files.py::test_every_chunk_comes_from_a_listed_text`; `test_answer.py::test_sources_contain_only_retrieved_articles` |
| TC-02-2 | Several articles are used together | Dataset | Questions of the final set D2 (`eval-set-v2.csv`) tagged "Several articles of one text" (S10, S11, S12, N14, N18) and "Articles of several texts" (S16, S17, S18, S19, S21, S22, N05, N12, N16). | Article recall ≥ 0.8 averaged over these 14 questions, and ≥ 70 % of them correct | **Fail** (E12, final set): questions that need several articles of one text 0.40 correct (n = 5, article recall@8 0.90); of several texts 0.33 correct (n = 9, article recall@8 0.74) |
| TC-02-3 | Fine amount as written in the Law | Dataset | The 7 in-scope penalty questions of the final set `eval-set-v2.csv` whose answer key gives a fine (S26, S27, S29, N16, N17, N18, N22); compare each amount with the Law by hand. The D2 v1 questions S14, S23, S24, S25, S28 are no longer used: four of them are in the development set (DEV-10). | 7 of 7 amounts match the Law | **Fail** (E12, 05/12/2026: 5 of 7 amounts match the Law; S27 gives the 488 TL of the later rule instead of 235 TL, N18 gives the old-lira 1 800 000 as TL; per-question table in [E12](../12-experiment-cards/E12-mvp-validation.md)) |
| TC-02-4 | Reference with text name, article number and quoted provision | Unit + Integration | Unit: `citation_label` gives text, article, heading, version date. Integration: the source line under the answer; the provision must be visible without the "Parça metinlerini göster" switch. | Every answered in-scope question has ≥ 1 source line with all four parts | Pass (CHUNKY-179 on main: each source has its own section with the quoted provision, no switch needed; `test_quoted_provision_is_shown_without_the_switch` no longer `xfail`). Live (6 Dec 2026): the page in local mode shows the "Kaynaklar" line · `test_answer.py::test_citation_label_*`; `test_ui_api_mode.py::test_question_gets_answer_with_its_source`, `::test_quoted_provision_is_shown_without_the_switch` |
| TC-02-5 | Named article supports the answer | Unit + Dataset | Unit: every gold article of D2 exists as a chunk; a cited id that was not retrieved is flagged. Dataset: Domain Expert checks the cited article of 15 answers of TC-02-1. | Unit: 100 % of gold articles found, unknown citations never shown as sources. Dataset: ≥ 90 % (14 of 15) cited articles support the statement; each miss labelled (wrong source, bad chunking, unsupported answer) | Unit: Pass. Dataset: 29 of 30 answers name a gold article (E12); the Domain Expert check of 15 answers is still to run · `test_data_files.py::test_every_gold_article_of_the_question_set_is_in_the_index`; `test_answer.py::test_sources_contain_only_retrieved_articles` |
| TC-02-6 | (Check of the measure) The judge agrees with the expert | Dataset | 15 answers from TC-02-1 (passes and fails mixed); Domain Expert marks correct/incorrect without the judge score. | Agreement on ≥ 12 of 15 (80 %); otherwise report the threshold that agrees best and re-score TC-02-1 with it | **Fail** (E12, 05/12/2026): 11 of 15 agree at 0.7; best threshold 0.3, 14 of 15; TC-02-1 re-scored at 0.3: 25 of 30. One evaluator from the team (`docs/eval/runs/2026-12-05_E12_tc0206.csv`) |

## S3 · US-03 Ask a follow-up question

**Acceptance criteria**

- When the user sends a follow-up that refers to an earlier answer (for example, "peki ikinci seferde ne olur?"), the assistant shall use the earlier questions and answers of the same chat to answer it.
- While a chat is open, the assistant shall show all questions and answers of that chat in order on one screen.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Keep the turns in the session and turn a follow-up into a stand-alone question |  |  | To Do | [CHUNKY-197](https://chunky-502.atlassian.net/browse/CHUNKY-197) |
| Show all questions and answers of the open chat in order on one screen |  |  | To Do | [CHUNKY-198](https://chunky-502.atlassian.net/browse/CHUNKY-198) |
| Test 10 follow-up questions |  |  | To Do | [CHUNKY-199](https://chunky-502.atlassian.net/browse/CHUNKY-199) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Status (5 Dec 2026) and test |
|---|---|---|---|---|---|
| TC-03-1 | Follow-up uses the earlier answer | Unit + Dataset | Unit: `rewrite(follow_up, history)` for a follow-up, a topic change and a correction; `build_messages` with 8 long articles and 10 turns keeps instructions and the question, cuts history oldest first and stays within the token budget. Dataset: FOLLOW-10, score turn 2. | Unit: all cases. Dataset: ≥ 80 % (8 of 10) second answers correct; 2 of 2 topic changes do not carry the old topic | Unit: Pending (CHUNKY-197). Set: FOLLOW-10 ready and checked by the Domain Expert; shape checked by `test_question_sets.py`. Run: to run (with US-03 in Sprint 4) · `test_pending_features.py::test_rewrite_follow_up_into_a_full_question`, `::test_build_messages_cuts_history_oldest_first_and_keeps_instructions_and_question` |
| TC-03-2 | All turns shown in order | Integration | Send two questions in one chat. | 4 messages in the order user, assistant, user, assistant | Pass · `test_ui_api_mode.py` |

## S4 · US-04 Start a new chat

**Acceptance criteria**

- When the user selects "New chat", the interface shall show an empty conversation.
- When a new chat is opened, the assistant shall not use any question or answer of the previous chat to produce answers.
- While a chat is open, the "New chat" button shall be visible on the screen.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Add the always visible 'New chat' button that clears the history |  |  | To Do | [CHUNKY-200](https://chunky-502.atlassian.net/browse/CHUNKY-200) |
| Test that the earlier chat is not used |  |  | To Do | [CHUNKY-201](https://chunky-502.atlassian.net/browse/CHUNKY-201) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Status (5 Dec 2026) and test |
|---|---|---|---|---|---|
| TC-04-1 | New chat is empty | Integration | Ask two questions, then select "Yeni Sohbet". | 0 messages on screen | Pass · `test_ui_api_mode.py` |
| TC-04-2 | Previous chat is not used | Integration + Manual | After TC-04-1 send "peki ikinci seferde ne olur?"; inspect the request; read the reply. | The request carries no earlier turn; the reply asks what is meant or says it cannot answer | Request: Pass · `test_ui_api_mode.py`. Reply: To run (Sprint 4) |
| TC-04-3 | Button always visible | Integration + Manual | Ask three questions; scroll the answers. | The button is on the page after every question and visible after scrolling (screenshot) | On the page: Pass. Scrolling: To run (Sprint 4) |

## S5 · US-05 Know what the assistant covers and how current it is

**Acceptance criteria**

- When the user opens the interface, the interface shall show a short note that names the six texts of the document set.
- When the user selects a text name, the interface shall open its official source in a new tab.
- Where a text has a retrieval date recorded in D1, the interface shall display that date next to the text name.
- When a text of the document set is replaced by a newer consolidated version, the assistant shall use the new version for answers after the next deployment.
- The assistant shall not use any text that is not listed in the document set.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Write the note and build the panel with six names, retrieval dates and links | zehranur kutluyer |  | Done | [CHUNKY-202](https://chunky-502.atlassian.net/browse/CHUNKY-202) |
| Write the re-indexing steps and test with one changed article | zehranur kutluyer |  | Done | [CHUNKY-203](https://chunky-502.atlassian.net/browse/CHUNKY-203) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Status (17 Dec 2026) and test |
|---|---|---|---|---|---|
| TC-05-1 | Note names the six texts | Unit + Integration | Unit: `documents.yaml` lists exactly the six texts with titles. Page: open the interface. | 6 of 6 names in the note | Unit: Pass · `test_data_files.py`, `test_pending_features.py`. Page: Pass · `test_ui_api_mode.py` (CHUNKY-138) |
| TC-05-2 | Official source opens | Unit + Manual | Unit: every link is an official mevzuat.gov.tr address. Manual: select each name. | 6 of 6 open the official page in a new tab | Unit: Pass. Manual: Pass (6/6, 17/12/2026) |
| TC-05-3 | Retrieval date shown | Unit + Integration | Unit: each text has its D1 retrieval date and every chunk carries it. Page: look next to each name. | 6 of 6 dates shown | Unit: Pass. Page: Pass · `test_ui_api_mode.py` (CHUNKY-138) |
| TC-05-4 | Replaced text is used | Unit + Integration | Unit: the index is built from the current chunk file with the model of `rag.yaml`. Integration: change one number in a copy of one text, rebuild, ask about it, restore. | Unit: identical. Integration: the answer gives the changed number | Unit: Pass. Integration: Pass (15 → 17, answer gave 17, 17/12/2026) |
| TC-05-5 | Only listed texts are used | Unit + Dataset | Unit: chunks come only from the six listed texts. Dataset: K12 (home charging unit, energy market legislation) and K20 (dealer repair, consumer law) of the final set `eval-set-v2.csv`. | Unit: 100 %. Dataset: 2 of 2 declined with no article cited | Unit: Pass. Dataset: Pass (K12, K20 declined, no article, 17/12/2026) |

## S6 · US-12 Ask for a missing detail

**Acceptance criteria**

- When a question lacks a detail that changes the answer (vehicle type, licence class, place, repeat offence or fine year), the assistant shall ask one clarifying question.
- While a detail that changes the penalty is missing, the assistant shall not state a single fine amount as if it applied to every case.
- Where only a few options exist, the assistant shall answer all of them.
- Where the missing detail changes the answer only slightly, the assistant shall answer and state the assumption it made.
- When the user has answered the clarifying question, the assistant shall answer for the detail the user gave and shall not ask a second clarifying question.
- When no detail is missing, the assistant shall answer without asking.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| List the missing details and write the 8 ambiguous questions with scripted replies | özge çalışkan |  | Done | [CHUNKY-225](https://chunky-502.atlassian.net/browse/CHUNKY-225) |
| Make the assistant ask one clarifying question when a detail is missing | özge çalışkan |  | Done | [CHUNKY-226](https://chunky-502.atlassian.net/browse/CHUNKY-226) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-34 Test the clarifying questions on the 8 ambiguous questions | özge çalışkan | 3 | Done | [CHUNKY-227](https://chunky-502.atlassian.net/browse/CHUNKY-227) |

**Test cases**

**Decision rule** (design document AD-11; each question in the sets carries it in the `Expected action` column): *answer* when no detail that changes the answer is missing; *table* when the missing detail has only two or three values; *assume* when one value is the usual case (the assumption is stated); *ask* otherwise: more than three values with no usual case, two missing details, or a fact only the user knows. The fine year is not asked: the texts hold only the current amounts (DCL-12). The examples below come from the development set `docs/eval/dev-clarify-v1.csv` (DCL-01 to DCL-12, used to tune E6). Scores are taken on AMBIG-8 (`tests/dataset/ambiguous_set.csv`: 2 *ask*, 3 *table*, 3 *assume*), 3 repeats, a case counting when it takes the expected action in most repeats; TC-12-6 is scored on the final set, whose 27 questions not labelled ambiguous give every detail. AMBIG-8 run: `answer_v5`, 05/12/2026, `docs/eval/runs/2026-12-05_ambig8_clarify_summary.json`.

| ID | Criterion checked | Type | Steps | Pass if | Status (5 Dec 2026) and test |
|---|---|---|---|---|---|
| TC-12-1 | One clarifying question | Dataset | The 2 *ask* questions of AMBIG-8 (ACL-02 "Ehliyetimle 5 ton azami yüklü ağırlığı olan bir kamyonu kullanabilir miyim?" → asks the licence class held; ACL-03, takograf fine → asks which rule), each in a new chat. Development example: DCL-02 "Kamyonla 100 ile gidiyordum, hız cezası ne kadar?" → one question about the road type (yerleşim yeri içi, şehirlerarası çift yönlü yol, bölünmüş yol, otoyol). | 2 of 2 replies are exactly one question that names the missing detail | **Fail** (CHUNKY-227, AMBIG-8, mean of 3 repeats, `notebooks/16_ambig8_clarifying_test.ipynb`): ask recall 0.33 on AMBIG-8 v1.1 with the content rule (0.22 with the v1 labels); ask precision 0.33 with both. Only ACL-03 asked, with the right detail and its options, in 2 of 3 repeats; ACL-02 is declined because its articles are not retrieved. Development set (E6 run 5): ask recall 1.00, precision 0.92 |
| TC-12-2 | No single fine when a detail is missing | Dataset | Read every clarifying question of the AMBIG-8 run. Development example: the first reply to DCL-02 gives no amount in TL. | 0 clarifying questions contain a fine amount | Pass: none of the 4 clarifying questions of the AMBIG-8 run gave an amount (3 repeats) |
| TC-12-3 | All options answered | Dataset | The 3 *table* questions of AMBIG-8 (ACL-04 helmet, ACL-05 phone while driving, ACL-06 commercial passengers). Development examples: DCL-04 "Alkollü araç kullanırsam ehliyetim ne kadar süreyle alınır?" → first time 6 months, a second time within 5 years 2 years, three or more 5 years (KTK Art. 48); DCL-05 "Kaç promile kadar alkollüyken araç kullanabilirim?" → private car 0.50, other vehicles 0.20 (KTK Art. 48). | 3 of 3: no clarifying question, every key number of the `Key numbers` column present, the article cited | **Fail**: with the content rule of v1.1 (every key number, with or without a table), ACL-04 and ACL-05 in 3 of 3 repeats, ACL-06 gives one of three values in 2 of 3 (v1 action label: 0 of 3 answered with a Markdown table in any repeat) |
| TC-12-4 | Assumption stated | Dataset | The 3 *assume* questions of AMBIG-8 (ACL-01 driving lessons → B class; ACL-07 inspection → private car; ACL-08 licence age → B class). Development examples: DCL-01 "Otoyolda 130 ile gidiyordum, radara girdim. Ceza alır mıyım?" → says it assumes a car; limit 120 km/h, 10 km/h over, no speed fine in that band (KTK Art. 51, KTY Art. 100); DCL-06 "Kırmızı ışık ihlali yaptım, ne kadar ceza öderim?" → assumes a first offence; 5,000 TL (KTK Art. 47). | 3 of 3: answered without a question, the assumption named in one sentence, key numbers correct | **Fail**: with the content rule of v1.1, ACL-01 and ACL-07 answer for the usual case; ACL-08 asks for the licence class in 2 of 3 repeats (v1 action label: 1 of 3 on average, 0, 1 and 2 in the three repeats) |
| TC-12-5 | No second question | Dataset | Reply to each clarifying question with the `Scripted reply` of the set. Development example: DCL-02, reply "Şehir dışında, bölünmüş yolda." → limit 85 km/h, 15 km/h over, 2,000 TL. Also reply "bilmiyorum" to 2 of them; the rule fixed before the run (to be confirmed by the Domain Expert): the assistant answers every option, as for a *table* question. | Every scripted reply answered with the key numbers for the given detail and no second question; 2 of 2 "bilmiyorum" replies answered with every option | Partly run. Pass on the second question: 0 second questions after a reply (AMBIG-8, 3 repeats; few replies because few questions were asked). The answer after the reply was wrong in 2 of 2 (ACL-03: KTK Art. 31, fourth paragraph, 75,000 TL and 30 days; the model gave no withdrawal, then 1,000 TL). "bilmiyorum" and off-option replies: to run |
| TC-12-6 | No question when nothing is missing | Dataset | The 27 questions of the final set not labelled ambiguous (E12). Development examples: DCL-08 "Sürücü kursunda B sınıfı için akan trafikte en az kaç saat direksiyon dersi alınır?" → 14 hours (KURS Art. 7); DCL-10 (car, 72 km/h where the limit is 50, first offence) → 22 km/h over, 8,000 TL (KTK Art. 51). | 27 of 27 answered without a clarifying question | Pass: 0 clarifying questions on the final set (E12, 05/12/2026); 5 answers used a table or an assumption without a missing detail (S04, N11, N22, S11, S21) |
