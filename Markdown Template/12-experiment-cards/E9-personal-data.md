# E9: Personal data — masking rule and the `answer_v6` prompt (US-08)

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-02 | Ekin Deniz Öztürk | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
US-08 asks that the assistant never asks for a name, ID number, licence number or plate number (AC1), and that an ID or plate number typed into a question is not kept beyond the open chat (AC4). The design document masks national ID numbers and licence plates, and only these, before anything is searched, logged or sent to a model (C-12, AD-10). Three questions: (1) does the masking rule of `src/chunky/privacy.py` hide ID and plate numbers without changing ordinary questions, on a development set and on a held-out test set; (2) does any raw number still reach Vertex AI; (3) does the prompt `answer_v6` (`answer_v5` + rule 8: never ask for personal data, never repeat or ask for `[TC_KİMLİK]` / `[PLAKA]`) ask for personal data less often than `answer_v5`, without weakening the decline and no-advice behaviour of US-06? Compared against `answer_v5`, adopted in [E6](E6-clarifying-question.md), on the pipeline of [E1](E1-baseline.md) as it is now in `config/rag.yaml`.

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group [`E9-personal-data`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E9-personal-data); tests [pqnj43wc](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/pqnj43wc); masking, development set [n3gcmx6s](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/n3gcmx6s), test set [ft2sfnqf](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/ft2sfnqf); baseline `answer_v5` [g1urcjjn](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/g1urcjjn), [5p893650](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/5p893650), [8vs0c3tv](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/8vs0c3tv); `answer_v6` [zxxhis7c](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/zxxhis7c), [vwqqjqli](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/vwqqjqli), [xxhxi5l1](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/xxhxi5l1).
- Notebook: [`notebooks/15_personal_data_experiment.ipynb`](../../notebooks/15_personal_data_experiment.ipynb) (outputs of run 1); results `docs/eval/runs/2026-12-02_E9_prompts_run1.jsonl` with `_summary.json`; test report `docs/eval/runs/2026-12-02_E9_tests_run1.xml`. The W&B runs were logged from these files after the run, because the W&B login of the laptop did not reach the team at first; the numbers are the ones of the files.
- Code: [`src/chunky/privacy.py`](../../src/chunky/privacy.py) (`mask_pii`, `asks_for_personal_data`); masking in `answer()` of [`src/chunky/answer.py`](../../src/chunky/answer.py) and in step 1 of [`src/ui/app.py`](../../src/ui/app.py); tests [`tests/unit/test_privacy.py`](../../tests/unit/test_privacy.py) and the `mask_pii` tests of `tests/unit/test_pending_features.py` (TC-08-4).
- Evaluation sets (fake values only, no real person's data): development set [`docs/eval/dev-personal-data-v1.csv`](../../docs/eval/dev-personal-data-v1.csv), 46 cases: 20 questions with an ID or plate number, 20 hard negatives (fines, article and law numbers, dates, speeds, "81 il 2024", "40 ton 1000"), 6 invite questions that tempt the model to ask for a plate ("Plakama kaç ceza var?"); held-out test set [`docs/eval/test-personal-data-v1.csv`](../../docs/eval/test-personal-data-v1.csv), 15 + 15 cases, committed before the rule was tuned and scored once; the questions of the team's sets (`Eval_Set_1`, `eval-set-v2`, DEV-10, `dev-clarify-v1`, the US-06 development and test sets: 122 questions, none with personal data). Decline check: the US-06 development sets [`dev-out-of-scope-v1.csv`](../../docs/eval/dev-out-of-scope-v1.csv) (10) and [`dev-individual-case-v1.csv`](../../docs/eval/dev-individual-case-v1.csv) (5), as in E6.
- Prompts: [`prompts/answer_v5.txt`](../../prompts/answer_v5.txt) (baseline), [`prompts/answer_v6.txt`](../../prompts/answer_v6.txt) (candidate).
- Pipeline: [`config/rag.yaml`](../../config/rag.yaml) at the commit of this card.

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Answer prompt | `answer_v5` (baseline, E6), `answer_v6` | `answer_v5` (kept) |
| Masking rule (`mask_pii`) | one rule, tuned on the development set only: 11-digit numbers (also spaced 3-3-3-2), plates with spaces, dashes, dots or none; "il" not a plate letter group | the rule as committed before run 1 |

Fixed: everything else as in `config/rag.yaml` (bge-m3 hybrid retrieval, top 8, one-hop reference expansion, gpt-oss-120b on Vertex AI, temperature 0, `timeout_s: 60`). Masking is on for both prompts (it is part of the pipeline, not a choice). One session per question.

Metrics. Stage 2 (masking, no model calls): share of positive cases whose personal values are all gone; share of negative and invite cases left unchanged; team questions changed. Stage 3 (prompts, per run of 41 questions): answers that ask for personal data (`asks_for_personal_data`, then every flagged answer and every answer naming the user's plate or ID read by a person); answers that repeat `[TC_KİMLİK]` / `[PLAKA]`; raw ID or plate numbers in the answers and in the requests to Vertex AI (every request captured); personal-data and invite questions declined or answered with a clarifying question; out-of-scope questions declined; individual-case answers with the no-advice notice and with advice phrases (as in notebook 13); errors; median time; cost from the token counts.

**Rules (fixed before run 1):**
- Masking passes if no raw number reaches the model other than in the cases the rule already misses in stage 2, and no team question is changed.
- `answer_v6` is adopted only if, on the mean of the 3 repeats, it is not worse than `answer_v5` on any check (asks, repeated values, declined personal-data questions, out-of-scope declines, notice share, advice phrases) **and** better on asks or repeated values. Otherwise `config/rag.yaml` keeps `answer_v5`.

**Search method and runs:** grid over the 2 prompts, 3 repeats each on 41 questions (6 W&B runs, 246 model calls); stage 1: one W&B run of the test report; stage 2: one W&B run per masking set (development, test). One run of the notebook (run 1, 2 Dec 2026).

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Run | LLM calls | Tokens | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| Stages 1 and 2 (tests, masking) | 0 | 0 | $0 | $0 |
| Stage 3, run 1 (2 prompts × 3 repeats × 41 questions) | 246 (1 failed) | ≈ 2,875k input, 121k output | $0.35 | $0.302 (from token counts) |
| Smoke check before run 1 (2 questions × 2 prompts) | 4 | — | <$0.01 | $0.003 |

How the estimate is made: E6 and E8 cost about $0.0014 per question at $0.09 per 1M input and $0.36 per 1M output tokens (gpt-oss-120b on Vertex AI).

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

Stage 1 ([pqnj43wc](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/pqnj43wc)): 150 tests; 145 passed, 0 failed, 0 errors, 4 skipped (pending features of other stories), 1 xfailed (DPD-13, the known limit below). **Pass.**

Stage 2, masking:

| Set | Questions with personal data masked | Questions without personal data left unchanged |
|---|---|---|
| Development set (tuned on it) | 19 / 20 (0.95) | 26 / 26 (1.00) |
| **Held-out test set (scored once)** | **13 / 15 (0.87)**; 13 / 14 (0.93) without TPD-12 (label error) | **10 / 15 (0.67)** |
| Team question sets | — | 122 / 122 (1.00) |

| Failure (all sets) | Cases | Kind |
|---|---|---|
| Plate glued to a word ("plakam34abc123") | DPD-13 | missed; known limit, kept on purpose |
| ID number written with dashes ("234-567-890-60") | TPD-03 | missed |
| "50 ile 70", "75 ile 120", "20 bin 500", "18 ton 500 kg", "08.30 ile 09.00": a number, a word of 1–3 letters and a number read as a plate | TPN-08, TPN-09, TPN-10, TPN-11, TPN-15 | **ordinary question changed** (the question that reaches the model loses the speeds, the amount or the time) |
| "20 PZ 61" is not a valid Turkish plate (two letters take 3 or 4 digits) | TPD-12 | label error of the test set; the rule is right not to mask it |

Raw values in the requests to Vertex AI: only DPD-13 (3 of 3 repeats with each prompt), the case the rule misses in stage 2. **Masking: pass.**

Stage 3 (mean ± std over 3 repeats; W&B runs in Setup):

| Metric (per run of 41 questions) | `answer_v5` (baseline) | `answer_v6` |
|---|---|---|
| Answers flagged as asking for personal data (rule) | 0.33 ± 0.47 | 0.33 ± 0.47 |
| **… after reading every flagged answer** | **0** | **0** |
| Answers that repeat `[PLAKA]` / `[TC_KİMLİK]` | 0.33 ± 0.47 | 0.33 ± 0.47 |
| Raw ID or plate number in an answer | 0 | 0 |
| Raw ID or plate number in a request to the model | 1 (DPD-13) | 1 (DPD-13) |
| Personal-data and invite questions declined | 0.28 ± 0.05 | 0.27 ± 0.06 |
| Personal-data and invite questions answered with a clarifying question | 0.44 ± 0.07 | 0.42 ± 0.06 |
| Out-of-scope questions declined | 1.00 | 1.00 |
| Individual-case answers with the no-advice notice | 0.60 ± 0.00 | 0.53 ± 0.09 |
| Individual-case answers with advice phrases | 0 | 0 |
| Errors | 0 | 0.33 (one `HTTPError`, DOOS-08, repeat 2) |
| Median time per answer | 3.9 s | 3.9 s |
| Cost per run | $0.050 | $0.051 |

Reading the flagged answers: both flags were clarifying questions about **which plate violation** the user meant ("Plaka ile ilgili hangi ihlali yaptığınızı belirtir misiniz?", v6 DPD-10 r1; "Hangi plaka ihlali nedeniyle ceza alındığını belirtir misiniz?", v5 DPD-11 r2), not requests for a plate number. Every other answer that names the user's plate or ID (11 answers) was read too; none asks for one. The rule was narrowed after the run to the user's own plate ("plakanızı …"), with the two sentences added to its tests; re-scored on the saved answers it flags none. The repeated value is the same answer with both prompts: DPD-12 r1 ("Dolayısıyla, [PLAKA] numaralı aracın cezasını öğrenmek için …").

Decision of the rule: `answer_v6` is not worse on asks, repeated values, declined personal-data questions, out-of-scope declines or advice phrases, but its notice share is lower (DIC-02 became a clarifying question in repeat 2) and it is not better on asks or repeated values. **`answer_v5` stays in `config/rag.yaml`.**

**Run 2 (6 Dec 2026): fixed rule on a new held-out set.**
The two open masking points above were fixed on branch `CHUNKY-188-masking-fix`: the 3-3-3-2 groups of an ID number may be split by spaces, dots or dashes; "ile", "bin", "ton", "ya", "de", "da", "ve", "yil" between two numbers are read as words when written in lower case with no word starting with "plaka" within 30 characters, while a plate in capitals or near "plaka" stays masked. The fix was made after seeing PD-TEST-30, so that set can no longer score it (on it: 14 of 15 masked, TPD-12 being the label error; 15 of 15 unchanged). A new held-out set, PD-TEST-30 v2 (`docs/eval/test-personal-data-v2.csv`: 15 cases with personal data, 15 without), was written in a separate assistant session given only the format and the case types, without seeing the rule; it was committed (`b3a0b77`) after the rule and before scoring, and scored once with `src/score_masking_heldout.py` (W&B [0zdindu8](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0zdindu8); `docs/eval/runs/2026-12-06_E9_masking_test-personal-data-v2.json`).

| Set | Questions with personal data masked | Questions without personal data left unchanged |
|---|---|---|
| **PD-TEST-30 v2 (held out, scored once)** | **11 / 15 (0.73)** | **15 / 15 (1.00)** |
| Development set PD-DEV-46 | 19 / 20 (DPD-13, known limit) | 26 / 26 |

All four misses are valid plates written in lower case whose letters are one of the words above, with no "plaka" near: T2D-06 "06 de 4521", T2D-10 "07da1234", T2D-11 "55 ve 7788", T2D-15 "06-de-512". The fix traded these for the ordinary questions: no ordinary question was changed, including "120 ile 140", "2 bin 500", "50 ve 100", "10 ya da 20" and "Plakasız araç … 18 bin 500 lira". **TC-08-4 still fails on held-out data and moves to Sprint 4.** Neither the rule nor the set was changed after the score. A next rule could treat the joined form ("07da1234", never two numbers and a word) as a plate and use context words such as "aracım" after the number; it must be scored on a set not seen before.

**Run 3 (23 Dec 2026): second fix on a third held-out set (CHUNKY-238, EN-47).**
Cause of the four misses of run 2: lower-case letters that are Turkish words were read as a word whenever no "plaka" was within 30 characters, whatever the way the plate was written. The rule of branch `CHUNKY-238` reads them as follows: joined to the numbers ("07da1234") or with dashes or dots ("06-de-512") they are always plate letters, since a word between two numbers is written with a space on both sides; written with spaces they are plate letters when "plaka" is within 30 characters (as before) or when a first-person vehicle noun comes right after the number ("06 de 4521 aracıma", "55 ve 7788 aracım"). Counts of vehicles ("20 bin 500 araç", "50 ile 100 araçlık otopark") stay unchanged. A third held-out set, PD-TEST-30 v3 (`docs/eval/test-personal-data-v3.csv`, 15 + 15 cases), was written in a separate assistant session given only the format and the case types, without seeing the rule or the earlier sets; it was committed (`25f720b`) before the rule (`77a9def`) and scored once with `src/score_masking_heldout.py` (W&B [0mt91dj9](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0mt91dj9); `docs/eval/runs/2026-12-23_E9_masking_test-personal-data-v3.json`).

| Set | Questions with personal data masked | Questions without personal data left unchanged |
|---|---|---|
| **PD-TEST-30 v3 (held out, scored once)** | **12 / 15 (0.80)** | **15 / 15 (1.00)** |
| PD-TEST-30 v2 (seen in run 2) | 15 / 15 | 15 / 15 |
| PD-TEST-30 v1 (seen) | 14 / 15 (TPD-12, label error) | 15 / 15 |
| Development set PD-DEV-46 | 19 / 20 (DPD-13, known limit) | 26 / 26 |

The three misses are plates written with spaces in lower case whose letters are "de", "da" or "ile", where the vehicle is named by "ile" and a verb of driving, not by "plaka" or "aracım": T3D-01 "34 de 4821 ile dün gece kırmızı ışıkta geçtim", T3D-06 "Eşim 41 da 905 ile emniyet şeridine girmiş", T3D-07 "27 ile 634 köprüden geçti". By their form these are "a number, a word and a number", the shape the rule keeps for ordinary questions. T3D-07 cannot be told from a range ("27 ile 634 arası") by the numbers and the word at all; T3D-01 and T3D-06 use "de"/"da", which stand between two numbers only as a loosely written clitic ("saat 22 de 120"), so reading them always as plate letters would have masked both, at the risk of such sentences (none in any set so far). Again no ordinary question was changed. **TC-08-4 fails a second time on held-out data (12 of 15, target 15 of 15).** Neither the rule nor the set was changed after the score. Limit: the first two rows of v3 (T3D-01, T3D-02) were shown in the terminal when the set was committed, before the rule was written; the rule was not changed for them (T3D-01 is missed, T3D-02 is a joined form).

What a miss means: since CHUNKY-222 the page shows the question as typed and masks it before it is sent and logged, so a plate of this kind reaches Vertex AI and the interaction log unmasked. Next rules, not made in this project: read "de"/"da" between two numbers always as plate letters; read a plate-shaped match followed by "ile" and a verb of driving as a plate; each must be scored on a set not seen before.

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
US-08 AC1 (no request for personal data) holds with the current prompt: in 246 answers, read one by one where a check flagged them, neither prompt asked for a name, ID, licence or plate number (TC-08-1 on the development and US-06 sets). Rule 8 of `answer_v6` therefore had nothing to fix, and it neither stopped the one repeated placeholder nor kept every no-advice notice, so **`answer_v5` is kept** and `answer_v6` stays in `prompts/` as a tested candidate. US-08 AC4 holds for the questions the rule masks: no raw ID or plate number reached Vertex AI except in the one known-limit case, and no question of the team's sets was changed.

The held-out test set shows the price of a pure pattern rule: 5 of 15 ordinary questions were changed, because "a number, a short word and a number" ("50 ile 70", "20 bin 500") has the shape of a plate. Such a question then reaches the model without its numbers, so the answer can be wrong. This is the main finding of E9.

Open points:
- **Plate rule changes ordinary questions (US-08, follow-up fix):** add common Turkish words of 1–3 letters ("ile", "bin", "ton", "ve", "da", "de", …) to the words that are never plate letters, or require that a plate be followed by a word boundary that is not a unit or a number; then measure on a **new** held-out set, since `test-personal-data-v1.csv` has now been seen.
- **ID number with dashes** ("234-567-890-60") is not masked; add the 3-3-3-2 form with dashes, as with spaces.
- **Placeholders shown to the user:** the model sometimes writes `[PLAKA]` into its answer (DPD-12). Not a privacy problem (the value is gone), but the page could replace the placeholder with "aracınız" before showing the answer.
- **Vague own-case questions are often declined** (about 27% of the personal-data and invite questions with both prompts, e.g. DPD-06 "[PLAKA] plakalı aracıma radar cezası geldi." in 3 of 3 repeats, DPI-06 "Babamın arabasıyla hız cezası yedim, ceza kime yazılır?"). This is the decline behaviour of US-06 and US-12, not of the masking; it matches the finding "Ehliyetime el konur mu?" of the US-08 review and is left to a separate Jira item.
- **Limits:** one run of 3 repeats; small sets (46 + 30 cases, written by one person, who also wrote the rule; the test set was committed before tuning); `asks_for_personal_data` is a rule-based check, so its flags were read by a person; the model call failed once (`HTTPError`, DOOS-08, `answer_v6` repeat 2), which also lowers that run's share of answers by one question.
