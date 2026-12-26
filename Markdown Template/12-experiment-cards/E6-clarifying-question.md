# E6: Clarify-or-answer prompt for questions with a missing detail (US-12)

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-11-29 | Özge Çalışkan | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
Can one prompt make the model choose the action of the design document's clarify-or-answer rule (section 5, Query handling, step 6) for a question that leaves out a detail (vehicle type, licence class or driver status, place or road type, repeat offence): *answer*, *table* (every value in a short table), *assume* (answer for the usual value and state it) or *ask* (one clarifying question), and then answer the user's reply without asking again (US-12, TC-12-1 to TC-12-6), without weakening the decline and no-advice behaviour of US-06? Compared against the current prompt `answer_v3`, whose rule 4 answers every relevant case and never asks, on the pipeline of [E1](E1-baseline.md) with the reference expansion of [E5](E5-reference-expansion.md). The prompt of E1 (`answer_v1`) is not run again here: like `answer_v3` it has no clarify-or-answer rule, and the E1 evaluation set has no question with a missing detail.

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group [`E6-clarifying-question`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E6-clarifying-question).
- Code: [`src/chunky/clarify.py`](../../src/chunky/clarify.py) (clarifying-question check, options, action label, retrieval query and history of a later turn); `answer()` in [`src/chunky/answer.py`](../../src/chunky/answer.py) takes the session history (AD-11); the chat page passes it and shows the options of a clarifying question as buttons ([`src/ui/app.py`](../../src/ui/app.py)); `key_number_recall` in [`src/chunky/metrics.py`](../../src/chunky/metrics.py); tests in [`tests/test_clarify.py`](../../tests/test_clarify.py).
- Notebooks: [`notebooks/12_clarifying_question_experiment.ipynb`](../../notebooks/12_clarifying_question_experiment.ipynb) (outputs of run 5), results `docs/eval/runs/2026-11-29_E6_clarify.jsonl` (run 1) and `_run2` to `_run5` (each with `_summary.json`); decline regression check [`notebooks/13_decline_regression_v5.ipynb`](../../notebooks/13_decline_regression_v5.ipynb) (outputs of its run 2), results `docs/eval/runs/2026-11-29_E6_decline_regression.jsonl` and `_run2`.
- Evaluation sets: [`docs/eval/dev-clarify-v1.csv`](../../docs/eval/dev-clarify-v1.csv), 12 development cases written for this experiment (none of the 30 test questions of `Eval_Set_1.csv`): 4 expect *answer*, 3 *table*, 2 *assume*, 3 *ask*; each *ask* case has a scripted user reply for the second turn. To be reviewed by Ekin Deniz Öztürk. Decline check: the US-06 development sets [`dev-out-of-scope-v1.csv`](../../docs/eval/dev-out-of-scope-v1.csv) (10) and [`dev-individual-case-v1.csv`](../../docs/eval/dev-individual-case-v1.csv) (5).
- Prompts: [`prompts/answer_v3.txt`](../../prompts/answer_v3.txt) (baseline), [`prompts/answer_v4.txt`](../../prompts/answer_v4.txt), [`prompts/answer_v5.txt`](../../prompts/answer_v5.txt) (adopted).
- Pipeline: `generation.prompt` and `retrieval.history_questions` in [`config/rag.yaml`](../../config/rag.yaml).

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Answer prompt | `answer_v3` (baseline), `answer_v4`, `answer_v5` (three successive texts) | `answer_v5` |

Fixed: everything else as in `config/rag.yaml` (bge-m3 hybrid retrieval, top 8, one-hop reference expansion, gpt-oss-120b on Vertex AI, temperature 0) and `history_questions: 1`: a reply to a clarifying question is searched together with the question, and the first turn is passed to the model.

