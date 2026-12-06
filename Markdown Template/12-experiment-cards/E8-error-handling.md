# E8: Error handling and model time limit of the chat page (US-07)

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-02 | Zehranur Aymaz Kutluyer | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
US-07 asks the chat page to show a Turkish message that says what happened and what to do when something fails (AC1, AC3, AC4), and a delay notice with "Tekrar dene" when an answer takes longer than 60 s (AC2). The page stops waiting when the model call raises `Timeout`: after `generation.timeout_s` seconds, tried `generation.attempts` times (`call_llm`, CHUNKY-185 and CHUNKY-191). Two questions: (1) do the US-07 tests pass on the merged code; (2) which time-limit setting answers the most turns within 60 s with the fewest delay notices? Compared against the behaviour before US-07 (180 s, one attempt) on the pipeline of [E1](E1-baseline.md) as it is now in `config/rag.yaml`. Run 2 checks the chosen setting once more on the test set Eval Set 2, without choosing anything on it.

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group [`E8-error-handling`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E8-error-handling); tests [aivnr90v](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/aivnr90v); baseline 180 s × 1 [ok4u1cqf](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/ok4u1cqf), [47l6vehd](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/47l6vehd), [tdohmqzi](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/tdohmqzi).
- Notebook: [`notebooks/14_error_handling_experiment.ipynb`](../../notebooks/14_error_handling_experiment.ipynb) (outputs of run 2; run 1 had the same code with the parameters noted in its first cell); results `docs/eval/runs/2026-12-02_E8_timeout_run1.jsonl` and `2026-12-05_E8_timeout_run2.jsonl`, each with `_summary.json`; test reports `docs/eval/runs/2026-12-02_E8_tests_run1.xml` and `2026-12-05_E8_tests_run2.xml`.
- Run 2 W&B: in group [`E8-error-handling`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E8-error-handling), runs `E8-run2-tests` (test report) and `E8-run2-t60-a1-r1`, `E8-run2-t60-a1-r2`, `E8-run2-t60-a1-r3` (the three repeats).
- Code: [`src/ui/logic.py`](../../src/ui/logic.py), [`src/ui/app.py`](../../src/ui/app.py), [`src/ui/texts.py`](../../src/ui/texts.py), `call_llm` in [`src/chunky/answer.py`](../../src/chunky/answer.py); tests `tests/unit/test_ui_texts.py`, `tests/unit/test_pending_features.py`, `tests/unit/test_answer.py`, `tests/integration/test_ui_api_mode.py` (TC-07-1 to TC-07-4).
- Evaluation sets: run 1 [`docs/eval/dev-clarify-v1.csv`](../../docs/eval/dev-clarify-v1.csv) (12 development cases of E6; 3 have a scripted reply for a second turn); run 2 [`docs/eval/eval-set-v2.csv`](../../docs/eval/eval-set-v2.csv) (Eval Set 2 v2.1, the test set: S02–S30 kept from v1.5, N01–N22 and K11–K20; one turn per question, no scripted replies). Used for response time and error handling only.
- Prompt: [`prompts/answer_v5.txt`](../../prompts/answer_v5.txt); pipeline: [`config/rag.yaml`](../../config/rag.yaml) at the commit of this card.

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| `generation.timeout_s` × `generation.attempts` | 180 × 1 (baseline, before US-07), 60 × 1 (US-07), 25 × 2 (CHUNKY-191 run 2) | 60 × 1 (kept) |

Run 2 (verification, test set): 60 × 1 only; no setting is chosen on the test set, because test questions are not used for tuning (QA data report D43; design document, development and test sets).

Fixed: everything else as in `config/rag.yaml` (bge-m3 hybrid retrieval, top 8, one-hop reference expansion, `answer_v5`, gpt-oss-120b on Vertex AI, temperature 0). One session per case, as on the chat page: when the first reply is a clarifying question and the case has a scripted reply, the reply is sent as the second turn with the first turn as history.

Metrics, per run and counted per turn: share of turns answered within 60 s; share ending with the delay notice (`Timeout` after the last attempt); share with any other error (class name only, US-08); share answered after a retry; median, p95 and maximum time per turn (retrieval + model); cost from the token counts. Stage 1: test counts per status from the pytest report.

