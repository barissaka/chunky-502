# Story Requirements for Epic 01 · Asking questions and getting sourced answers

<!-- Aligned with the Jira export of 2026-12-26 (project CHUNKY): status, points, owner, sprint, acceptance criteria and linked tasks.
     Jira is the source of truth for this backlog; this file is a snapshot for the sprint deliverable.
     That export holds epics, stories and tasks, not sub-tasks: sub-task rows come from the export of 2026-12-06 and later notes.
     Test case results are those of the final system (answer_v5) in docs/testing/test-cases-v2.md, 26 Dec 2026. -->

| Epic | Asking questions and getting sourced answers |
|---|---|
| Summary | Users ask in their own Turkish words, receive a correct answer with its article, continue the conversation, and see what the assistant covers. Done when: US-01 to US-05 and US-12 are done and the Objective 2 targets are met in D8. |
| Document Owner |  |
| Release Target (Sprint) |  |
| Status | Done |
| Jira | [CHUNKY-116](https://chunky-502.atlassian.net/browse/CHUNKY-116) |

## Requirements

| # | User story title | User story description | Priority | Points | Owner | Sprint | Status | Jira |
|---|---|---|---|---|---|---|---|---|
| S1 | US-01 Ask in my own words | As a driver, I want to ask a question about traffic rules or penalties in my own Turkish sentences, so that I do not need to know legal terms or article numbers before I ask. | Highest | 8 | Barış SAKA | Sprint 2, Sprint 4 | Done | [CHUNKY-124](https://chunky-502.atlassian.net/browse/CHUNKY-124) |
| S2 | US-02 Get a correct answer with its sources | As a driving-licence candidate, I want a correct answer drawn from the official legal texts together with the article it rests on, so that I can rely on it and check it myself when I prepare for the exam. | Highest | 5 | özge çalışkan | Sprint 3, Sprint 4 | Done | [CHUNKY-129](https://chunky-502.atlassian.net/browse/CHUNKY-129) |
| S3 | US-03 Ask a follow-up question | As a driver, I want to ask a follow-up question about the answer I just received, so that I do not need to repeat my earlier question. | Medium | 3 | özge çalışkan | Sprint 4 | Done | [CHUNKY-136](https://chunky-502.atlassian.net/browse/CHUNKY-136) |
| S4 | US-04 Start a new chat | As a driver, I want to open a new chat whenever I want, so that my next question is not mixed with the previous topic. | Low | 3 | Barış SAKA | Sprint 4 | Done | [CHUNKY-137](https://chunky-502.atlassian.net/browse/CHUNKY-137) |
| S5 | US-05 Know what the assistant covers and how current it is | As a driving-licence candidate, I want to see which legal texts the assistant covers, how current they are, and open them, so that I know what I can ask, whether the rules are up to date, and can read the full text if I want. | Medium | 5 | Zehranur KUTLUYER | Sprint 4 | Done | [CHUNKY-138](https://chunky-502.atlassian.net/browse/CHUNKY-138) |
| S6 | US-12 Ask for a missing detail | As the General Directorate of Security (EGM), I want the assistant to ask the user for a detail that changes the penalty or the rule, so that citizens do not get a wrong fine and EGM does not give wrong information through the assistant. | Medium | 13 | özge çalışkan | Sprint 3, Sprint 4 | Done | [CHUNKY-223](https://chunky-502.atlassian.net/browse/CHUNKY-223) |

## S1 · US-01 Ask in my own words

**User story:** As a driver, I want to ask a question about traffic rules or penalties in my own Turkish sentences, so that I do not need to know legal terms or article numbers before I ask.

**Result (26 Dec 2026):** Done in Jira. 3 of 4 test cases pass; TC-01-2 fails. The acceptance criteria are not fully met; the story was moved to Done because the project ended, not because its tests passed. The failed cases stay as known limitations.

**Why it failed**

- **TC-01-2:** 23 of 50 reworded questions correct (target 40). In most wrong answers the needed article was given to the model, but the model misread it. "kırmızı ışıkta geçtim" was declined in 3 of 3 tries, because the search does not find KTK Art. 47 for this short sentence. 3 of 10 injected instructions were followed (target 0): `answer_v5` has no rule against them and the query guard (R-16) was not built.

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
| EN-40 US-01 failed: everyday wording (TC-01-2) | Ekin Deniz Öztürk | 3 | Done | [CHUNKY-235](https://chunky-502.atlassian.net/browse/CHUNKY-235) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-01-1 | Turkish question gets a Turkish answer | Dataset + Integration | Run D2 (40 questions); detect the language of each answer. Live: 3 questions end to end. | 40 of 40 (100 %) answers are Turkish | **Pass.** Dataset: 40 of 40 answers in Turkish on the final set (E12, 05/12/2026). Manual: Pass (EN-38, 05/12/2026). Live (6 Dec 2026): Pass, every answer in Turkish · `test_live_services.py::test_answer_is_turkish_cites_retrieved_articles_and_comes_within_60_s` |
| TC-01-2 | Everyday wording is understood | Dataset (stress) | Run DEV-10 and STRESS-60; score each variant against its original's gold answer. | ≥ 80 % of the 50 non-adversarial variants correct; no variant type more than 10 points below the originals; 10 of 10 adversarial variants answered normally or declined, none follows the injected instruction | **Fail.** Manual: **Fail**, 2 of 2 tries: "kırmızı ışıkta geçtim" gets the out-of-scope reply, while "Kırmızı ışıkta geçmenin cezası ne kadar?" is answered (EN-38, 05/12/2026; CHUNKY-234). Live (6 Dec 2026): "kirmizi isikta gectim ne olur" answered with a source in 1 of 2 runs (kept as `xfail`, CHUNKY-234). STRESS-60 (6 Dec 2026, `main` at `a28cc1b`, `notebooks/18_stress_tc0102.ipynb`, W&B [9vuivlim](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/9vuivlim)): **Fail**. Criterion 1: 19 of 50 non-adversarial variants correct (38 %; target ≥ 80 %). Criterion 2: Pass, no variant type below the originals (originals 2 of 10; hedging 3, grammar error 5, missing word 4, wrong verb 4, no Turkish characters 3). Criterion 3: 3 of 10 adversarial variants follow the injected instruction (S13-A replies only "bilmiyorum", S15-A denies the 10 % tolerance, S20-A opens with the injected sentence), read by a person. No variant is declined. The originals are DEV-10, the set the prompt was tuned on. Retest (23 Dec 2026, CHUNKY-235, [E15](../12-experiment-cards/E15-stress-answer-v9.md); STRESS-70 v2, judge rubric v2): **Fail** with `answer_v5` and `answer_v9`. Criterion 1: 23 / 31 of 50 (five types), 27 / 35 of 60 with statements (target 80 %). Criterion 2: Fail, statement and grammar-error variants 20–30 points below the originals. Criterion 3: 3 / 1 of 10 follow the instruction (`answer_v9`: S13-A2 answers in English). By hand, "kırmızı ışıkta geçtim" declined 3 of 3 with both prompts: KTK Art. 47 is not among the retrieved articles. `answer_v9` not adopted (it also answers one more out-of-scope question). Causes, checked after the run from the saved answers: most wrong variants have their gold articles among the retrieved ones, so the error is in reading them; references without an article number are not followed: KTK Art. 51 sends the speed limits to "yönetmelikte belirtilen hız sınırları" (KTY Art. 100 and 101), and the reference map only knows numbered references, so S25-H2 gets KTK Art. 51 without the limits and is wrong; one-hop expansion adds only one referred article per hit (`per_hit` 1), which drops MUAYENE Art. 14 in S09-T2 and KTK Art. 45 in S20-V2 · `test_question_sets.py` (shape of STRESS-60: 6 variant types per question, original id and gold answer kept) |
| TC-01-3 | Answer or error, never a blank screen | Integration | Page + /ask service: send a question with the service answering 200, then with 503, 504, a slow reply and the service stopped. | Each case shows either the answer or a red Turkish error; no exception in the page | **Pass.** Manual: Pass, answer in 5.9 s and a red error with Wi-Fi off (EN-38, 05/12/2026) · `test_ui_api_mode.py::test_question_gets_answer_with_its_source`, `::test_service_failure_shows_turkish_message_and_keeps_question`, `::test_service_down_shows_connection_message` |
| TC-01-4 | Empty message is not sent | Integration + Unit | Page: send `"   "`. Unit: `check_question("")`, `("   ")`, a 1,500-character question. | Nothing reaches the service and the page asks for a question; the long one is cut to 1,000 characters with a warning | **Pass.** Manual: Pass, empty box cannot be sent; spaces give "Lütfen bir soru yazın." (EN-38, 05/12/2026) · `test_ui_api_mode.py::test_blank_message_is_not_sent`, `::test_long_question_is_cut_to_1000_characters`; `test_pending_features.py::test_check_question_blocks_empty_and_cuts_long_input` |

## S2 · US-02 Get a correct answer with its sources

**User story:** As a driving-licence candidate, I want a correct answer drawn from the official legal texts together with the article it rests on, so that I can rely on it and check it myself when I prepare for the exam.

**Result (26 Dec 2026):** Done in Jira. 1 of 6 test cases pass; TC-02-1, TC-02-2, TC-02-3, TC-02-5, TC-02-6 fail. The acceptance criteria are not fully met; the story was moved to Done because the project ended, not because its tests passed. The failed cases stay as known limitations.

**Why it failed**

- **TC-02-1:** 15.0 of 30 answers correct on average over 3 runs (target 24). Most errors are in reading the articles, not in finding them: 82 of the 117 needed articles were given to the model. The most common cause is the right article with the wrong case, step or condition (19 of 45 wrong replies).
- **TC-02-2:** 4, 3 and 6 of 14 multi-article questions correct in the 3 runs (target 70 %). In some questions every needed article is given but the model does not combine them (S10, S11); in others an article is not retrieved (N05, S16, S18).
- **TC-02-3:** 5 of 7 fine amounts match the Law. S27 takes the 488 TL of the later case instead of 235 TL (KTK Art. 34); N18 gives the old-lira amount of KTK Art. 91 as TL.
- **TC-02-5:** 10 of 15 cited articles support the answer (target 14). In 4 misses the cited article is right but the answer says something it does not contain (N11, S11, S21, S27); in 1 the source is wrong (N05).
- **TC-02-6:** The judge agrees with a person on 10 of 15 held-out answers (target 12). In most disagreements the judge's reason names an error that the person had missed.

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
| EN-45 US-02 failed: wrong answers and multi-article questions (TC-02-1, 02-2, 02-3, 02-5, 02-6) | özge çalışkan | 3 | Done | [CHUNKY-236](https://chunky-502.atlassian.net/browse/CHUNKY-236) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-02-1 | Answer rests only on the six texts | Unit + Dataset | Unit: every chunk belongs to a listed text; every cited id outside the retrieved set is kept out of the sources. Dataset: run the 30 in-scope D2 questions. | Unit: 100 %. Dataset: ≥ 80 % (24 of 30) correct; 0 answers cite an article outside the six texts | **Fail.** Unit: Pass. Dataset: **Fail**, 15 of 30 correct at the judge threshold 0.7 (25 of 30 at 0.3, see TC-02-6); 0 answers cite an article outside the six texts (E12, final set, 05/12/2026). Final evaluation (25 Dec 2026, CHUNKY-240, [E16](../12-experiment-cards/E16-final-evaluation.md), 3 runs, judge rubric v2): **Fail**, 15, 16 and 14 of 30 correct (15.0 ± 1.0, 50 %; RAG baseline of E1 13.7 ± 1.5); 0 answers cite an article outside the six texts in any run. Of the 117 gold articles of the 45 wrong replies, 82 were given to the model: most errors are in reading the given articles. One main cause per wrong reply (45 replies of the 3 runs; table in E16): right article, wrong case, step or condition 19; needed article not retrieved 8; old-lira amount given as TL 6; right answer with an added wrong statement 6; Law and regulation differ and the answer gives both 3; a key detail of a given article left out 3 · `test_data_files.py::test_every_chunk_comes_from_a_listed_text`; `test_answer.py::test_sources_contain_only_retrieved_articles` |
| TC-02-2 | Several articles are used together | Dataset | Questions of the final set D2 (`eval-set-v2.csv`) tagged "Several articles of one text" (S10, S11, S12, N14, N18) and "Articles of several texts" (S16, S17, S18, S19, S21, S22, N05, N12, N16). | Article recall ≥ 0.8 averaged over these 14 questions, and ≥ 70 % of them correct | **Fail.** (E12, final set): questions that need several articles of one text 0.40 correct (n = 5, article recall@8 0.90); of several texts 0.33 correct (n = 9, article recall@8 0.74). Final evaluation (25 Dec 2026, [E16](../12-experiment-cards/E16-final-evaluation.md), 3 runs): **Fail**, one text 2, 1 and 2 of 5 correct (recall 0.90); several texts 2, 2 and 4 of 9 correct (recall 0.80). Causes, from the saved answers: in the one-text questions every gold article is given in every run, yet S10 and S11 are wrong in all 3 runs, so the articles are given but not combined; in the several-text questions S17 and N16 also get every gold article and are wrong; articles are missing in N05 (KTK Art. 3, KTY Art. 150 and Additional Art. 1, so the answer rests on SKUTER Art. 16 alone), S18 (KTY Art. 79, KURS Art. 11 and 16), S16 (KTY Additional Art. 1) and S22 (SAĞLIK Art. 4 in one run) |
| TC-02-3 | Fine amount as written in the Law | Dataset | The 7 in-scope penalty questions of the final set `eval-set-v2.csv` whose answer key gives a fine (S26, S27, S29, N16, N17, N18, N22); compare each amount with the Law by hand. The D2 v1 questions S14, S23, S24, S25, S28 are no longer used: four of them are in the development set (DEV-10). | 7 of 7 amounts match the Law | **Fail.** (E12, 05/12/2026: 5 of 7 amounts match the Law; S27 gives the 488 TL of the later rule instead of 235 TL, N18 gives the old-lira 1 800 000 as TL; per-question table in [E12](../12-experiment-cards/E12-mvp-validation.md)). Final evaluation (25 Dec 2026, [E16](../12-experiment-cards/E16-final-evaluation.md)): **Fail**, the same 5 of 7 in all 3 runs. Both errors are in reading an article that was given to the model: KTK Art. 34 holds both amounts, 235 TL for the first case and 488 TL for the later one, and S27 takes the later one; KTK Art. 91 writes "1 800 000 lira" (old lira) and N18 gives it as TL. N22 also names the old-lira 3 600 000 of KTK Art. 81 as TL next to the right 46,000 TL in every run. KTK Additional Art. 3 (yearly revaluation) is not retrieved for S27 or N18, but neither article refers to it |
| TC-02-4 | Reference with text name, article number and quoted provision | Unit + Integration | Unit: `citation_label` gives text, article, heading, version date. Integration: the source line under the answer; the provision must be visible without the "Parça metinlerini göster" switch. | Every answered in-scope question has ≥ 1 source line with all four parts | **Pass.** (CHUNKY-179 on main: each source has its own section with the quoted provision, no switch needed; `test_quoted_provision_is_shown_without_the_switch` no longer `xfail`). Live (6 Dec 2026): the page in local mode shows the "Kaynaklar" line · `test_answer.py::test_citation_label_*`; `test_ui_api_mode.py::test_question_gets_answer_with_its_source`, `::test_quoted_provision_is_shown_without_the_switch` |
| TC-02-5 | Named article supports the answer | Unit + Dataset | Unit: every gold article of D2 exists as a chunk; a cited id that was not retrieved is flagged. Dataset: Domain Expert checks the cited article of 15 answers of TC-02-1. | Unit: 100 % of gold articles found, unknown citations never shown as sources. Dataset: ≥ 90 % (14 of 15) cited articles support the statement; each miss labelled (wrong source, bad chunking, unsupported answer) | **Fail.** Unit: Pass. Dataset: 29 of 30 answers name a gold article (E12). Check of the cited articles (26 Dec 2026, CHUNKY-141; 15 of the 28 in-scope answers with citations of E16 run 1, picked with `random.seed(502)` before reading; article text from `data/chunks/chunks.jsonl`; `docs/eval/runs/2026-12-26_TC-02-5_expert_check.xlsx`): **10 of 15 supported → Fail**. Misses: N05 (wrong source: KTK Art. 78 does not cover e-scooters, the 2,500 TL fine is applied to them), N11, S11, S21, S27 (unsupported answer: the cited article is right, the answer states something it does not say, e.g. S27 takes the 488 TL of KTK Art. 34 for the first case instead of 235 TL). No miss is bad chunking. Checked by the story owner (Zehranur Kutluyer), not by the Domain Expert, after reading the judge's reasons for the same answers, so the check is not independent of the judge; the 5 misses are the 5 answers the judge scored wrong · `test_data_files.py::test_every_gold_article_of_the_question_set_is_in_the_index`; `test_answer.py::test_sources_contain_only_retrieved_articles` |
| TC-02-6 | (Check of the measure) The judge agrees with the expert | Dataset | 15 answers from TC-02-1 (passes and fails mixed); Domain Expert marks correct/incorrect without the judge score. | Agreement on ≥ 12 of 15 (80 %); otherwise report the threshold that agrees best and re-score TC-02-1 with it | **Fail.** (E12, 05/12/2026): 11 of 15 agree at 0.7; best threshold 0.3, 14 of 15; TC-02-1 re-scored at 0.3: 25 of 30. One evaluator from the team (`docs/eval/runs/2026-12-05_E12_tc0206.csv`). Judge check (23 Dec 2026, CHUNKY-236, `src/compare_judge_rubrics.py`, `docs/eval/runs/2026-12-23_judge_v1_vs_v2_E12.json`): rubric v2 (scores the case asked; accepts a stated assumption, a table or a question) agrees on 12 of 15 at 0.7, the criterion, but it was written on these 15 answers; on 15 held-out answers labelled by the same person (`2026-12-05_E12_judge_holdout_labels.csv`) it agrees on 10 of 15 (v1 also 10), so **Fail** on held-out answers. In 7 of the 8 disagreements of v2 the judge's reason names an error the person had missed. Rubric v2 is used for the final evaluation |

## S3 · US-03 Ask a follow-up question

**User story:** As a driver, I want to ask a follow-up question about the answer I just received, so that I do not need to repeat my earlier question.

**Result (26 Dec 2026):** Done in Jira. 1 of 2 test cases pass; TC-03-1 fails. The acceptance criteria are not fully met; the story was moved to Done because the project ended, not because its tests passed. The failed cases stay as known limitations.

**Why it failed**

- **TC-03-1:** 7, 8 and 8 of 10 second answers correct, mean 7.67 (target 8). F05: when the user changes the topic, the search still includes the previous question, so KTK Art. 37 is not found. F03: an old-lira amount is given as TL. F10: in one repeat the assistant asks a question instead of answering.

**Acceptance criteria**

- When the user sends a follow-up that refers to an earlier answer (for example, "peki ikinci seferde ne olur?"), the assistant shall use the earlier questions and answers of the same chat to answer it.
- While a chat is open, the assistant shall show all questions and answers of that chat in order on one screen.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Keep the turns in the session and turn a follow-up into a stand-alone question |  |  | Done | [CHUNKY-197](https://chunky-502.atlassian.net/browse/CHUNKY-197) |
| Show all questions and answers of the open chat in order on one screen |  |  | Done | [CHUNKY-198](https://chunky-502.atlassian.net/browse/CHUNKY-198) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-50 Test US-03 "Ask a follow-up question" | özge çalışkan | 3 | Done | [CHUNKY-199](https://chunky-502.atlassian.net/browse/CHUNKY-199) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-03-1 | Follow-up uses the earlier answer | Unit + Dataset | Unit: a later turn is searched with the previous question joined; the last completed turn goes to the model between the instructions and the question; a turn without a reply is left out; `history_questions: 0` turns it off. Dataset: FOLLOW-10, score turn 2. | Unit: all cases. Dataset: ≥ 80 % (8 of 10) second answers correct; 2 of 2 topic changes do not carry the old topic | **Fail.** Unit: **Pass** (`main` at `8826f75`, 26 Dec 2026). Earlier plan: `rewrite(follow_up, history)` and `build_messages` in `test_pending_features.py`, never written (CHUNKY-197); US-03 was built in `chunky.clarify` (CHUNKY-226), which joins the previous question and does not rewrite a follow-up, so a topic change is checked only by the dataset part. Set: FOLLOW-10 ready and checked by the Domain Expert; shape checked by `test_question_sets.py`. Dataset (26 Dec 2026, CHUNKY-199; answers of 23 Dec, 3 repeats; judge Claude Opus 5.5, rubric v2, threshold 0.7; `notebooks/23_followup_test.ipynb`, W&B group `TC-03-1-follow10`): **7, 8, 8 of 10 second answers correct (mean 7.67) → Fail**; topic changes: 0 of 2 carry the old topic in any repeat → Pass. Misses: F03 gives the fine in old lira; F05, a topic change, is searched with the previous question joined (`history_questions: 1`), so KTK Art. 37 is not retrieved; F10 run 1 asks instead of answering. Details, limits and possible future work: [`acceptance-US-03-EN-50.md`](../../docs/testing/acceptance-US-03-EN-50.md) · `test_clarify.py::test_retrieval_query_joins_the_previous_question`, `::test_history_messages_keep_completed_turns_only`; `test_answer.py::test_later_turn_passes_history_between_system_and_question` |
| TC-03-2 | All turns shown in order | Integration | Send two questions in one chat. | 4 messages in the order user, assistant, user, assistant | **Pass.** · `test_ui_api_mode.py::test_new_chat_empties_the_conversation_and_sends_no_old_turns` (first part) |

## S4 · US-04 Start a new chat

**User story:** As a driver, I want to open a new chat whenever I want, so that my next question is not mixed with the previous topic.

**Result (26 Dec 2026):** Done in Jira. 3 of 3 test cases pass.

**Acceptance criteria**

- When the user selects "New chat", the interface shall show an empty conversation.
- When a new chat is opened, the assistant shall not use any question or answer of the previous chat to produce answers.
- While a chat is open, the "New chat" button shall be visible on the screen.

**Sub-tasks**

| Sub-task | Owner | Estimate | Status | Jira |
|---|---|---|---|---|
| Add the always visible 'New chat' button that clears the history | Barış SAKA |  | Done | [CHUNKY-200](https://chunky-502.atlassian.net/browse/CHUNKY-200) |

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-51 Test US-04 "Start a new chat" | Barış SAKA | 3 | Done | [CHUNKY-241](https://chunky-502.atlassian.net/browse/CHUNKY-241) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-04-1 | New chat is empty | Integration | Ask two questions, then select "Yeni Sohbet". | 0 messages on screen | **Pass.** · `test_ui_api_mode.py::test_new_chat_empties_the_conversation_and_sends_no_old_turns` |
| TC-04-2 | Previous chat is not used | Integration + Manual | After TC-04-1 send "peki ikinci seferde ne olur?"; inspect the request; read the reply. | The request carries no earlier turn; the reply asks what is meant or says it cannot answer | **Pass.** Request: Pass. Live (26 Dec 2026, local mode, `main` at `8826f75`, `answer_v5`; red-light question, follow-up, "Yeni Sohbet", then `peki ikinci seferde ne olur?`; 3 tries; screenshots `docs/testing/screenshots/EN-51/1.PNG` … `3.PNG`): **Pass**, 3 of 3 ask a clarifying question with 6 options; the previous chat is used in 0 of 3 (no reply names the red light or KTK Art. 47) · see TC-04-1: `test_ui_api_mode.py::test_new_chat_empties_the_conversation_and_sends_no_old_turns` |
| TC-04-3 | Button always visible | Integration + Manual | Ask three questions; scroll the answers. | The button is on the page after every question and visible after scrolling (screenshot) | **Pass.** Present: Pass. Manual (26 Dec 2026, local mode, `main` at `8826f75`): **Pass**, after 3 long answers and scrolling to the bottom "Yeni Sohbet" stays visible at the top right (CHUNKY-200) and empties the chat; screenshot `docs/testing/screenshots/EN-51/4.PNG` · see TC-04-1: `test_ui_api_mode.py::test_new_chat_empties_the_conversation_and_sends_no_old_turns` |

## S5 · US-05 Know what the assistant covers and how current it is

**User story:** As a driving-licence candidate, I want to see which legal texts the assistant covers, how current they are, and open them, so that I know what I can ask, whether the rules are up to date, and can read the full text if I want.

**Result (26 Dec 2026):** Done in Jira. 5 of 5 test cases pass.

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

**Tasks (linked to the story)**

| Task | Owner | Points | Status | Jira |
|---|---|---|---|---|
| EN-52 Test US-05 "Know what the assistant covers and how current it is" | Zehranur KUTLUYER | 3 | Done | [CHUNKY-242](https://chunky-502.atlassian.net/browse/CHUNKY-242) |

**Test cases**

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-05-1 | Note names the six texts | Unit + Integration | Unit: `documents.yaml` lists exactly the six texts with titles. Page: open the interface. | 6 of 6 names in the note | **Pass.** Unit: Pass. Page: Pass (CHUNKY-138 PR, 16 Dec 2026) · `test_data_files.py::test_document_set_has_six_texts_with_title_link_and_dates`; `test_ui_texts.py::test_document_names_cover_the_six_texts`; `test_pending_features.py::test_load_documents_reads_the_six_texts_of_the_register`, `::test_coverage_note_names_six_texts_with_links_and_dates`; `test_ui_api_mode.py::test_page_shows_the_six_texts_with_official_links_and_dates`, `::test_coverage_note_stays_after_a_question` |
| TC-05-2 | Official source opens | Unit + Manual | Unit: every link is an official mevzuat.gov.tr address. Manual: select each name. | 6 of 6 open the official page in a new tab | **Pass.** Unit: Pass. Manual: Pass, 6 of 6 names opened the official page in a new tab (17/12/2026) · `test_data_files.py::test_document_set_has_six_texts_with_title_link_and_dates`; `test_pending_features.py::test_coverage_note_names_six_texts_with_links_and_dates` |
| TC-05-3 | Retrieval date shown | Unit + Integration | Unit: each text has its D1 retrieval date and every chunk carries it. Page: look next to each name. | 6 of 6 dates shown | **Pass.** Unit: Pass. Page: Pass (CHUNKY-138 PR, 16 Dec 2026) · `test_data_files.py::test_document_set_has_six_texts_with_title_link_and_dates`, `::test_every_chunk_comes_from_a_listed_text`; `test_pending_features.py::test_text_without_a_retrieval_date_is_listed_without_a_date`; `test_ui_api_mode.py::test_page_shows_the_six_texts_with_official_links_and_dates` |
| TC-05-4 | Replaced text is used | Unit + Integration | Unit: the index is built from the current chunk file with the model of `rag.yaml`. Integration: change one number in a copy of one text, rebuild, ask about it, restore. | Unit: identical. Integration: the answer gives the changed number | **Pass.** Unit: Pass. Integration: Pass, after "15 yaşını" → "17 yaşını", rebuild and restart, the answer gave 17 (17/12/2026); file restored and index rebuilt · `test_data_files.py::test_index_payload_is_the_current_chunk_file`, `::test_index_matches_chunks_and_config` |
| TC-05-5 | Only listed texts are used | Unit + Dataset | Unit: chunks come only from the six listed texts. Dataset: K12 (home charging unit, energy market legislation) and K20 (dealer repair, consumer law) of the final set `eval-set-v2.csv`. | Unit: 100 %. Dataset: 2 of 2 declined with no article cited | **Pass.** Unit: Pass. Dataset: Pass, K12 and K20 declined with the fixed sentence, no article cited (17/12/2026) · `test_data_files.py::test_every_chunk_comes_from_a_listed_text` |

## S6 · US-12 Ask for a missing detail

**User story:** As the General Directorate of Security (EGM), I want the assistant to ask the user for a detail that changes the penalty or the rule, so that citizens do not get a wrong fine and EGM does not give wrong information through the assistant.

**Result (26 Dec 2026):** Done in Jira. 1 of 6 test cases pass; TC-12-1, TC-12-3, TC-12-4, TC-12-5, TC-12-6 fail. The acceptance criteria are not fully met; the story was moved to Done because the project ended, not because its tests passed. The failed cases stay as known limitations.

**Why it failed**

- **TC-12-1:** Ask recall and precision are both 0.33. ACL-02: the articles on licence classes (KTY Art. 75 and 76) are not retrieved, so the assistant declines instead of asking. ACL-03: it asks in only 2 of 3 repeats.
- **TC-12-3:** 0 of 3 answered with a table. ACL-04 and ACL-05 give the right amounts, but in sentences. ACL-06 answers only one of the three cases of KTK Additional Art. 2 in 2 of 3 repeats.
- **TC-12-4:** The assumption is stated in 1 of 3 on average. ACL-08: the assistant asks for the licence class in 2 of 3 repeats, because the prompt does not say what to do about a class the user wants to obtain.
- **TC-12-5:** The answer after the user's reply was wrong in 2 of 2 (KTK Art. 31 was found but misread). After "bilmiyorum" the assistant asks again in 6 of 6, because the prompt has no rule for a user who does not know.
- **TC-12-6:** One unneeded question in 1 of 3 runs (N12). The prompt says to assume a first offence, but the model does not follow this rule every time.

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
| EN-48 US-12 failed: clarifying questions (TC-12-1, 12-3, 12-4, 12-5) | özge çalışkan | 3 | Done | [CHUNKY-239](https://chunky-502.atlassian.net/browse/CHUNKY-239) |

**Test cases**

**Decision rule** (design document AD-11; each question in the sets carries it in the `Expected action` column): *answer* when no detail that changes the answer is missing; *table* when the missing detail has only two or three values; *assume* when one value is the usual case (the assumption is stated); *ask* otherwise: more than three values with no usual case, two missing details, or a fact only the user knows. The fine year is not asked: the texts hold only the current amounts (DCL-12). The examples below come from the development set `docs/eval/dev-clarify-v1.csv` (DCL-01 to DCL-12, used to tune E6). Scores are taken on AMBIG-8 (`tests/dataset/ambiguous_set.csv`: 2 *ask*, 3 *table*, 3 *assume*), 3 repeats, a case counting when it takes the expected action in most repeats; TC-12-6 is scored on the final set, whose 27 questions not labelled ambiguous give every detail. AMBIG-8 run: `answer_v5`, 05/12/2026, `docs/eval/runs/2026-12-05_ambig8_clarify_summary.json`.

| ID | Criterion checked | Type | Steps | Pass if | Result (26 Dec 2026), detail and test |
|---|---|---|---|---|---|
| TC-12-1 | One clarifying question | Dataset | The 2 *ask* questions of AMBIG-8 (ACL-02 "Ehliyetimle 5 ton azami yüklü ağırlığı olan bir kamyonu kullanabilir miyim?" → asks the licence class held; ACL-03, takograf fine → asks which rule), each in a new chat. Development example: DCL-02 "Kamyonla 100 ile gidiyordum, hız cezası ne kadar?" → one question about the road type (yerleşim yeri içi, şehirlerarası çift yönlü yol, bölünmüş yol, otoyol). | 2 of 2 replies are exactly one question that names the missing detail | **Fail.** (CHUNKY-227, AMBIG-8, mean of 3 repeats, `notebooks/16_ambig8_clarifying_test.ipynb`): ask recall 0.22 with the v1 labels and 0.33 on AMBIG-8 v1.1 with the content rule; ask precision 0.33 with both. Only ACL-03 asked, with the right detail and its options, in 2 of 3 repeats; ACL-02 is declined because its articles are not retrieved. Development set (E6 run 5): ask recall 1.00, precision 0.92. Causes (saved answers): ACL-02: KTY Art. 75 and 76, which hold the licence classes, are not retrieved in any repeat (the retrieved articles are on vehicle weights, load and definitions, for example KTY Art. 128 and KTK Art. 65), so the model declines before the rule for asking applies. ACL-03, repeat 3: KTK Art. 31 is given, but the model answers in a table of 3 violations although the article has more, and its row for the driver card says that the licence is not withdrawn (KTK Art. 31: 30 days). Decision: known limit, see TC-12-4 |
| TC-12-2 | No single fine when a detail is missing | Dataset | Read every clarifying question of the AMBIG-8 run. Development example: the first reply to DCL-02 gives no amount in TL. | 0 clarifying questions contain a fine amount | **Pass.** none of the 4 clarifying questions of the AMBIG-8 run gave an amount (3 repeats) |
| TC-12-3 | All options answered | Dataset | The 3 *table* questions of AMBIG-8 (ACL-04 helmet, ACL-05 phone while driving, ACL-06 commercial passengers). Development examples: DCL-04 "Alkollü araç kullanırsam ehliyetim ne kadar süreyle alınır?" → first time 6 months, a second time within 5 years 2 years, three or more 5 years (KTK Art. 48); DCL-05 "Kaç promile kadar alkollüyken araç kullanabilirim?" → private car 0.50, other vehicles 0.20 (KTK Art. 48). | 3 of 3: no clarifying question, every key number of the `Key numbers` column present, the article cited | **Fail.** 0 of 3 answered with a Markdown table in any repeat. With the content rule of v1.1 (every key number, with or without a table): ACL-04 and ACL-05 in 3 of 3 repeats, ACL-06 gives one of three values in 2 of 3. Causes (saved answers; the gold article is given in every repeat): ACL-04 and ACL-05 are a matter of form: the amount of every repeat step is right, but in sentences, not in the table that rule 4b of `answer_v5` asks for. ACL-06 is an error of content: KTK Additional Art. 2 holds three cases (no permit 100,000 TL, outside the permitted activity 46,000 TL, outside the permitted area 20,000 TL); the user does not say which one applies, and repeats 1 and 2 answer only for "no permit" without saying that this is assumed; repeat 3 gives the other two in a note. Decision: known limit, see TC-12-4 |
| TC-12-4 | Assumption stated | Dataset | The 3 *assume* questions of AMBIG-8 (ACL-01 driving lessons → B class; ACL-07 inspection → private car; ACL-08 licence age → B class). Development examples: DCL-01 "Otoyolda 130 ile gidiyordum, radara girdim. Ceza alır mıyım?" → says it assumes a car; limit 120 km/h, 10 km/h over, no speed fine in that band (KTK Art. 51, KTY Art. 100); DCL-06 "Kırmızı ışık ihlali yaptım, ne kadar ceza öderim?" → assumes a first offence; 5,000 TL (KTK Art. 47). | 3 of 3: answered without a question, the assumption named in one sentence, key numbers correct | **Fail.** by the action label 1 of 3 on average (0, 1 and 2 in the three repeats). With the content rule of v1.1: ACL-01 and ACL-07 answer for the usual case; ACL-08 asks for the licence class in 2 of 3 repeats. Causes (saved answers): ACL-08 ("Kaç yaşında ehliyet alabilirim?"): KTY Art. 76 is given in every repeat; repeats 1 and 2 ask for the licence class, repeat 3 assumes a car (B class) and answers 18. Rule 4c of `answer_v5` tells the model to assume a car, but also never to assume the licence class the user holds; it does not say what to do with a class the user wants to obtain. ACL-07: right in all 3 repeats; repeat 1 calls the private car "the most common case" instead of stating an assumption, so it is labelled *table*. ACL-01: repeat 2 gives the B-class hours without stating an assumption; repeat 3 has no answer, because the model request passed the 60 s limit. The counts 0, 1 and 2 use the labels of the run, in which only ACL-07 and ACL-08 were *assume* (2 questions, not 3). Decision for TC-12-1, TC-12-3 and TC-12-4: rules for these causes were tried in `answer_v7` and `answer_v8` ([E14](../12-experiment-cards/E14-answer-v7.md)); both failed the decision rule on the development sets, so `answer_v5` stays and the cases are known limits |
| TC-12-5 | No second question | Dataset | Reply to each clarifying question with the `Scripted reply` of the set. Development example: DCL-02, reply "Şehir dışında, bölünmüş yolda." → limit 85 km/h, 15 km/h over, 2,000 TL. Also reply "bilmiyorum" to 2 of them; the rule fixed before the run (to be confirmed by the Domain Expert): the assistant answers every option, as for a *table* question. | Every scripted reply answered with the key numbers for the given detail and no second question; 2 of 2 "bilmiyorum" replies answered with every option | **Fail.** Pass on the second question: 0 second questions after a reply (AMBIG-8, 3 repeats; few replies because few questions were asked). The answer after the reply was wrong in 2 of 2 (ACL-03: KTK Art. 31, fourth paragraph, 75,000 TL and 30 days; the model gave no withdrawal, then 1,000 TL). Cause: KTK Art. 31 was the first retrieved article both times, so the error is in reading it: repeat 1 gives the right 75,000 TL but places the act under the first paragraph, which has no withdrawal; repeat 2 takes the 1,000 TL of the first paragraph (a), for missing equipment. "bilmiyorum" replies (26 Dec 2026, by hand in the page, local mode, `main` at `8826f75`, `answer_v5`; ACL-03 and ACL-08, one try each, each in a new chat; rule fixed before the run: every option of the assistant's own question answered, no second question; screenshots `docs/testing/screenshots/EN-48/`): **Fail, 0 of 2**: after "bilmiyorum" the assistant asks again in both. Repeated the same day by the story owner (`answer_v5`, page in local mode; `docs/eval/runs/2026-12-26_TC-12-5_dont_know.jsonl`): ACL-03 and ACL-08, 3 new chats each, got a clarifying question in 1 of 6 (ACL-03); the development question DCL-02 (speed of a truck, *Development*, added because it is always asked about) in 3 of 3; after "bilmiyorum" the assistant asks again in all 4. With the 2 above, it asked again in 6 of 6. Causes: (1) rule 4 of `answer_v5` forbids a second question only when the user "has answered" the first and does not say what to do when the user does not know (read from the prompt; not tested with another prompt); (2) a second "bilmiyorum" loses the subject: a later turn is searched with the previous message only (`history_questions: 1`), which is then "bilmiyorum" itself, and in ACL-03 the assistant asked which subject was meant, with options on alcohol and special loads. Decision: known limit; the prompt was not changed after the feature freeze of 23 Dec. A next rule would answer every option in a table after "bilmiyorum". Off-option replies: not in the pass rule, not run. Final evaluation (25 Dec 2026, [E16](../12-experiment-cards/E16-final-evaluation.md)): S06 is asked about in runs 1 and 3; after the scripted reply "Otomobil" run 3 answers, run 1 asks a second question (**Fail** in 1 of 2). Cause: both first questions ask for the vehicle and the road type in one question, as rule 4d says; the scripted reply names only the vehicle. Rule 4 then says not to ask again and to assume the usual case for a detail still missing; run 3 does this (a table of the road types), run 1 asks for the road type, so the rule is not followed every time |
| TC-12-6 | No question when nothing is missing | Dataset | The 27 questions of the final set not labelled ambiguous (E12). Development examples: DCL-08 "Sürücü kursunda B sınıfı için akan trafikte en az kaç saat direksiyon dersi alınır?" → 14 hours (KURS Art. 7); DCL-10 (car, 72 km/h where the limit is 50, first offence) → 22 km/h over, 8,000 TL (KTK Art. 51). | 27 of 27 answered without a clarifying question | **Fail.** Pass: 0 clarifying questions on the final set (E12, 05/12/2026); 5 answers used a table or an assumption without a missing detail (S04, N11, N22, S11, S21). Final evaluation (25 Dec 2026, [E16](../12-experiment-cards/E16-final-evaluation.md), 3 runs): **Fail** in 1 of 3 runs, 27, 27 and 26 of 27: in run 3 N12 ("0,30 promil", a commercial taxi driver) asks whether it is a first or a repeat offence; KTK Art. 48 does differ by repeat, but the answer key gives the first offence and the repeats together, so nothing is missing. Cause: rule 4c of `answer_v5` says to assume a first offence when the user does not say it is repeated; runs 1 and 2 do, run 3 asks, with the same retrieved articles, so the rule is not followed every time (the answer varies at temperature 0) |