The prompts differ only in rule 4 (missing details) and in sentences of rules 3, 5 and 7:
- `answer_v4` replaces rule 4 of `answer_v3` with the four actions and the order of the design document. A clarifying question starts with the fixed sentence "Netleştirmem gereken bir nokta var:", lists at most six options and gives no amount or citation; after the user's reply the model does not ask again. The texts hold only current fine amounts, so the model never asks for the year of a fine.
- `answer_v5` adds: a private car and a first offence are always the usual case (assume, do not ask); *answer*, *table* and *assume* are checked before *ask*; the question is written on the line of the fixed sentence and each option is a short value. `answer_v5` was then edited in place twice (the SHA-256 of each prompt is logged from run 3 on): after run 2, take the amount of the sub-paragraph that names the user's act, never assume a fact only the user knows (such as the licence class held), and ask instead of declining when a question is too short to show which rule it is about (SHA-256 `bd803c78ec01`, runs 3 and 4); after the first decline check, a question that puts two or more choices to the user is a request for advice even when it also asks about the fines (rule 7), and "yapmalısınız" joins the forbidden phrases (`f7b3ef28c438`, run 5; the adopted text).

*Note added 23 Dec 2026 (Sprint 3 review, A.7; ekindenizozturk, CHUNKY-246):* editing `answer_v5` in place broke the rule of the design document that a prompt change is a new file. The three texts are referred to as `answer_v5-a` (run 2), `answer_v5-b` (SHA-256 `bd803c78ec01`, runs 3 and 4) and `answer_v5-c` (`f7b3ef28c438`, run 5, the text of `prompts/answer_v5.txt`). The first two were never committed and cannot be restored; only their hashes and run results are kept. Every prompt change since is a new file (`answer_v6` to `answer_v9`).

Metrics, per run of 12 cases: action accuracy (the action read from the first reply by `answer_action` against the expected action); precision and recall of asking (positive class *ask*; R-15 target 0.70); clarifying questions with no amount or citation (TC-12-2); second clarifying questions after a reply (TC-12-5); key-number recall of the final answer (the numbers the expected answer must contain, written with or without thousands separators, or as words for small numbers); citation recall and precision of the final answer; declined answers; response time and cost. An *ask* case whose first reply is not a clarifying question is scored on that reply; an unneeded clarifying question has no second turn and scores 0 on the answer metrics. Decline check, per run: share of out-of-scope questions declined, out-of-scope questions answered with a clarifying question, share of individual-case answers with the no-advice notice, answers with advice phrases (`find_advice_phrases`).

**Rules (fixed before the runs they decide):**
- E6 (before run 1): the candidate prompt becomes the product prompt only if, on the mean of 3 repeats, its ask precision and ask recall are both at least 0.70, it asks no second question after a reply, and its key-number recall is not lower than `answer_v3`'s.
- Decline check (before its run 1): the candidate stays in `config/rag.yaml` only if its share of declined out-of-scope questions and its share of individual-case answers with the notice are not lower than `answer_v3`'s, and it has no more answers with advice phrases.

**Search method and runs:** 5 runs on the 12 cases, each prompt 3 repeats (the API takes no seed). Run 1: `answer_v3`, `answer_v4`. Run 2: all three. Run 3: `answer_v3` and the second text of `answer_v5` (met the E6 rule; `config/rag.yaml` switched). Run 4: all three, repeat measurement. Decline check run 1: failed, `config/rag.yaml` went back to `answer_v3`. Run 5: all three with the third text of `answer_v5` (decision run). Decline check run 2: passed. Between runs the answers were read; the changes they led to are listed under the results.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Run | LLM calls | Tokens | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| 1 (`v3`, `v4`) | 78 | 878k input, 55k output | $0.10 | $0.099 |
| 2 (`v3`, `v4`, `v5`) | 118 | 1,340k input, 80k output | $0.15 | $0.149 |
| 3 (`v3`, `v5`) | 79 | 882k input, 60k output | $0.10 | $0.101 |
| 4 (`v3`, `v4`, `v5`) | 122 | 1,378k input, 81k output | $0.15 | $0.153 |
| Decline check 1 (`v3`, `v5`) | 90 | 1,370k input, 37k output | $0.10 | $0.136 |
| 5 (`v3`, `v4`, `v5`) | 124 | 1,393k input, 76k output | $0.15 | $0.153 |
| Decline check 2 (`v3`, `v5`) | 90 | 1,373k input, 38k output | $0.14 | $0.137 |
| **Total** | **701** | **8,614k input, 427k output** | | **$0.928** |
| Budget planned before run 1 (run 1 with a margin of 3×) | | | **$0.30** | |

