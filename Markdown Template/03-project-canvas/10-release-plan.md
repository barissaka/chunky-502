# Release Plan

Provide a high-level release plan showing the project's deliverables mapped against a sprint timeline. For example, indicate how many sprints are planned in each release, along with the start and end dates for each sprint.

A **release** is the distribution of the final version, or the newest version, of a software application. In agile development, it is a deployable software package built over several iterations [1]. Define your releases using the release stages below: alpha, beta, release candidate, and so on.

A weak plan has one release at the end. A strong plan shows what each sprint puts in someone's hands. Write "Sprint 3 — Beta — D6 Beta release for five pilot users", not "Sprints 1–4 — Chatbot" (examples illustrative only).

## Sprint calendar

The project has four sprints.

| Sprint | Start | End | Upload deadline (23:59) | Reviews | End-of-sprint presentation |
|---|---|---|---|---|---|
| Sprint 1 · Discovery | 14/10/2026 | 28/10/2026 | 27/10/2026 | — | 28/10/2026: charter and user stories |
| Sprint 2 · Baseline | 28/10/2026 | 18/11/2026 | 14/11/2026 | 15/11/2026 – 18/11/2026 | 18/11/2026: demo, reviews and rebuttals |
| Sprint 3 · Pipeline | 18/11/2026 | 09/12/2026 | 06/12/2026, evening (moved from 05/12/2026) | 06/12/2026 – 09/12/2026 | 09/12/2026: demo, reviews and rebuttals |
| Sprint 4 · Product | 09/12/2026 | 30/12/2026 | 30/12/2026 | 30/12/2026 (live) | 30/12/2026: final product demo |

## Release stages

| Stage | What it means [1] | Who uses it [1] |
|---|---|---|
| **Pre-alpha** | Work before testing starts, such as designing and analysing new features | The development team |
| **Alpha** | The beginning of software testing, done by the development team | The development team |
| **Beta** | Major fixes are done. The version goes to specific customers or testers for feedback on remaining bugs and enhancements. | Named customers or testers |
| **Release candidate** | The final version, prepared for official release to end users | End users |

A release can also be classed as **major** (wide-ranging changes and new features), **minor** (small improvements to existing features) or an **emergency fix** (urgent issues) [1]. You may use these labels, for example "Beta 1.1 (minor)".

## How to fill in each row

Write one row per sprint.

| Field | What it means | When it applies | Question it answers |
|---|---|---|---|
| **#** | A running number | Every row | Which row is this? |
| **Release** | The release that this sprint builds or ships: a stage from the table above, with an optional version label (e.g., "Alpha 0.1") | Every row | Which release? |
| **Sprint** | Sprint 1, 2, 3 or 4 | Every row | When is it built? |
| **Start Date** | The sprint's start date from the calendar | Every row | From? |
| **End Date** | The sprint's end date from the calendar | Every row | To? |
| **Key Deliverable(s)** | Deliverables from [Deliverables](05-deliverables.md) due in this sprint, given by number and name | Every row with a deliverable due in it | What is handed over? |

A release can span more than one sprint. Then it appears in more than one row, and the table shows how many sprints the release takes.

## Rules

Each rule is a condition you can check with yes or no.

1. All four sprints appear in the table.
2. Start and end dates are not modified.
3. Every Release names a release stage (pre-alpha, alpha, beta or release candidate) [1].
4. Every Key Deliverable exists in [Deliverables](05-deliverables.md) under the same number and name.
5. Every Key Deliverable's due date falls within the dates of the sprint it is listed in.
6. A release does not combine items that [Deliverables](05-deliverables.md) defines as separate deliverables under one new name; list the deliverable numbers instead.
7. The plan has more than one release, spread over the sprints, not a single delivery at the end.
8. Every beta names who receives it: which customers or testers [1]. The same people appear as Stakeholders of the beta deliverable in [Deliverables](05-deliverables.md).

## Test: two consistency checks

1. **Against [Deliverables](05-deliverables.md).** Pick each Key Deliverable. Is its due date inside the sprint's dates, and is its name the same as in 05?
2. **Against [Milestones](02-milestones.md).** Does every milestone in [Milestones](02-milestones.md) fall in the sprint where its deliverable is listed here, or in the gap just after it?

## Not this / this

Each corrected entry fixes only the named defect. All examples are illustrative.

| Not this | This | Defect |
|---|---|---|
| One "Chatbot Prototype" release that covers two capabilities, while [Deliverables](05-deliverables.md) lists them as two deliverables | Key Deliverable(s): "D2 Functional core chat application; D5 Chatbot prototype" | Release plan and Deliverables disagree |
| "Release 1 — Sprints 1–4 — Final product" | Four rows: pre-alpha (S1), alpha (S2), beta (S3), release candidate (S4) | A single release at the end |
| Dates written as "Mid-Sprint 2" | "04/11/2026 – 18/11/2026" | Start and end dates are required for each sprint |
| "Beta — given to users" | "Beta — given to five pilot students from the target user group" | A beta goes to specific customers or testers [1] |