**Rules (fixed before run 1):**
- A setting can be adopted only if its worst case fits the limit: `timeout_s × attempts ≤ 60`. 180 × 1 is the reference only.
- Among those, the highest mean share of turns within 60 s over 3 repeats is kept in `config/rag.yaml`; if two differ by less than 0.03, the one with fewer delay notices.
- Stage 1 passes only if no US-07 test fails or errors.

**Search method and runs:** grid over the 3 settings, 3 repeats each on the 12 cases (one W&B run per repeat, 9 runs, 135 turns in all); stage 1: one W&B run of the test report. Run 1 (2 Dec 2026) on the development set. Run 2 (5 Dec 2026) on Eval Set 2: 60 × 1 only, 3 repeats of the 40 questions (3 W&B runs, 120 turns) and one W&B run of the test report.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Run | LLM calls | Tokens | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| Stage 1 (tests) | 0 | 0 | $0 | $0 |
| Stage 2, run 1 (3 settings × 3 repeats × 12 cases) | 135 turns | ≈ 1,440k input, 78k output | $0.16 | $0.158 (from token counts) |
| Stage 1, run 2 (tests) | 0 | 0 | $0 | $0 |
| Stage 2, run 2 (60 × 1, 3 repeats × 40 questions of Eval Set 2) | 120 turns | — | $0.15 | $0.166 (from token counts) |

How the estimate is made: E6 cost $0.015–0.018 per run of 12 cases at $0.09 per 1M input and $0.36 per 1M output tokens (gpt-oss-120b on Vertex AI). Turns that end with an error or a timeout return no token counts and are not in the cost.

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

Stage 1 ([aivnr90v](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/aivnr90v)): 133 tests; 107 passed, 0 failed, 0 errors, 24 skipped (live and data tests, and pending features of other stories), 2 xfailed (open findings of other stories). **Pass.**

Stage 2 (mean ± std over 3 repeats; W&B: 60 × 1 [q3cv5e55](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/q3cv5e55), [3rowe6d2](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/3rowe6d2), [9qpsdovz](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/9qpsdovz); 25 × 2 [mv8ke7rs](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/mv8ke7rs), [w03jdt92](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/w03jdt92), [jo6ytinh](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/jo6ytinh); 180 × 1 in Setup):

| Metric | 180 × 1 (baseline) | 60 × 1 (US-07) | 25 × 2 |
|---|---|---|---|
| Turns answered within 60 s | 0.952 ± 0.067 | **1.000 ± 0.000** | **1.000 ± 0.000** |
| Turns with the delay notice | 0 | 0 | 0 |
| Turns with another error | 0.048 ± 0.067 | 0 | 0 |
| Turns answered after a retry | 0 | 0 | 0 |
| Answers over 60 s | 0 | 0 | 0 |
| Median time per turn | 6.2 ± 0.0 s | **6.1 ± 0.1 s** | 6.5 ± 0.2 s |
| p95 time per turn | 7.8 ± 0.1 s | 7.8 ± 0.3 s | 7.8 ± 0.0 s |
| Maximum time per turn | 10.3 ± 3.1 s | **9.5 ± 0.7 s** | 25.2 ± 15.9 s |
| Cost per run | $0.017 | $0.017 | $0.018 |

Decision of the rule: 60 × 1 and 25 × 2 both fit the limit and both answered every turn within 60 s with no delay notice; 60 × 1 is the first of the two and is the setting already in `config/rag.yaml`. **No change.**

| Failure cause (all runs) | Turns | Setting and repeat |
|---|---|---|
| `TransportError` before the model call (Google login token could not be refreshed: network) | 2 (DCL-03, DCL-04, first turns) | 180 × 1, repeat 1 |
| Stalled model call (no reply within `timeout_s`) | 0 | — |
| Slow reply not cut at `timeout_s` (46.3 s with a 25 s limit, one attempt) | 1 (DCL-03, first turn) | 25 × 2, repeat 3 |

**Run 2: Eval Set 2 (test set, verification only)**

Stage 1 (W&B run `E8-run2-tests` in group [`E8-error-handling`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E8-error-handling)), on the code of `main` at `b670310`: 131 tests; 126 passed, 0 failed, 0 errors, 4 skipped (pending features of US-03), 1 xfailed (CHUNKY-205). **Pass.**

