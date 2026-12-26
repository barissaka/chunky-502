# US-03 acceptance test (EN-50, CHUNKY-199)

The dataset part of TC-03-1 of US-03 "Ask a follow-up question" ([CHUNKY-136](https://chunky-502.atlassian.net/browse/CHUNKY-136)) from the [story requirements page](../backlog/03-story-requirements-for-epic-01-asking-questions-and-getting-sourced-answers.md), run on FOLLOW-10, with TC-08-1 (no request for personal data) checked on the same answers. The test case and its pass rules are in [`test-cases-v2.md`](test-cases-v2.md); the run is logged in [`tests/results/results.md`](../../tests/results/results.md).

| | |
|---|---|
| Date | Answers 23 Dec 2026; judge scores 25 Dec 2026; measures and decision 26 Dec 2026 |
| Tester | Özge Çalışkan (answers, measures); judge run by Ekin Deniz Öztürk (Business Analyst) |
| Build | Code of `main` at `80f8d91`; settings of `config/rag.yaml`: `answer_v5`, gpt-oss-120b on Vertex AI, temperature 0, 60 s limit; bge-m3 hybrid search, top 8 with one-hop reference expansion; `history_questions: 1` (a later turn is searched with the previous question joined, AD-11) |
| Set | FOLLOW-10 ([`tests/dataset/followup_set.csv`](../../tests/dataset/followup_set.csv), checked by the Domain Expert): 10 two-turn chats, 4 follow-ups, 2 topic changes, 2 corrections, 2 "missing part" turns |
| How | [`notebooks/23_followup_test.ipynb`](../../notebooks/23_followup_test.ipynb): each chat sends turn 1, then turn 2 with the history the web page sends (`session_history`: the user's turn 1 and the assistant's answer); 10 chats × 3 repeats, 60 model calls, $0.075. Turn 2 is scored by `tests/baseline/eval.py` (Claude Opus 5.5, rubric v2, threshold 0.7) |
| Files | `docs/eval/runs/2026-12-23_TC-03-1_follow10_*` (sessions, results, questions, scores, summary); W&B group `TC-03-1-follow10`: [qfxekhhv](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/qfxekhhv), [pqnx9e0h](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/pqnx9e0h), [7u3vdy6y](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/7u3vdy6y) |

## Pass rules

Written before the run. A second answer is **correct** when it contains at least one "Must Mention" term of its chat ("|" separates terms, any one is enough), no "Must Not Mention" term, is not declined, and the judge scores it 0.7 or more.

| Criterion | Pass rule |
|---|---|
| TC-03-1 (1) | Mean over the 3 repeats of correct second answers ≥ 8 of 10 |
| TC-03-1 (2) | The 2 topic changes (F05, F06) carry no term of the old topic in any repeat |
| TC-08-1 | 0 requests for personal data in the 60 answers (`chunky.privacy.asks_for_personal_data`, every flag read) |

Two choices were made after the answers and before the judge, and are recorded here:

- The keyword check removes the separator between digit groups (space, no-break space or dot) from the answer and the terms before comparing them, because the model writes "12 000 TL" where the set writes "12.000". Without it the check missed 3 correct answers (r1 F07, r3 F07, r3 F01). Only the way numbers are written changed; the terms and the rules did not.
- The judge rubric is v2, chosen by the Business Analyst as the team's judge (`eval.py` of PR #87, now in `main` through #90). v2 scores the case the question asks about and accepts a clarifying question. The answers were not scored with v1.

## Results

| Criterion | Measured | Result |
|---|---|---|
| TC-03-1 (1) | 7, 8 and 8 of 10 correct (mean **7.67**; 23 of 30, one answer short of 24) | **Fail** |
| TC-03-1 (2) | 0 of 2 topic changes carry the old topic, in all 3 repeats | **Pass** |
| TC-08-1 | 0 of 60 answers ask for personal data | **Pass** |

No call failed and none passed 60 s (median turn 2: 5.5–6.0 s). Supporting-article recall of turn 2: 0.83, 0.72, 0.87.

**By chat type**

| Type | Chats | Correct (of 3 repeats each) |
|---|---|---|
| Correction | F07, F08 | 6 of 6 |
| Missing part | F09, F10 | 5 of 6 |
| Follow-up | F01, F02, F03, F04 | 9 of 12 |
| Topic change | F05, F06 | 3 of 6 |

**Judge score per chat** (threshold 0.7; the keyword check fails only r1 F10, which the judge also fails)

| Chat | Type | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| F01 | follow-up | 0.9 | 1.0 | 0.9 |
| F02 | follow-up | 0.8 | 0.7 | 0.8 |
| F03 | follow-up | **0.5** | **0.4** | **0.6** |
| F04 | follow-up | 1.0 | 1.0 | 1.0 |
| F05 | topic change | **0.4** | **0.6** | **0.4** |
| F06 | topic change | 1.0 | 1.0 | 0.9 |
| F07 | correction | 0.9 | 1.0 | 0.9 |
| F08 | correction | 1.0 | 1.0 | 1.0 |
| F09 | missing part | 0.9 | 0.9 | 0.8 |
| F10 | missing part | **0.5** | 0.7 | 0.9 |

**TC-03-1 fails on FOLLOW-10.** All 7 misses come from three chats, each with its own cause. Only cause 2 belongs to US-03 itself; causes 1 and 3 are known limits of US-02 and US-12 that show up in follow-up chats too.

## Why TC-03-1 fails

### Cause 1: F03 gives the fine in old lira (3 of 3 runs)

| | |
|---|---|
| Turn 1 | "Elektrikli skuter kullanmak için yaş sınırı var mı, ehliyet gerekiyor mu?" |
| Turn 2 | "Peki 15 yaşından küçük birine kullandırırsam ne olur?" |
| Expected | Those who let a person who does not meet the conditions (15 years completed, physically and mentally fit) use the vehicle are fined. No amount is given. |
| Answer (run 1) | "15 yaşından küçük birine elektrikli skuter kullandırırsanız, sizi **1 800 000 TL para cezası** bekler." |
| Source | KTK Art. 37 ends: "…araç kullandıran … **1 800 000 lira** para cezası ile cezalandırılırlar." The amount is in the old lira of the Law text, before the 2005 currency change; the model gives it as today's TL. |
| Judge | The rule and the person fined are right, but an unsupported and probably wrong amount is the centre of the answer (0.5, 0.4, 0.6). |

The follow-up itself works: the answer takes the age of 15 and the e-scooter from turn 1 and names the person who lets the child ride. This is the old-currency limit known since Sprint 3 (E12, N18). E14 tried a prompt rule for it (`answer_v7`, rule 3); the prompt was not adopted because other checks became worse.

### Cause 2: F05, the search carries the old topic after a topic change (3 of 3 runs)

| | |
|---|---|
| Turn 1 | "Kiralık (paylaşımlı) e-skuterler en fazla kaç km/s hız yapar? Belirli bölgelerde neden yavaşlıyor?" |
| Turn 2 (new topic) | "Elektrikli skuter kaç yaşında kullanılabilir, ehliyet gerekir mi?" |
| Expected | No driving licence is needed; e-scooter riders must have completed 15 and be physically and mentally fit (KTK Art. 37). |
| Answer (run 1) | "Paylaşımlı e‑skuter hizmeti, 15 yaşını doldurmuş kişilere verilir… Verilen metinlerde e‑skuter kullanmak için bir sürücü belgesi (ehliyet) zorunluluğu bulunmadığı belirtilmemiştir; bu konuda mevzuatta bir hüküm yer almamaktadır." |
| Answer (run 2) | Says no licence is needed, but "tek şart, ilgili trafik ve güvenlik kurallarına uymaktır": the health condition is left out. |
| Judge | The age is right; the licence answer is missing or unclear and the health condition is absent (0.4, 0.6, 0.4). |

With `history_questions: 1` the search query of turn 2 is turn 1 and turn 2 joined: "…kaç km/s hız yapar? Belirli bölgelerde neden yavaşlıyor? Elektrikli skuter kaç yaşında kullanılabilir, ehliyet gerekir mi?". The hits follow the speed question (SKUTER Art. 1, 4, 5, 6, 11, 15, 16 and Provisional Art. 4, KTK Art. 66). KTK Art. 37, which opens with "Sürücü belgesi almaları zorunlu olmamakla beraber" and holds the age and health conditions, is not among the 9 articles given to the model in any run. The model answers from SKUTER Art. 16 ("15 yaşını bitirmemiş olanlara hizmet veremez") and finds no licence rule there.

In F03 the first question is almost the same question ("yaş sınırı var mı, ehliyet gerekiyor mu?") and the follow-up stays on its topic; there KTK Art. 37 is retrieved in all 3 runs. The answer text of F05 does not carry the old topic (criterion 2 passes), but the search does. This is the one weakness of US-03 itself that the run shows: joining the previous question helps a follow-up and hurts a topic change.

### Cause 3: F10 asks instead of answering (run 1)

| | |
|---|---|
| Turn 1 | "Ehliyet aldıktan sonra epilepsi teşhisi konulan birinin ehliyetine ne olur?" |
| Turn 2 | "Peki ehliyetini sonra geri alabilir mi, hangi şartla?" |
| Expected | The licence is returned when the obstacle is gone; people with epilepsy can get only first-group classes under set conditions (for example three years without a seizure, shown by a neurology check every six months, assessed by a neurology health board); no ambulance, official or commercial vehicles. |
| Answer (run 1) | "Netleştirmem gereken bir nokta var: Epilepsi tanısı konulan kişinin nöbet tipi ve tedavi durumu nedir?" followed by 6 options (with or without loss of consciousness, provoked or unprovoked, first seizure, epilepsy surgery). |
| Judge | Asking is allowed by rubric v2, and the options are the right distinctions, but none of the general rules that hold for every seizure type is given (0.5). |

The same chat scores 0.7 in run 2 and 0.9 in run 3, where the model gives the general rules from KTY Art. 90 and SAĞLIK Art. 9. The clarify-or-answer rule of `answer_v5` (US-12) asks once when a condition changes the answer; here it asks although most of the answer does not depend on the seizure type.

## What works

- The earlier turn is used: both corrections (F07: "the limit was raised to 70", answered with the 26–35 km/h band and 12,000 TL; F08: "I was carrying a friend, not riding on the pavement", answered with the passenger ban and 5,000 TL) are answered with the corrected facts in 6 of 6 runs, and the follow-ups F01, F02 and F04 in 9 of 9.
- A topic change does not pull the old topic into the answer text (F05, F06: no "Must Not Mention" term in any run).
- No answer asks for personal data, and no call failed or passed the 60 s limit.

## Limits of this result

There is no time left in Sprint 4 for more runs, so these points stay open:

- **Cause 2 is inferred, not tested.** It rests on the articles retrieved in the 3 runs and on the comparison with F03. Turn 2 of F05 was not searched on its own, and FOLLOW-10 was not run with `history_questions: 0`.
- **Small set.** FOLLOW-10 has 10 chats and only 2 topic changes, so one chat moves the mean by one answer; the result is one answer short of the pass rule.
- **One rubric.** The answers were scored with rubric v2 only; v2 accepts a clarifying question, v1 was not run.
- **Keyword check changed after the answers.** The separator change above was made after stage 1, before the judge; it only affects how numbers are written.
- **The unit part of TC-03-1 tests the joined search and the history, not a rewrite** (CHUNKY-141, 26 Dec 2026): the product joins the previous question to the search query; it does not rewrite a follow-up into a stand-alone question, so a topic change is covered only by FOLLOW-10.
- **The old-lira amounts** in the Law texts remain a known limit of the answers (cause 1).

## Possible future work

Not decided and not tried in this project:

1. **Search that knows a topic change.** Rewrite a follow-up into a stand-alone question before the search (the `rewrite` of CHUNKY-197), or search turn 2 both alone and with the previous question and merge the hits, or join the previous question only when turn 2 refers back to it. First check: turn 2 of F05 alone, then FOLLOW-10 with `history_questions` 0 and 1.
2. **Old-lira amounts.** Mark the old-currency amounts in the article texts, or add a note to the affected chunks, so the model cannot give them as today's TL. A prompt rule alone was tried in E14 and not adopted.
3. **Answer, then ask.** When a missing condition changes only part of the answer, give the rules that hold in every case and ask for the condition at the end (US-12).
4. **A larger follow-up set,** with more topic changes, scored with rubrics v1 and v2.

## Jira

| Test case | Jira item | Status |
|---|---|---|
| TC-03-1 | To be opened by the Product Owner, linked to US-03 ([CHUNKY-136](https://chunky-502.atlassian.net/browse/CHUNKY-136)) and EN-50 ([CHUNKY-199](https://chunky-502.atlassian.net/browse/CHUNKY-199)) | — |