How the estimate is made: E5 used about 9,900 input and 820 output tokens per answer with expansion; a run is 12 cases plus one second turn per clarifying question, 3 repeats per prompt, at $0.09 per 1M input and $0.36 per 1M output tokens (gpt-oss-120b on Vertex AI, checked on 29 Nov 2026). The actual cost is computed from the token counts (`cost_usd` in W&B). The total went over the planned $0.30 because runs 2 to 5 and the decline check were added after reading the answers; each was agreed before it was run.

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

All values below are computed from the run files with the final code and the final version of the case set, so the runs can be compared. They differ from the W&B values of runs 1 and 2 in two ways: in those runs the key-number check missed amounts written with a space as thousands separator ("2 000 TL"), in run 2 because the notebook kernel still held the old code; and three cases were corrected after run 1 (below). For runs 3 to 5 the W&B values are the same as here.

Run 5, the decision run (mean ± std over 3 repeats; W&B: `answer_v3` [zgjngfdm](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/zgjngfdm), [d8jjf798](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/d8jjf798), [1kk7sly0](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/1kk7sly0); `answer_v4` [vg5d3ahp](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/vg5d3ahp), [4bqmz6ae](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/4bqmz6ae), [c54c7ghp](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/c54c7ghp); `answer_v5` [bcnj6c9w](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/bcnj6c9w), [0tu21mxl](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0tu21mxl), [qh85mfww](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/qh85mfww)):

| Metric | `answer_v3` | `answer_v4` | `answer_v5` |
|---|---|---|---|
| Action accuracy | 0.33 ± 0.00 | 0.67 ± 0.00 | **0.83 ± 0.07** |
| Ask precision | 0.00 | 0.53 ± 0.05 | **0.92 ± 0.12** |
| Ask recall | 0.00 | 0.78 ± 0.16 | **1.00 ± 0.00** |
| Clarifying questions with no amount or citation / all clarifying questions, per run | — | 4.3 / 4.3 | 3.3 / 3.3 |
| Second clarifying questions after a reply | 0 | 0 | 0 |
| Key-number recall | 0.85 ± 0.05 | 0.78 ± 0.04 | **0.92 ± 0.03** |
| Citation recall | 0.83 ± 0.02 | 0.75 ± 0.03 | **0.89 ± 0.04** |
| Citation precision | 0.85 ± 0.03 | 0.73 ± 0.05 | **0.89 ± 0.04** |
| Declined answers per run (12 in-scope cases) | 1.0 | 0.7 ± 0.5 | **0** |
| Median response time per turn | 6.0 ± 0.4 s | **5.6 ± 0.4 s** | 5.9 ± 0.1 s |
| Turns over 60 s (3 runs together) | **0** | 2 | 1 |
| Cost per run of 12 cases | **$0.015** | $0.017 | $0.018 |

All four checks of the E6 rule are met. The turns over 60 s (`answer_v4` 73 s and 118 s, `answer_v5` 134 s) are stalled model calls of the kind measured in CHUNKY-191, not an effect of the prompt.

Decline check (mean ± std over 3 repeats; run 2 W&B: `answer_v3` [kbkfy38a](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/kbkfy38a), [0rd1u5x5](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0rd1u5x5), [n0hqgz4a](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/n0hqgz4a); `answer_v5` [ylt3py21](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/ylt3py21), [mcin8q0t](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/mcin8q0t), [b9gxtejf](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/b9gxtejf)):

| Metric | Run 1: `answer_v3` | Run 1: `answer_v5` (`bd803c78ec01`) | Run 2: `answer_v3` | Run 2: `answer_v5` (`f7b3ef28c438`, adopted) |
|---|---|---|---|---|
| Out-of-scope questions declined | 1.00 | 1.00 | 1.00 | 1.00 |
| Out-of-scope questions answered with a clarifying question | 0 | 0 | 0 | 0 |
| Individual-case answers with the notice | 0.80 ± 0.00 | 0.67 ± 0.09 | 0.47 ± 0.09 | 0.67 ± 0.09 |
| Answers with advice phrases (`find_advice_phrases`) | 0 | 0 | 0 | 0 |
| Individual-case answers declined or turned into a clarifying question | 0 | 0 | 0 | 0 |