## Patterns to use if stuck

- **One stage per sprint:** pre-alpha in Sprint 1 (charter and design), alpha in Sprint 2, beta in Sprint 3, release candidate in Sprint 4 [1]. Adjust if your team needs two sprints for one stage.
- **A checkpoint before each beta or release candidate**, in the gap between sprints, where the Product Owner decides go or no-go (record it in [Milestones](02-milestones.md)).
- **Minor releases for fixes:** if a beta needs fixes, plan "Beta 1.1 (minor)" in the next sprint rather than redoing the stage [1].

## What doesn't belong on this page

| Item | Where it belongs |
|---|---|
| Milestones and checkpoints | [Milestones](02-milestones.md) |
| Deliverable descriptions, acceptance criteria and approvers | [Deliverables](05-deliverables.md) |
| Which user stories are built in which sprint | The User Story Map, which can show sprints on its horizontal axis |
| Activities and their scope | [Major Activities](04-major-activities.md) |

## Release table

| # | Release | Sprint | Start Date | End Date | Key Deliverable(s) |
|---|---|---|---|---|---|
| 1 | Pre-alpha | Sprint 1 | 14/10/2026 | 28/10/2026 | D1 Document set and Dataset Report; D2 Q&A Generation-Dataset v1; D3 Default-state measurement report; D4 Project Charter v1 |
| 2 | Alpha 0.1 | Sprint 2 | 28/10/2026 | 18/11/2026 | D5 Long-context baseline experiment card; D6 RAG baseline experiment card; D7 Alpha prototype (used by the development team); D13 Datasheet for Q&A Generation-Dataset v1; [D14 Project Charter v2](README.md) |
| 3 | Beta 0.5 | Sprint 3 | 18/11/2026 | 09/12/2026 | D8 MVP validation experiment card; D9 Beta release (for the 10 pilot participants: licensed drivers and driving-licence candidates) |
| 4 | Release candidate 1.0 | Sprint 4 | 09/12/2026 | 30/12/2026 | D10 Pilot test report; D11 Release candidate; D12 Final report |

Deliverables are uploaded by the upload deadline of their sprint, and the peer group reviews them in the last days of the sprint: 15–18/11/2026 in Sprint 2 and 06–09/12/2026 in Sprint 3. The milestones that rest on them, M5 and M7, are recorded at the end-of-sprint presentation (18/11/2026 and 09/12/2026), together with the go/no-go checkpoints M6 before the beta and M8 before the pilot. In Sprint 4 the review takes place live on 30/12/2026; D10 is due on 22/12/2026 and D11 and D12 on 27/12/2026, before M10 (30/12/2026). All milestones are recorded in [Milestones](02-milestones.md).

## Example (illustrative only)

The project and deliverable numbers are invented. They match the examples in [Milestones](02-milestones.md) and [Deliverables](05-deliverables.md).

| # | Release | Sprint | Start Date | End Date | Key Deliverable(s) |
|---|---|---|---|---|---|
| 1 | Pre-alpha | Sprint 1 | 14/10/2026 | 28/10/2026 | D1 Project Charter v1 |
| 2 | Alpha 0.1 | Sprint 2 | 04/11/2026 | 18/11/2026 | D2 Q&A Generation-Dataset v1; D3 Baseline experiment card; D4 Alpha prototype; D5 Project Charter v2 |
| 3 | Beta 0.5 | Sprint 3 | 25/11/2026 | 09/12/2026 | D6 Beta release (five pilot students) |
| 4 | Release candidate 1.0 | Sprint 4 | 16/12/2026 | 30/12/2026 | D7 Pilot feedback report; D8 Release candidate; D9 Final report |

## Checklist before submitting

- [ ] All four sprints appear (Rule 1)
- [ ] All start and end dates match the sprint calendar (Rule 2)
- [ ] Every row names a release stage (Rule 3)
- [ ] Every Key Deliverable exists in [Deliverables](05-deliverables.md) under the same number and name (Rule 4)
- [ ] Every Key Deliverable is due within its sprint's dates (Rule 5)
- [ ] No release merges separate deliverables under a new name (Rule 6)
- [ ] There is more than one release across the sprints (Rule 7)
- [ ] Every beta names its customers or testers, and they match those in [Deliverables](05-deliverables.md) (Rule 8)

## References

[1] Hanna, K. T. (2022, March 17). *What is a software release?* TechTarget. Retrieved October 1, 2026, from https://www.techtarget.com/it-infrastructure/definition/release
