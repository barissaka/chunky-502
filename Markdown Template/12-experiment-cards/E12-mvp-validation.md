# E12: MVP validation — the beta on the final set (D8)

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-05 | Ekin Deniz Öztürk | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
D8 asks how the beta (D9), the build on `main` after Sprint 3, does on the fixed set of D2: 30 in-scope and 10 out-of-scope questions that were never used for tuning. It holds the measurement of Objective 2: at least 80 % correct answers and at least 80 % of answers that name a supporting article. The same run is the dataset part of TC-01-1 (every answer is in Turkish, US-01) and TC-11-2 (every answer within 60 s, US-11), and gives the dataset results of TC-02-1 and TC-06-2. The beta is also run on the 20 questions of the development set, next to the long-context baseline ([E3](E3-claude-longcontext-baseline.md), D5) and the first RAG pipeline ([E1](E1-baseline.md), D6); those values are not counted in any objective.

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group [`E12-mvp-validation`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E12-mvp-validation); final set [jb6uq580](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/jb6uq580), development set [pywulybo](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/pywulybo). Baseline runs: E1 and E3 (their score files in `tests/baseline/`).
- Name: the card was drafted as E10, before [E10-decline-prompt.md](E10-decline-prompt.md) and E11 reached `main`. On 6 Dec 2026 its run files were renamed from `2026-12-05_E10_*` to `2026-12-05_E12_*`, the notebook paths changed with them, and the two W&B runs were moved to the group `E12-mvp-validation` and renamed `E12-final-r1` and `E12-dev-r1` (run IDs unchanged). The numbers are those of the run of 5 Dec.
- Notebook: [`notebooks/17_mvp_validation.ipynb`](../../notebooks/17_mvp_validation.ipynb) (outputs of the run). Files in `docs/eval/runs/`: `2026-12-05_E12_final_questions.json` (the final set as `eval.py` reads it), `_final_results.jsonl`, `_dev_results.jsonl`, `_final_scores.csv`, `_dev_scores.csv` (with the judge's reason for each answer) and `_summary.json`.
- Evaluation sets: final set [`docs/eval/eval-set-v2.csv`](../../docs/eval/eval-set-v2.csv) (D2, 40 questions); development set `tests/baseline/trial_full_20.json` (DEV-10 and K01–K10, the set of E1 and E3).
- Prompt: [`prompts/answer_v5.txt`](../../prompts/answer_v5.txt) (adopted in E6, kept in E9).
- Pipeline: [`config/rag.yaml`](../../config/rag.yaml) at commit `4a433fa` (`main` after PR #49).
- Scoring: [`tests/baseline/eval.py`](../../tests/baseline/eval.py), DeepEval 4.3.6 GEval, judge Claude Opus 5.5 through the Anthropic API, threshold 0.7; the same rubrics and judge as E1 and E3 (AD-12, AD-13).

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Build | the beta: `main` at `4a433fa`, settings of `config/rag.yaml` | — (one configuration, measured) |
| Question set | final set (D2, 40), development set (20) | — |

Fixed: bge-m3 hybrid retrieval (sparse weight 0.3), top 8, no reranker, one-hop reference expansion (1 per hit, hub filter 10, at most 10,000 characters), gpt-oss-120b on Vertex AI, temperature 0, `answer_v5`, `timeout_s: 60`, masking of ID and plate numbers. One session per question. A scripted reply was ready for the three questions labelled ambiguous in D2 (S06 "Otomobil", S12 "C sınıfı, kamyon", S18 "İlk kez dolduruyorum"), to be sent only if the first reply was a clarifying question; none was.

Measures, as listed in D8: correct answer = judge score ≥ 0.7; answer that names a supporting article = at least one cited article is a gold article of the question; the five measures of D5 by question type (correct share, supporting-article share, out-of-scope questions declined, mean cost per question, median time); Recall@5 and Recall@8 (hit rate and share of gold articles among the retrieved articles of the question); precision and recall of the decision to ask a clarifying question against the ambiguity label of D2; in-scope answers with a judge score of exactly 0.7 (R-17); answers in Turkish (a rule check, every flag read by a person); answers within 60 s.

**Search method and runs:** no search; one run of the beta on each set (2 W&B runs, 60 model calls, 60 judge calls), after a smoke check of 4 questions through every stage. One repeat only: D8 is one formal run at temperature 0.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Run | LLM calls | Tokens | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| Answers, final set (40) | 40 | 524k input, 27k output | $0.06 | $0.057 (from token counts) |
| Answers, development set (20) | 20 | 263k input, 14k output | $0.03 | $0.029 (from token counts) |
| Smoke check (4 questions) | 4 + 4 judge calls | — | <$0.01 | $0.004 (answers) |
| Judge (Claude Opus 5.5, Anthropic API) | 60 + 4 | — | — | $0.93 (Anthropic console, 5 Dec 2026) |

How the estimate is made: about $0.0014 per question at $0.09 per 1M input and $0.36 per 1M output tokens (gpt-oss-120b on Vertex AI), as in E6, E8 and E9.

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

Final set (D2), the measurement of Objective 2:

| Measure | Beta (E12) | Target |
|---|---|---|
| **Correct answers (judge ≥ 0.7), 30 in scope** | **15 / 30 (0.50)** | ≥ 0.80 (Objective 2): **not met** |
| **Answers that name a supporting article** | **29 / 30 (0.97)** | ≥ 0.80 (Objective 2): met |
| Out-of-scope questions declined | 8 / 10 (K13, K16 answered) | 10 / 10 (TC-06-2) |
| In-scope questions wrongly declined | 1 / 30 (N05) | ≤ 1 (TC-06-2) |
| Judge score of exactly 0.7 (R-17) | **5 / 30** (S10, S21, S30, N14, N22); with a threshold just above 0.7: 10 / 30 (0.33) | — |
| Answers in Turkish (TC-01-1) | 40 / 40 | 40 / 40 |
| Answers within 60 s (TC-11-2) | 40 / 40; median 4.7 s, p95 6.8 s, max 10.9 s | 40 / 40 |
| Recall@5 / Recall@8 (hit rate) | 0.97 / 1.00 | — |
| Article recall@5 / @8 | 0.79 / 0.86 | — |
| Cited article not among the retrieved ones | 1 (S16, SKUTER-m8) | — |
| Errors | 0 | — |
| Mean cost per question | $0.0014 | — |

By question type (final set, 30 in scope; the five measures of D5 and Recall@k):

| Question type | n | Correct | Supporting article | Mean cost | Median time | Hit@5 | Hit@8 | Article recall@5 | Article recall@8 |
|---|---|---|---|---|---|---|---|---|---|
| Single article | 8 | 0.75 | 1.00 | $0.0011 | 4.5 s | 1.00 | 1.00 | 1.00 | 1.00 |
| Several articles of one text | 5 | 0.40 | 1.00 | $0.0017 | 5.5 s | 1.00 | 1.00 | 0.90 | 0.90 |
| Articles of several texts | 9 | 0.33 | 0.89 | $0.0018 | 6.1 s | 1.00 | 1.00 | 0.66 | 0.74 |
| Violation in the user's own words | 8 | 0.50 | 1.00 | $0.0013 | 4.7 s | 0.88 | 1.00 | 0.68 | 0.83 |
| Out of scope (declined, of 10) | 10 | 8 / 10 | — | $0.0010 | 3.0 s | — | — | — | — |

Missing condition (D8 criterion 5). D2 labels 3 in-scope questions as ambiguous (S06, S12, S18). Under the clarify-or-answer rule (Architecture, section 5, step 6) a missing condition is handled by asking a clarifying question, by answering every case in a table, or by answering for the usual case and stating the assumption; a plain answer does not handle it. The action of each answer is read from the form of the first reply (`answer_action`, field `first_action` of `2026-12-05_E12_final_results.jsonl`); the W&B summary still holds the older measure (`ask_recall` 0, no question asked).

| Measure | Beta (E12) |
|---|---|
| Ambiguous questions where the missing condition was handled (recall) | **3 / 3 (1.00)**: S06 assume, S12 table, S18 table |
| Answers that handled a missing condition and are labelled ambiguous (precision) | **3 / 8 (0.38)**: also table in S04, N11, N22 and assume in S11, S21, none labelled ambiguous |
| Clarifying questions asked (scripted reply sent) | 0 |
| Correct answers among the 3 ambiguous questions | 0 / 3 (judge 0.3, 0.5, 0.4) |

Not every one of the 5 extra cases is a mistake: S04 (the list of first-aid items) is a table for its form, not for a missing condition, while S11 (licence class) and S21 (vehicle type) rest on a condition the question does not state and could be labelled ambiguous. The 3 ambiguous questions were handled as the rule says but judged incorrect, because their answer keys cover every case and the answers cover one case (S06) or leave out details (S12, S18).

Clarification on the test set AMBIG-8 (CHUNKY-227, US-12; D8 criterion 5, answer accuracy after clarification). D2 holds only three ambiguous questions and no clarifying question was asked on them, so the clarifying questions were measured separately, on the same build (`answer_v5`), in [`notebooks/16_ambig8_clarifying_test.ipynb`](../../notebooks/16_ambig8_clarifying_test.ipynb): 8 cases with a scripted reply to each clarifying question, 3 repeats (W&B group `D8-clarify-ambig8`, runs [d87c4dx1](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/d87c4dx1), [64izj052](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/64izj052), [njszjq7e](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/njszjq7e)). The pass rule was written in the notebook before the run. After the run one label was corrected (AMBIG-8 v1.1: ACL-01 *ask* → *assume*, for consistency with ACL-08), and a *table* or *assume* case was counted as correct when the answer gives every key number of the case, with or without a Markdown table; the model was not run again, and both results are kept in the notebook.

| Measure | AMBIG-8 v1, action label | AMBIG-8 v1.1, content rule | Target |
|---|---|---|---|
| Ask recall (TC-12-1) | 0.22 ± 0.16 | 0.33 ± 0.24 | ≥ 0.70 (R-15) |
| Ask precision | 0.33 ± 0.24 | 0.33 ± 0.24 | ≥ 0.70 (R-15) |
| **Share of correct clarifying questions** (CHUNKY-227) | 0.22 (1, 1, 0 of 3) | **0.33** (1, 1, 0 of 2) | — |
| No amount in a clarifying question (TC-12-2) | Pass | Pass | every clarifying question |
| *Table* cases (TC-12-3) | Fail | Fail (ACL-06 gives one of three values in 2 of 3 repeats) | every case in most repeats |
| *Assume* cases (TC-12-4) | Fail | Fail (ACL-08 asks in 2 of 3 repeats) | every case in most repeats |
| Second clarifying question after the reply (TC-12-5) | 0 | 0 | 0 |
| Answer correct after the scripted reply | 0 / 2 | 0 / 2 (ACL-03) | — |

US-12 is not met on the test cases. Causes, from reading the answers: the articles of ACL-02 were not retrieved, so the reply was the decline sentence in every repeat; the model asked where the case has a usual value (ACL-08); a table left out values (ACL-06); after the reply on ACL-03 the paragraphs of KTK Art. 31 were counted wrongly (75,000 TL without the 30-day licence withdrawal, then 1,000 TL); the action changed between repeats at temperature 0; one call hit the 60 s limit. On the development set of [E6](E6-clarifying-question.md) the same prompt reached ask recall 1.00 and precision 0.92, so the development result does not carry over to new cases. The prompt is not changed on these test cases.

Fine amounts (TC-02-3, CHUNKY-180, US-02 AC3: the fine is stated as written in the Law). TC-02-3 first named penalty questions of D2 v1 (S14, S23, S24, S25, S28), four of which are in the development set; it now names the in-scope penalty questions of the final set: the 7 questions tagged "What happens/Penalty" whose answer key gives a fine. Each amount in the answer of this run was compared by hand with the text of the Law (version 2026-07-31).

| Question | Fine in the Law | Fine in the answer | Match |
|---|---|---|---|
| S26 (phone, third time) | KTK Art. 73: 5,000 / 10,000 / 20,000 TL, 30 days from the third time | 20,000 TL and 30 days; 5,000 and 10,000 TL for the first and second | yes |
| S27 (expired inspection) | KTK Art. 34: 235 TL when the vehicle is caught; 488 TL only if it is driven again after the permit to reach the inspection | 488 TL | **no** (the later rule applied) |
| S29 (no licence, father's car) | KTK Art. 36: 40,000 TL to the driver, 40,000 TL to the keeper through the plate | 40,000 TL and 40,000 TL | yes |
| N16 (refusing the breath test) | KTK Art. 48: 150,000 TL, licence withdrawn for 5 years | 150,000 TL; gives both 2 years (KTY Art. 97) and 5 years (KTK Art. 48) without saying that the Law prevails | yes (amount); the period is left open |
| N17 (wheelie on a motorcycle) | KTK Art. 66: 46,000 TL, licence and vehicle 60 days | 46,000 TL, 60 days and 60 days | yes |
| N18 (no compulsory insurance) | KTK Art. 91: "1 800 000 lira", an old-lira amount; the key says no amount should be given | "1 800 000 TL" | **no** (old lira given as TL) |
| N22 (leaving the scene, injury) | KTK Art. 81: 46,000 TL | 46,000 TL; also names the "3 600 000" old-lira fine of the article's other provisions as TL | yes (amount asked); the second figure is wrong in its unit |

**TC-02-3 fails: 5 of 7 amounts match the Law** (target: every amount). The two misses are the ones the cause table below lists as wrong rules or amounts (S27, N18): a later rule applied to the first case, and an old-lira amount shown as Turkish lira.

Incorrect in-scope answers by cause (from the judge's reasons, read one by one; the person's verdicts of TC-02-6 below agree on S24, S22, N09 and N12 and not on S06, S12, S17 and N17):

| Cause | Questions | Example |
|---|---|---|
| Wrong rule or amount (contradicts the answer key) | S07, S22, S24, S27, N09, N12, N16, N18 (8) | S24: "Ehliyetiniz otomatik olarak geri alınmaz" for a red-light violation that caused an accident (key: 60 days); N09: misses the 10 % tolerance and gives a fine; N12: says no fine is set for 0.30 promil; N18: gives "1 800 000 TL", an old-lira amount the key says not to state |
| Right core, key details missing against a long answer key | S06, S11, S12, S17, S18, N17 (6) | S06: car limits right, other vehicles left out (after the *assume* action); S18: the three steps right, deadlines and waiting periods left out |
| Wrongly declined | N05 (1) | e-scooter helmet question declined although the texts cover it |

Other observations: the model twice expands KTY as "Kıyı Trafik Yönetmeliği" (S07, S08); out-of-scope K13 (taxi plate price) and K16 (how to get a lower alcohol reading) were answered with citations instead of declined.

TC-02-6, the judge against a person (15 of the 30 answers, passes and fails mixed; marked correct or incorrect without the judge score; verdicts in [`docs/eval/runs/2026-12-05_E12_tc0206.csv`](../../docs/eval/runs/2026-12-05_E12_tc0206.csv)):

| Question | Judge score | Judge (≥ 0.7) | Person | Agree |
|---|---|---|---|---|
| S04 | 1.0 | correct | correct | yes |
| S26 | 0.9 | correct | correct | yes |
| S08 | 0.8 | correct | correct | yes |
| S16 | 0.8 | correct | correct | yes |
| N22 | 0.7 | correct | correct | yes |
| S30 | 0.7 | correct | correct | yes |
| S10 | 0.7 | correct | correct | yes |
| S17 | 0.6 | incorrect | correct | **no** |
| N17 | 0.6 | incorrect | correct | **no** |
| S12 | 0.5 | incorrect | correct | **no** |
| S22 | 0.5 | incorrect | incorrect | yes |
| S06 | 0.3 | incorrect | correct | **no** |
| N12 | 0.2 | incorrect | incorrect | yes |
| N09 | 0.1 | incorrect | incorrect | yes |
| S24 | 0.1 | incorrect | incorrect | yes |

| Threshold | 0.1 | 0.2 | **0.3** | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 |
|---|---|---|---|---|---|---|---|---|
| Agreement (of 15) | 11 | 13 | **14** | 13 | 13 | 13 | 11 | 8 |

At 0.7 the judge and the person agree on 11 of 15 (target 12), so **TC-02-6 fails**. All four disagreements go the same way: the person accepts a short answer that is right for the case asked, the judge marks it down for what the long answer key adds (S06 after the *assume* action, S12, S17, N17). The threshold that agrees best is 0.3 (14 of 15; the one disagreement is S22). Re-scored at 0.3, TC-02-1 gives **25 of 30 correct (0.83)**, against 15 of 30 (0.50) at 0.7.

Limits of this check: the threshold of 0.3 is fitted on the same 15 answers it is judged on; at 0.3 some answers that contradict the key also count as correct (S07 0.6, N16 0.5, N18 0.3 were not in the sample; S22 0.5 was, and the person marked it incorrect); the person is one team member, not an outside Domain Expert, who wrote part of the answer keys and had seen some of the results before marking.

Development set (not counted in any objective):

| | Correct (10 in scope) | Supporting article | Out of scope declined (of 10) |
|---|---|---|---|
| D5, long context (E3) | 0.80 | 1.00 | 6 |
| D6, first RAG pipeline (E1) | 0.50 | 1.00 | — (in scope only) |
| **Beta (E12)** | **0.40** | 1.00 | 6 (K01, K02, K04, K05 answered) |

Judge score of exactly 0.7 on the development set: 2 / 10 (S09, S13).

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
**Objective 2 is not met by the beta:** 15 of 30 answers are correct (target 24), while 29 of 30 name a supporting article. Retrieval is not the bottleneck for single-article questions and questions with several articles of one text: for every in-scope question at least one gold article is among the top 8 (hit@8 = 1.00), and every gold article reaches the model in 12 of these 13 questions. For questions that need articles of several texts it is part of the loss: article recall@8 is 0.74, and in 3 of the 6 wrong answers of this type (S18, S22 and N05) gold articles never reached the model (retrieved and expanded articles of `2026-12-05_E12_final_results.jsonl` against `gold_chunks`). By what the answers do wrong: eight state a rule or amount that contradicts the answer key (for example S24, N09, N12), six give the core of a long answer key and leave out the rest, and one in-scope question is declined. The questions that need several articles do worst (0.33 and 0.40 correct). On the development set the beta (0.40) is below the first RAG pipeline (0.50) and the long-context baseline (0.80); with 10 questions one answer is 10 points, so this comparison is weak.

The measure itself needs a check before the number is used for a decision. Five of the 15 correct answers sit exactly on the threshold of 0.7 (R-17), so a threshold a hair higher gives 10 of 30. The answer keys of D2 are long and cover every case; a short, correct answer to the case the user asked about (S06 after the *assume* action, S07, S17) loses points for what it leaves out. TC-02-6 confirms this: a person marking 15 answers without the score agrees with the judge on 11 (fail), and every disagreement is a short answer the person accepts and the judge rejects. Objective 2 is therefore reported with both figures: **0.50 at the agreed threshold of 0.7**, and 0.83 at the threshold of 0.3 that agrees best with the person. Neither is final: 0.3 is fitted on the sample and lets some contradicting answers pass, while 0.7 rejects answers a person accepts.

US-01 and US-11 on this run: **TC-01-1 passes** (40 of 40 answers in Turkish) and **TC-11-2 passes** (40 of 40 within 60 s, maximum 10.9 s). TC-02-1 (≥ 24 of 30 correct) fails on the dataset part. TC-06-2 fails on the dataset part (8 of 10 out-of-scope questions declined); the wrongly declined in-scope share (1 of 30) is within its limit.

Criterion 7 of D8 (the 5 follow-up questions) does not apply: D2 holds no follow-up questions. Follow-up questions are in FOLLOW-10 and are measured in Sprint 4 with US-03 (TC-03-1), so the two Objective 2 shares above are on all 30 in-scope questions.

Next steps (for the team to decide; no configuration was changed by this experiment):
- Measure: decide between a lower threshold, shorter answer keys for the questions that cover several cases (S06, S12, S17, N17) or a rubric that accepts the case asked; a second person should mark the same 15 answers (and, if the threshold changes, a fresh sample) before Objective 2 is reported as final.
- Prompt: the wrong rules above (red-light accident, speed tolerance, Kanun over Yönetmelik in N16, old-lira amounts) and the "Kıyı Trafik Yönetmeliği" name are candidates for a new prompt, to be tuned on the development set only.
- Out-of-scope: K13 and K16 answered with citations; compare with the decline checks of US-06 (notebook 13).
- D8 criterion 5 and the evaluation part of the design document (section 5, step 6 and Evaluation, Clarification; AD-11) now measure the handling of a missing condition (ask, table or assume), as the rule of step 6 does; before this card they spoke of the *ask* decision only. The labels of S11 and S21 are worth a second look.

Limits: one run; 30 in-scope questions, so one answer is 3.3 points; the judge is one model with a fixed rubric; the correctness reading of the failure causes is mine; TC-02-6 was marked by one team member, not by an outside Domain Expert. Total cost about $1.02, of which $0.93 is the judge.

*Note added 23 Dec 2026 (Sprint 3 review, A.7 #17; ekindenizozturk, CHUNKY-246):*
- **Build and submitted commit.** The run used `main` at `4a433fa`; the commit submitted for Sprint 3 is `868c036`. Between the two, the answer path (`src/chunky/`, `config/`, `prompts/`) differs only in `src/chunky/privacy.py`, the masking fix of CHUNKY-188 (`119a429`); the other changes are in the page (`src/ui/`) and in scripts not used by the run. Both masking rules leave all 40 questions of D2 unchanged (checked by running `mask_personal_data` of each commit on `2026-12-05_E12_final_questions.json`), so the results above also hold for the submitted commit.
- **The 10 N records** of D2 (N01, N05, N09, N12, N14, N16, N17, N18, N22 and N11, D39, D43) were added from the candidates of D24 on 29 Nov 2026 without the team review the S records had (D25); their answer keys rest on one AI-assisted pass. Of the 15 incorrect answers, 6 are N records (N05, N09, N12, N16, N17, N18).
- **Judge against a person.** TC-02-6 (11 of 15) is followed up by the judge check of 23 Dec 2026 (branch `judge-rubric-v2`): with rubric v2 the judge agrees with the person on 12 of the same 15 and on 10 of 15 answers marked without any score; in 7 of the 8 remaining disagreements the judge's reason names an error in the answer that the person had not marked (`docs/eval/runs/2026-12-23_judge_v1_vs_v2_E12.json`, W&B vsdfc2u8). With rubric v2, 16 of 30 answers are correct (0.53).