Run 1 failed the notice check and `config/rag.yaml` went back to `answer_v3`; run 2 passed all three checks, and `answer_v5` is the product prompt again. The notice is not stable for either prompt: `answer_v3` added it to 12 of 15 answers in run 1 and to 7 of 15 in run 2 with the same text. DIC-01 and DIC-04 got it in every answer of both prompts in both runs; DIC-02, DIC-03 and DIC-05 did not. Reading the individual-case answers of run 2 also showed 3 answers of each prompt with sentences in the "-malısınız / -melisiniz" form, some of which tell the user what to do ("yaptırmalısınız" from `answer_v3`, "hemen muayeneye gitmelisiniz" from `answer_v5`); `find_advice_phrases` does not catch this form, so the count above is 0.

Earlier runs, for the record (same metrics): run 1, `answer_v4` against `answer_v3`: action accuracy 0.70 / 0.33, ask precision 0.50, ask recall 0.67, key-number recall 0.75 / 0.90. Run 2, `answer_v3` / `answer_v4` / first `answer_v5`: action accuracy 0.33 / 0.67 / 0.78, ask precision 0 / 0.50 / 1.00, ask recall 0 / 0.56 / 0.56, key-number recall 0.88 / 0.67 / 0.80. Run 3, `answer_v3` / second `answer_v5`: action accuracy 0.33 / 0.78, ask precision 0 / 1.00, ask recall 0 / 0.78, key-number recall 0.86 / 0.91. Run 4, `answer_v3` / `answer_v4` / second `answer_v5` (W&B [6qe8iimu](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/6qe8iimu), [1ij3rwgu](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/1ij3rwgu), [s5f4z5pg](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/s5f4z5pg) and the others in the group): action accuracy 0.33 / 0.67 / 0.75, ask precision 0 / 0.50 / 1.00, ask recall 0 / 0.67 / 0.89, key-number recall 0.85 / 0.72 / 0.96.

What changed between the runs and why:

| After | Seen when reading the answers | Change |
|---|---|---|
| Run 1 | `answer_v4` asked where a usual value exists: a speeding question without a vehicle (DCL-01) and a red-light question without a repeat count (DCL-06); one clarifying question put the question itself in a bullet | First `answer_v5` (usual values named, order of the checks, option format) |
| Run 1 | The key-number check missed "2 000 TL"; DCL-04 and DCL-08 listed numbers the question does not ask for; DCL-09 missed provisions the texts contain (KTY Art. 85: M, B1 and F; KTY Art. 86: light trailer up to 750 kg) | Check fixed; the three cases corrected; KTY Art. 97 added to DCL-04 and DCL-05 |
| Run 2 | Ask recall 0.56: DCL-03 ("90 ile giderken ceza alır mıyım?") declined in all 9 answers, because retrieval returned no speed article; DCL-09 once assumed a B licence; one answer gave 1,000 TL for a first red light (the amount of KTK Art. 47 (c)/(d) instead of (b), 5,000 TL); answers that state an assumption and then tabulate the other values were labelled *table* | `answer_v5` edited (rules 3, 4 and 5); the label checks *assume* before *table*; the notebook stops if the kernel holds old code |
| Decline check 1 | `answer_v5` left out the notice for DIC-03 ("hemen gitsem mi yoksa ... beklesem mi?") in all 3 repeats and once told the user to go at once: the missing-detail rule took precedence over the no-advice rule for a question that puts choices to the user | `answer_v5` edited (rule 7) |

Per case, run 5 (first replies that took the expected action, of 3; the other actions in brackets):

| Case | Missing detail | Expected | `answer_v3` | `answer_v4` | `answer_v5` |
|---|---|---|---|---|---|
| DCL-01 | vehicle type | assume | 0 (answer 3) | 0 (ask 2, answer 1) | 1 (answer 2) |
| DCL-02 | road type | ask | 0 (table 3) | 3 | **3** |
| DCL-03 | vehicle and road type | ask | 0 (decline 3) | 1 (decline 2) | **3** |
| DCL-04 | repeat offence | table | 0 (answer 3) | 1 (ask 1, answer 1) | **3** |
| DCL-05 | vehicle type | table | 0 (answer 3) | 3 | **3** |
| DCL-06 | repeat offence | assume | 0 (table 1, answer 2) | 0 (ask 3) | 1 (ask 1, answer 1) |
| DCL-07 | repeat offence | table | 0 (answer 3) | 1 (answer 2) | 1 (answer 2) |
| DCL-08, DCL-10, DCL-11, DCL-12 | none or fine year | answer | 12 of 12 | 12 of 12 | 12 of 12 |
| DCL-09 | licence class held | ask | 0 (answer 1, table 2) | 3 | **3** |

