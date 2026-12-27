# E17: Pilot test with 13 participants (D10): time to a correct answer and post-test survey

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-27 | Ekin Deniz Öztürk (sessions: Ekin Deniz Öztürk, Özge Çalışkan, Zehranur Aymaz Kutluyer, Barış Saka) | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
Do drivers reach a correct answer faster with Chunky than with the official texts and a web search, and would they use it again? This card is the pilot test report (D10, EN-12, [CHUNKY-140](https://chunky-502.atlassian.net/browse/CHUNKY-140)). It holds the measurements of Objectives 1 and 3 of the [executive summary](../03-project-canvas/01-project-executive-summary.md) and the survey counts of the business outcomes, set against the default-state test without the assistant ([D3](../../docs/eval/default_state_report.md): median 77 s to a correct answer, 22 of 36 attempts correct).

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- Protocol and survey: [`docs/pilot/pilot-protocol.md`](../../docs/pilot/pilot-protocol.md), [`docs/pilot/pilot-survey.md`](../../docs/pilot/pilot-survey.md) (each survey question cites its source, D10 criterion 6).
- Participants and sessions: [`docs/pilot/participants.md`](../../docs/pilot/participants.md). Raw data, by participant code only: [`docs/pilot/results/pilot-attempts.csv`](../../docs/pilot/results/pilot-attempts.csv) (39 attempts) and [`docs/pilot/results/pilot-survey.csv`](../../docs/pilot/results/pilot-survey.csv) (13 surveys).
- Questions: the questions of D3, from Eval Set 1 ([`docs/eval/Eval_Set_1.csv`](../../docs/eval/Eval_Set_1.csv)), with its answer key; 24 different questions, 10 of them in DEV-10, the set the prompt was tuned on.
- System: the chat page in local mode on `main` of 26/12/2026 (the commits of that day change no answer code, so the system is the one of [E16](E16-final-evaluation.md): `config/rag.yaml`, `answer_v5`, gpt-oss-120b on Vertex AI). Commit recorded for P01–P03 only (`8357388`); not recorded for the other sessions. W&B: the pilot has no run of its own, because the times and survey answers were taken by hand (raw data above); the system it measures is the final pipeline of E16, W&B run [kwycgtk7](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/kwycgtk7), whose RAG baseline [E1](E1-baseline.md) was rerun in E16 as [27iy9fi4](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/27iy9fi4).

**Design:**

| Parameter | Values or range tested | Best value |
|---|---|---|
| Participants | 13 licensed drivers (10 planned and 2 in reserve, R-03), none of them in D3; 3 or 4 per moderator | — |
| Task | 3 questions each, timed from turning the card to the answer stated with its article (at most 600 s); then the survey | — |

Deviations from the protocol: sessions on 26/12/2026, four days after the due date of D10; verbal consent instead of written confirmation; the questions of D3 instead of the planned task cards, so that the times can be set against D3; four moderators, each also taking the notes; codes P01–P13 given afterwards (the moderators' sheets used their own codes).

**Measures:** time to a correct answer (median of the correct attempts; D3's definition); correct attempts against the answer key; attempts where the participant looked elsewhere; survey B1 (would use again), B2 (clarity), B6 (questions needing a second source), B7 (first source), B8 (off-topic reply).

**Decision criterion:** none; a measurement against the charter targets.

**Search method and runs:** one session per participant, 39 attempts in all.

**Budget:**

| Stage | LLM calls | Cost |
|---|---|---|
| Sessions | 39 questions (+ second turns) | about $0.05 (Vertex AI, at the token use per answer of E16) |
| People | 13 sessions of about 10–15 min, 4 moderators | about 3 person-hours of sessions, plus preparation |

**Summary of Results:**

| Measure | Pilot (with Chunky) | D3 (without) | Target | Status |
|---|---|---|---|---|
| **Median time to a correct answer** (Objective 1) | **20.5 s** (38 correct attempts; 4–65 s) | 77 s | under 77 s | met |
| Median time, all attempts | 21 s (39) | 81 s (36) | — | — |
| Correct attempts | 38 of 39 | 22 of 36 | — | — |
| Median time, questions in DEV-10 / not in DEV-10 | 19.5 s (18 of 18 correct) / 20.5 s (20 of 21 correct) | — | — | — |
| **Would use the assistant again**, B1 = 4 or 5 (Objective 3a) | **13 of 13** | — | 7 of 10 | met |
| **Answers rated clear**, B2 = 4 or 5 (Objective 3b) | **13 of 13** | — | 7 of 10 | met |

Business outcomes (survey counts):

| Objective | Business outcome | Count | Target | Status |
|---|---|---|---|---|
| 1 | Participants need only the assistant: no second source wanted (B6 = 0); attempts with no look elsewhere | 11 of 13 participants; 39 of 39 attempts | — | — |
| 2 | Questions answered with no second source needed (3 × participants − sum of B6) | 37 of 39 | 8 of every 10 | met |
| 3 | Participants naming the assistant as their first source (B7) | 12 of 13 | at least half | met |
| 4 | Participants reporting no off-topic reply (B8 = Hayır) | 12 of 13 | all | not met |

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
**Objectives 1 and 3 are met.**

- **Time:** with Chunky the median time to a correct answer is 20.5 s against 77 s without it, and 38 of 39 attempts are correct against 22 of 36. The questions of DEV-10 are not faster than the others (19.5 s against 20.5 s), so the result does not rest on the questions the prompt was tuned on.
- **The one wrong attempt** is S24 (P09, red light and rear-end crash): Chunky said the texts do not cover it, twice. It is the wrongly declined question of E16 and the retrieval gap of TC-01-2 (KTK Art. 47 not retrieved). The same participant is the only one to report an off-topic reply (B8) and asked for a pointer when a question is declined (B11), so the business outcome of Objective 4 is missed by this question.
- **Survey:** all 13 would use it again and rate it clear; 12 of 13 would turn to it first (one names the official site). In the free answers the source articles shown under the answer are the most liked point (4 participants); the waiting time (5) and long answers (2) are the most named difficulties. One participant wanted to check a current fine amount, in line with the old-lira amounts of the Law (E16).

Limits: 13 participants, all licensed drivers and none in D3, so the comparison with D3 is between different people on the same questions; recruited from the team's circle; four moderators, each timing alone; one session per participant and one run of the system; the survey answers are self-reported right after the session.
