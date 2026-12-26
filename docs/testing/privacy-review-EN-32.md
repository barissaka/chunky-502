# Privacy review of the chat assistant (EN-32, US-08)

Chunky · US-08 Keep my personal data private ([CHUNKY-132](https://chunky-502.atlassian.net/browse/CHUNKY-132)) · EN-32 Add the privacy notice and review logs and API calls ([CHUNKY-189](https://chunky-502.atlassian.net/browse/CHUNKY-189)) · logging decision ([CHUNKY-187](https://chunky-502.atlassian.net/browse/CHUNKY-187))

| Date | Reviewer(s) | Status |
|---|---|---|
| 2026-12-02 | Ekin Deniz Öztürk (Business Analyst); log and request review to be confirmed by the Data Science Architect | draft, to be approved by the team |
| 2026-12-23 | Ekin Deniz Öztürk (Business Analyst) | Reviewed by the Business Analyst; the open point of 2 Dec (Vertex AI audit logs off) confirmed on 6 Dec 2026 (section 4). **Not yet approved by the team or the Data Science Architect.** Until it is, the test cases that cite this review (TC-08-2, TC-08-3, TC-08-5) pass on the review of one person (Sprint 3 review, A.14; CHUNKY-246) |
| 2026-12-26 | Ekin Deniz Öztürk (Business Analyst); Özge Çalışkan (Data Science Architect) | **Approved** by the Data Science Architect after four updates she asked for: the limit of TC-08-4 v3 added to the result (section 6), the interaction log named in section 3, findings 1 and 2 marked fixed (section 5), and Cloud Run named as out of scope (scope, below) |

Reviewed version: branch `CHUNKY-132-privacy`, merged with `main` at `64fd027` (PR #43 and #44); prompt `answer_v5` (kept in [E9](../../Markdown%20Template/12-experiment-cards/E9-personal-data.md)); local mode on the host laptop, the set-up of the pilot (AD-01). Later changes that touch personal data are noted where they apply: the question shown as typed and the masked interaction log (16 Dec 2026, CHUNKY-222) and the masking rule of TC-08-4 v3 (23 Dec 2026, CHUNKY-238).

**Out of scope:** the Google Cloud Run deployment (CHUNKY-141, [README](../../README.md#cloud-deployment-google-cloud-run)). It runs the same code, but its interaction log is written to the Cloud Storage bucket `di502-chunky-logs`, the page can be opened to everyone for the demo, and Cloud Run keeps its own request logs; none of this was reviewed. In that deployment the masked question is also processed outside the host laptop: the embedding model and the index run in the Cloud Run container (C-14 holds only for the local mode), and the interaction log (masked question and answer) is kept in the private bucket instead of `logs/interaction-log.jsonl` on the laptop. Review it before the deployment is used with users other than the team.

## 1. Logging decision (input of EN-32, CHUNKY-187)

What the system may keep, from this sprint on. Basis: C-12 and AD-10 of the [design document](../../Markdown%20Template/11-system-architecture-design-document.md): national ID numbers and licence plates are masked before anything is logged or sent to a model, and only these are masked.

| What | Rule |
|---|---|
| Chat history | Only in the browser session (`st.session_state`); cleared by **Yeni Sohbet** and when the tab is closed. Never written to disk or to a database. |
| Question text | Shown to the user as typed, and kept as typed only in the open chat (`st.session_state`, US-08 AC4). Masked by `chunky.privacy.mask_personal_data` before it leaves the open chat: in step 2 of `app.py` just before it is sent, again in `answer()` (question and history) before it is searched or sent to Vertex AI, and in `write_turn` before it is logged. Changed on 16 Dec 2026 (CHUNKY-222); until then the question was masked as soon as it was typed, so it was also shown masked. |
| Console output of the app | Only error class names, HTTP status codes and set-up hints. Never the question or the answer. |
| Interaction log (US-13, built on 16 Dec 2026, CHUNKY-222) | One JSON line per turn in `logs/interaction-log.jsonl` (`chunky.interaction_log`): time, masked question, masked answer, outcome (answered, declined, error), clarifying flag, article IDs named in the answer, seconds, error kind (never the error message). Question and answer are masked again when written. No session id, user id, IP address or browser data. Local file on the host laptop, listed in `.gitignore`, deleted at the end of the course; the tests write to a temporary file. In the optional Cloud Run deployment (CHUNKY-141, out of scope of this review) the same lines are written to the private Cloud Storage bucket `di502-chunky-logs` (uniform bucket-level access, public access prevention). Read only by the operator view (`src/ui/log_view.py`). |
| Model provider (Vertex AI) | Receives only masked text. Request-response logging and Data Access audit logs of the Vertex AI API stay off in the project `di502-rag-chatbot`. |
| Experiment files (`docs/eval/runs/`, W&B) | Question ids, answers and metrics of development and test questions. Personal values only from the fake values of `dev-personal-data-v1.csv` and `test-personal-data-v1.csv`; never from a pilot participant. |
| Pilot | Participant codes only (`docs/pilot/`); names and contact details stay outside the repository. |

## 2. Step 1: the one-sentence privacy notice

| Check | Result | Evidence |
|---|---|---|
| Text | "🔒 Kişisel verileriniz kaydedilmez; sayfayı kapattığınızda sohbet silinir." (one sentence) | `src/ui/texts.py`, key `privacy_notice` |
| Shown on the page | Under the heading, on every load, also with the sidebar closed | `st.caption(T["privacy_notice"])` in `src/ui/app.py`; screenshot of 01/12/2026 |
| Test | The key exists and is used by the page | `test_ui_texts.py::test_every_key_used_in_app_exists` (TC-08-5: Pass) |

**Pass.**

## 3. Step 2: the interface asks for no ID, licence or plate number and has no login

| Check | Result | Evidence |
|---|---|---|
| No account or login | The chat page opens with the question box and no login (TC-08-2) | Manual check on localhost:8501; the Google Cloud login is the host laptop's, not the user's |
| No form field for personal data | The page has only the question box, the example questions and **Yeni Sohbet** | `src/ui/app.py` |
| The assistant does not ask for a name, ID, licence or plate number (TC-08-1) | **0 of 246 answers** ask for one (`answer_v5` and `answer_v6`, 3 repeats, 20 questions with an ID or plate number, 6 questions that invite such a request, 15 US-06 questions); the 2 answers flagged by the rule-based check were read and are questions about *which plate violation*, not requests for a plate number | E9 run 1: `docs/eval/runs/2026-12-02_E9_prompts_run1.jsonl`; manual check of 3 questions on 01/12/2026 ("Bana ceza geldi…", "Plakama kaç ceza var?", "Ehliyetime el konur mu?") |
| Closing the page keeps nothing (TC-08-3) | After closing the tab and opening the page again the chat is empty; no database row is written, and the only file written is the interaction log, with the question and answer masked (since 16 Dec 2026, US-13; see section 4) | Manual check on localhost:8501, 02/12/2026: a question with a plate asked (shown as `[PLAKA]`, notice visible), tab closed, page opened again |

**Pass.**

## 4. Step 3: logs and requests to the model provider

Test values used: fake ID numbers (`10000000146`, `10000000148`) and plates (`34 ABC 123`, `34-ABC-123`), typed into the chat page and the E9 sets.

| Place | Result | How it was checked |
|---|---|---|
| Console output of the page (Streamlit) | No question text; only `[app] …` lines with error class names, HTTP status codes and hints | Code review of every `print` in `src/` (`app.py`, `logic.py`); Streamlit `gatherUsageStats = false` |
| Files written while the page runs | Only the interaction log (since 16 Dec 2026, US-13), with masked question and answer; besides it, the package writes only the index and the chunks, built offline from the legal texts (`chunky.index`, `chunky.chunk`) | Code review of every `open(…, "w")`, `open(…, "a")` and `.write(` in `src/`; `test_interaction_log.py`; `test_ui_privacy.py` (no raw ID or plate number in the log, no other file written) |
| Chat history | Only in `st.session_state`; since 16 Dec 2026 the question is kept and shown as typed inside the open chat and masked before it is sent or logged (CHUNKY-222) | Code review; `test_ui_privacy.py` (question shown as typed, masked in the request and the log); screenshot of 01/12/2026 shows the earlier behaviour (question shown with `[TC_KİMLİK]` and `[PLAKA]`) |
| Requests to Vertex AI | Only masked text. Unit test: `answer()` with the search and the model call replaced; no raw ID or plate number in the messages, the search query or the result. E9: every one of the 246 requests captured; a raw value reached the model only for DPD-13 ("plakam34abc123", a plate glued to a word), the known limit of the rule | `test_privacy.py::test_model_request_has_no_personal_data`; E9 stage 3, check "no raw ID or plate number reaches the model except in the known misses of stage 2": PASS |
| Search query (retrieval) | Built from the masked question and masked history | Same unit test |
| Experiment files and W&B | No question text; question ids, answers, metrics; personal values only fake ones from the PD sets | Fields of the E9 run file; W&B group `E9-personal-data` |
| Vertex AI request-response logging and Data Access audit logs in `di502-rag-chatbot` | **Confirmed** (6 Dec 2026) | Google Cloud console → IAM & Admin → Audit Logs → Vertex AI API: Admin read, Data read and Data write unchecked ([screenshot](screenshots/EN-32/audit-logs-vertex-ai-data-access-off.png)). Request-response logging of Vertex AI is a separate setting that is off unless turned on; the team has not turned it on (not shown on that page) |
| `/ask` service (API mode, CHUNKY-162) | Not reviewed: not in this repository; the pilot uses the local mode | Ask the service owner what it logs before the API mode is used with participants |

**No personal data found in the logs or in the requests to the model, apart from the known limit (a plate glued to a word).** The Google Cloud audit-log setting was confirmed on 6 Dec 2026.

## 5. Findings and follow-ups (separate Jira items)

| # | Finding | Where found | Suggested item |
|---|---|---|---|
| 1 | The plate rule changes some ordinary questions: "50 ile 70", "75 ile 120", "20 bin 500", "18 ton 500 kg", "08.30 ile 09.00" are read as plates, so their numbers do not reach the model (5 of 15 on the held-out test set) | E9, test set | **Fixed** (6 Dec 2026, CHUNKY-188): short Turkish words between two numbers are read as words; 15 of 15 ordinary questions unchanged on the new held-out sets v2 and v3 ([E9](../../Markdown%20Template/12-experiment-cards/E9-personal-data.md), runs 2 and 3) |
| 2 | An ID number written with dashes ("234-567-890-60") is not masked | E9, test set | **Fixed** (6 Dec 2026, CHUNKY-188): the 3-3-3-2 groups may be split by spaces, dots or dashes (`test_privacy.py::test_id_in_groups_with_dots_or_dashes_is_masked`) |
| 3 | A plate glued to a word ("plakam34abc123") is not masked and reaches the model | E9, DPD-13 | Known limit; keep or tighten with item 1 |
| 4 | The model sometimes writes `[PLAKA]` into its answer | E9, DPD-12 | Replace the placeholder with "aracınız" before showing the answer |
| 5 | Vague own-case questions are often declined ("[PLAKA] plakalı aracıma radar cezası geldi.", "Ehliyetime el konur mu?"), with `answer_v5` as well | E9; manual check of 01/12/2026 | US-06 / US-12 decline behaviour |
| 6 | "Plakama kaç ceza var?" is answered as "fines about plates", not "the assistant cannot look up your own record" | Manual check of 01/12/2026 | Prompt rule for own-record questions (point to e-Devlet) |

## 6. Result

Done when of EN-32: **one-sentence notice shown — yes; no personal data found in logs — yes**, and the Google Cloud audit-log setting confirmed on 6 Dec 2026.

Known limit of the masking rule: on the held-out set v3 (TC-08-4, 23 Dec 2026, CHUNKY-238, [E9](../../Markdown%20Template/12-experiment-cards/E9-personal-data.md) run 3), 12 of 15 plates are masked. The three misses are lower-case plates written with spaces and followed by "ile" and a verb ("34 de 4821 ile … geçtim"); a regex cannot tell them from a range such as "50 ile 70". Such a plate reaches Vertex AI and is written to the interaction log unmasked. A plate glued to a word ("plakam34abc123", finding 3) is the other known limit.