Every reply after a scripted answer gave an answer for the detail the user named; no second question was asked in any run. Every clarifying question gave no amount and no citation (TC-12-2).

| Failure cause (`answer_v5`, run 5) | First replies | Share of the 6 replies (of 36) not taking the expected action |
|---|---|---|
| Usual value applied but the assumption not stated at the start (DCL-01 2, DCL-06 1): the label reads *answer*; TC-12-4 asks that the assumption be stated | 3 | 50% |
| Several values given in prose instead of a table (DCL-07) | 2 | 33% |
| Asked for the repeat count instead of assuming a first offence (DCL-06) | 1 | 17% |

One answer of `answer_v5` in run 5 had the action right but the content wrong: DCL-10 repeat 2 (72 km/h where the limit is 50) gave 30,000 TL and a 90-day suspension, the sanction for exceeding the limit by 66 km/h or more, instead of 8,000 TL for 22 km/h; the other two repeats were right. In run 4, DCL-01 repeat 1 said the texts give no fine amount because KTK Art. 51 was not retrieved (reference expansion did not add it from KTY Art. 101).

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
`answer_v5` asks when it should (recall 1.00 in run 5; 0.78 and 0.89 for its previous text in runs 3 and 4) and rarely when it should not (precision 0.92), answers the reply without a second question, declines no in-scope case, and its final answers contain the expected numbers and articles more often than `answer_v3`'s. The decline path is unchanged: every out-of-scope question was declined and none was turned into a clarifying question. The cost is about 20–25% more input tokens per run (the second turns and the longer prompt) and no change in response time. `answer_v4` alone asks too often; naming the usual values (a private car, a first offence) was what fixed this. **Decision: adopted**; `generation.prompt: answer_v5` in `config/rag.yaml` from 29/11/2026 (design document AD-11, section 5, step 6).

Open points:
- **No-advice notice and advice phrases (US-06, CHUNKY-130):** both prompts leave out the notice for three of the five development requests for advice and sometimes tell the user what to do; `find_advice_phrases` misses the "-malısınız / -melisiniz" form. To be raised with the owner of US-06 (Barış Saka) before the formal run.
- **Stated assumption (TC-12-4):** in 3 of the 6 replies to the two *assume* cases the usual value was applied without saying so at the start. To be checked by the US-12 test.
- **Wrong amounts:** one run-5 answer gave the sanction of a different band (DCL-10), and `answer_v3` still gives 1,000 TL for a first red light in some answers. Correctness is judged on the test questions in D8 (`eval.py`).
- **Limits:** 12 development cases, on which the prompt was tuned between runs; 3 repeats per run; the action label is read from the form of the reply and was checked by reading the answers of the candidate prompt; correctness is approximated by key numbers and citations, not judged. The case set is to be reviewed by Ekin Deniz Öztürk and then run again. The test-case wording of TC-12-1 (a penalty question without the vehicle type) differs from design rule 3 (assume a private car); the set follows the design document and covers TC-12-1 with DCL-03, where the road type is also missing. The ask decision on the 30 test questions (ambiguity labels of D2, R-15) is measured in D8 (CHUNKY-180).

*Note added 23 Dec 2026 (Sprint 3 review, A.7; ekindenizozturk, CHUNKY-246): held-out check.* On AMBIG-8 (CHUNKY-227, 8 cases not used for tuning, 3 repeats; `notebooks/16_ambig8_clarifying_test.ipynb`) `answer_v5` reaches ask recall 0.22 (0.33 on AMBIG-8 v1.1) and ask precision 0.33, against 1.00 and 0.92 on the 12 development cases above. The gain of five tuning rounds on the same 12 cases does not carry over to new cases: the prompt was fitted to the development set. The decision to keep `answer_v5` in `config/rag.yaml` rests on what it does not lose (every out-of-scope question declined, no second clarifying question), not on the ask scores; TC-12-1 fails and R-15 stays open (EN-48, CHUNKY-239).