Stage 2, 60 × 1 (mean ± std over 3 repeats of the 40 questions; prompt `answer_v5`):

| Metric | Value |
|---|---|
| Turns answered within 60 s | 0.983 ± 0.024 (38 / 40, 40 / 40, 40 / 40) |
| Turns with the delay notice | 0 |
| Turns with another error | 0.017 ± 0.024 (2 turns in repeat 1: S10, S24) |
| Turns answered after a retry | 0 |
| Answers over 60 s | 0 |
| Median time per turn | 6.9 ± 0.2 s |
| p95 time per turn | 9.7 ± 0.6 s |
| Maximum time per turn | 11.2 ± 1.1 s |
| Cost per run of 40 questions | $0.055 |

| Failure cause (run 2) | Turns | Repeat |
|---|---|---|
| `HTTPError` from the model service after 4–5 s (status code not recorded; the notebook keeps only the error class) | 2 (S10, S24) | 1 |
| Stalled model call or slow reply | 0 | — |

The times agree with the product check of 5 Dec 2026 on Eval Set 1 ([E11](E11-response-time.md), open points: 40 of 40 within 60 s, median 6.2 s, longest 9.6 s). Out-of-scope questions (K11–K20) took 4.5–6.2 s apart from K16 (9.3 and 9.8 s), in-scope questions 5.4–12.4 s.

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
The US-07 tests pass on the merged code. In 135 turns no model call stalled past its limit in the way CHUNKY-191 measured: p95 was under 8 s in every setting and the slowest answer took 46.3 s (see the open point on the total time), so the three settings could not be told apart on the delay notice, which never appeared. CHUNKY-191 measured about 3 stalled calls in 100; at that rate about 4 were expected here, so 0 is within chance and the comparison of the settings rests on weak evidence. **Decision: keep `timeout_s: 60`, `attempts: 1`** (no change to `config/rag.yaml`); 25 × 2 is not adopted because it was not better here and doubles the calls of a stalled turn.

Run 2 confirms the decision on the test set: with 60 × 1 every answer that came arrived within 12.4 s, no turn needed the delay notice, and no model call stalled in 120 turns. The two failed turns were errors returned by the model service, not delays; on the chat page they show `err_model_unavailable` (HTTP 429 or 5xx) or `err_permission` (401/403/404), with the question kept (US-07 AC1, AC3). No setting was chosen on the test set.

Open points:
- **Status code of failed calls:** run 2 cannot tell whether S10 and S24 got HTTP 429 (quota) or a 5xx. Record the status code (it holds no personal data) in the run file next time. The Google login used for the runs has no quota project ("end user credentials ... without a quota project" warning on every call); setting it (`gcloud auth application-default set-quota-project di502-rag-chatbot`) removes the warning and may avoid quota errors.
- **`TransportError` is shown as an unexpected error (US-07, follow-up fix):** `google.auth.exceptions.TransportError` is raised when the login token cannot be refreshed because of the network. `logic.local_error` does not know it, so the page shows `err_generic` and no "Tekrar dene". It should map to `err_model_unavailable` (network); add the case to `test_local_error_maps_each_failure_to_its_message`.
- **The time limit is not a limit on the total time (US-07 AC2, US-11):** in 25 × 2 repeat 3, DCL-03 (first turn) took 46.3 s with one attempt (`llm_attempts = 1`): the 25 s limit was passed without a timeout and without a retry. `requests` applies `timeout` to the wait for each piece of the reply, not to the whole request, so a reply that starts in time and then arrives slowly is not cut at `timeout_s`. The run file records retrieval and model time together, but retrieval takes about 1 s, so the delay was almost certainly in the model call. Consequence: `timeout_s: 60` does not guarantee that the delay notice appears at 60 s for every turn. A total deadline is needed, for example by running the model call in a worker thread and waiting at most 60 s for it in `call_llm` or on the page; to agree with the owner of US-11 and add a test that a reply arriving slowly is cut at the limit.
- **Limits:** 12 development cases, one run of 3 repeats, no stalled call observed; the delay notice itself is covered by the tests (TC-07-2), not by this measurement. The run was made on the day of a network outage on the laptop; the two `TransportError` turns may come from it.
