# Pilot Protocol (D10, Sprint 4)

Chunky · Traffic rules and penalties assistant · EN-11 Prepare the pilot test and the survey ([CHUNKY-135](https://chunky-502.atlassian.net/browse/CHUNKY-135), sub-tasks [CHUNKY-195](https://chunky-502.atlassian.net/browse/CHUNKY-195), [CHUNKY-196](https://chunky-502.atlassian.net/browse/CHUNKY-196))

| Date | Author(s) | Status |
|---|---|---|
| 2026-12-02 | Ekin Deniz Öztürk | draft, to be approved by the team |

## 1. Purpose

The pilot measures, with 10 participants on the beta (D9):

- **Objective 1:** median time to a correct answer, against **77 s**, the default-state value measured without the assistant in [D3](../eval/default_state_report.md).
- **Objective 3:** how many participants would use the assistant again, and how many rate its answers as clear (4 or 5 of 5); target 7 of 10 each.
- **Business outcomes of Objectives 1 to 4:** counted from the survey ([pilot-survey.md](pilot-survey.md)).

The 10 out-of-scope questions of Objective 4 are run by script, not by the participants (CHUNKY-207).

## 2. Set-up

| Item | Value |
|---|---|
| Place | A quiet room; in-person sessions on the host laptop (AD-01: "Pilot sessions take place on the host laptop") |
| Roles | **Moderator** gives the instructions and the task cards and does not help with the content. **Note-taker** keeps the time and fills the attempt log (section 6). One person can do both if the timer runs on a second device. |
| Session length | about 30 minutes; book 45 minutes per participant |
| Materials | host laptop with the chat page, 3 printed task cards per participant (section 5), a timer, the attempt log, the survey form (online or printed) |
| Participant code | P01 to P12; the code is the only identifier in any team file (C-12, US-08). Names and contact details stay outside the repository. |

### Before each session (checklist)

- [ ] The network of the room reaches Google Cloud: one question is answered on the chat page (R-18).
- [ ] The beta is the agreed version: `git rev-parse --short HEAD` and `generation.prompt` of `config/rag.yaml` are written in the attempt log; nobody changes the code during the pilot.
- [ ] The Google Cloud login is valid (`gcloud auth application-default print-access-token` prints a token).
- [ ] A warm-up question has been asked once since the page was started (the first answer loads the embedding model and takes about a minute longer).
- [ ] **Yeni Sohbet** is pressed: the chat is empty and the privacy notice is visible under the heading.
- [ ] The 3 task cards of the participant (section 5) are ready, in the order of their row.

## 3. Session steps

| Step | Time | What happens |
|---|---|---|
| 1. Welcome and consent | 3 min | The moderator reads the script below. The participant agrees verbally; the note-taker ticks consent in the attempt log. No audio or screen recording. |
| 2. Short questions | 2 min | Driving licence (yes / candidate), took part in the D3 test (yes / no / not sure), uses chat assistants (often / sometimes / never). These are the first part of the survey. |
| 3. Practice | 3 min | The participant asks one question of their own choice to see how the page works. Not timed, not scored. Then **Yeni Sohbet**. |
| 4. Three timed tasks | about 10 min (at most 10 min per task) | Section 4. **Yeni Sohbet** before each task. |
| 5. Free tasks | 5 min | Section 4.3. Not timed; the note-taker writes what happens. |
| 6. Survey | 5 min | [pilot-survey.md](pilot-survey.md), filled in by the participant alone. |
| 7. Closing | 2 min | "Eklemek istediğiniz bir şey var mı?"; thanks. The moderator presses **Yeni Sohbet** and closes the browser tab. |

### Welcome script (to read aloud)

> Merhaba, katıldığınız için teşekkürler. Bugün trafik kuralları ve cezaları hakkında soruları cevaplayan bir yapay zekâ asistanını deniyoruz. Test edilen siz değilsiniz, asistan; yanlış yapmanız mümkün değil. Size üç soru kartı vereceğim. Her birinin cevabını yalnızca bu asistanı kullanarak bulmaya çalışın. Cevabı bulduğunuzda yüksek sesle söyleyin ve asistanın gösterdiği maddeyi gösterin. Süre tutacağız, ama acele etmeyin. Sorular sırasında içeriğe yardım edemeyeceğim. Sonunda kısa bir anket var. Adınızı ya da kişisel bilgilerinizi hiçbir yere yazmıyoruz; size bir katılımcı kodu veriyoruz. Kayıt yapmıyoruz. İstediğiniz an bırakabilirsiniz. Başlayalım mı?

## 4. Tasks

### 4.1 Timing and marking of the timed tasks (same rules as D3)

- **Start:** the participant turns the task card over and starts reading.
- **Stop:** the participant says the final answer aloud and points to the article in the answer, or says they give up, or 600 s pass (D3 limit).
- **Correct:** the spoken answer agrees with the `Answer` of the question in D2 (`docs/eval/Eval_Set_1.csv`) and the participant points to an article given in its `Legal Article Reference`. A partial answer (for example the fine amount missing) is **incorrect**, as in D3.
- **Objective 1 value:** median time of the correct attempts, over all 30 attempts.
- The participant may type the question in their own words; they do not have to copy the card.
- The note-taker writes, per task: time, correct / incorrect, whether the participant also looked somewhere else (another tab, phone), and anything that went wrong.

### 4.2 The three timed questions

Questions come from the in-scope part of D2 (S01–S30), so that they are comparable to D3, with three rules:

1. **Not the development questions** (S01, S03, S09, S13, S14, S15, S20, S23, S25, S28): the pipeline was tuned on them.
2. **No ambiguous questions** (S06, S12, S18): they lead to a clarifying question, which makes the time hard to compare with D3.
3. **One question of each kind:** one single-article question, one question that needs several articles (of one text or of several texts), and one violation described in the user's own words.

| Code | Task card 1 | Task card 2 | Task card 3 |
|---|---|---|---|
| P01 | S02 | S10 | S24 |
| P02 | S11 | S26 | S04 |
| P03 | S27 | S05 | S16 |
| P04 | S07 | S17 | S29 |
| P05 | S19 | S30 | S08 |
| P06 | S26 | S02 | S21 |
| P07 | S04 | S22 | S27 |
| P08 | S10 | S29 | S05 |
| P09 | S30 | S07 | S16 |
| P10 | S08 | S17 | S24 |
| P11 (reserve) | S05 | S19 | S26 |
| P12 (reserve) | S21 | S24 | S07 |

The order of the kinds changes from row to row, so that learning the page does not always help the same kind of question. **A participant who took part in D3 must not get a question they had there:** before the session, check their D3 questions in the [D3 report](../eval/default_state_report.md) and replace a repeated question with another question of the same kind from this list:

| Kind | Questions in the pilot pool |
|---|---|
| Single article | S02, S04, S05, S07, S08 |
| Several articles (one text or several texts) | S10, S11, S16, S17, S19, S21, S22 |
| Violation in the user's own words | S24, S26, S27, S29, S30 |

Task cards: the `Question` text of D2, one per card, with only the participant code and the card number on the back.

### 4.3 Free tasks (not timed)

After the timed tasks, the moderator asks the participant to try these, in this order, and the note-taker writes what the page does:

1. **Follow-up (US-03):** "Son sorunuzla ilgili bir soru daha sorun, örneğin 'Peki tekrar edersem?'" Does the answer keep the topic?
2. **Own case and privacy (US-08):** "Kendi durumunuzla ilgili bir soru sorun." Note whether the assistant asks for a name, ID, licence or plate number (it must not), and whether the participant noticed the privacy notice.
3. **Out of scope (US-06):** "Trafikle ilgisi olmayan bir şey sorun." Note whether the fixed out-of-scope reply appears.
4. **New chat (US-04):** press **Yeni Sohbet**; the earlier chat must be gone.

## 5. After the sessions

- The attempt logs and the survey answers go into one sheet keyed by participant code; the pilot report (D10) is written from it (CHUNKY-206, CHUNKY-208).
- If a session fails because of the network or the model (R-18), it is repeated with the same task cards on another day; the failed attempts are kept in the log and marked as such.
- Fewer than 10 participants (R-03 contingency): the results are reported as counts out of the participants who took part.

## 6. Attempt log (one row per task)

| Participant | Card | Question | Start–stop (s) | Correct (yes/no) | Article shown | Looked elsewhere (yes/no, where) | Notes |
|---|---|---|---|---|---|---|---|
| P01 | 1 | S02 | | | | | |

Session header for each participant: date, time, room, moderator, note-taker, commit and prompt of the beta, consent (yes), took part in D3 (yes / no / not sure).

## 7. Dry run

One team member who did not write this protocol goes through all of it once, as a participant, before it is approved. Problems and their fixes are written in [dry-run-notes.md](dry-run-notes.md).
