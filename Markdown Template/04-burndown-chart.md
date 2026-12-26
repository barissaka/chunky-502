
# Burndown Chart

Please present the burndown chart for each sprint.

## Sprint 1

![Sprint 1 burndown](../docs/images/burndown-sprint-1.png)

## Sprint 2
<img width="857" height="787" alt="sprint-2-burndown-chart" src="https://github.com/user-attachments/assets/4b4a3374-8d13-4700-ba6f-aaba73eb21fc" />

**How to read the chart**

- The chart was taken on 14.11.2026 from the Jira board of Sprint 2 (28/10/2026 to 14/11/2026).
- Story points are kept on stories and tasks. Sub-tasks carry no story points.
- The scope grows from 37 to 46 story points (+9) because six items were added after the sprint had started. The instructor's feedback during the sprint changed the work plan (see the Sprint 2 retrospective). EN-27 and EN-28 are also the actions of the Sprint 1 retrospective.

| Item added | Story points | Created in Jira |
|---|---|---|
| EN-20 Prepare the article chunks from the six legal texts | 3 | 03/11/2026 |
| EN-21 Revise the Project Charter after the Sprint 1 feedback | 1 | 07/11/2026 |
| EN-22 Finalise the user stories | 1 | 07/11/2026 |
| EN-23 Write the story requirements with test cases | 2 | 07/11/2026 |
| EN-27 Hold the sprint walkthrough and write the deliverables checklist | 1 | 07/11/2026 |
| EN-28 Estimate every item in hours and check the sprint against capacity | 1 | 07/11/2026 |
| **Total** | **9** | |
## Sprint 3
<img width="1133" height="765" alt="image" src="https://github.com/user-attachments/assets/8d58e54c-497f-4127-a9c8-a42ec15942e8" />

**How to read the chart**

The red line shows the story points still open in Sprint 3. The grey line shows an even burn from the starting scope of 40 points to 0 on 09/12/2026, the end of the sprint. Points count on stories and tasks, and they leave the line only when the item is Done. A story or task that is not Done stays on the line, even if work on it was done.

- **Start:** 40 points on 18/11/2026.
- **19/11, estimates changed (+9, to 49):** The team re-estimated four stories after the sprint started: US-12 from 5 to 13 (+8), US-08 from 3 to 5 (+2), US-11 from 3 to 5 (+2), and US-02 from 8 to 5 (−3).
- **22/11, tasks added (+24, to 73):** EN-29 to EN-33 (the tests and measurements of the stories), EN-34 (clarifying questions), EN-35 (long-context run) and EN-36 (answers to the Sprint 2 review), 3 points each.
- **23/11, tasks added (+9, to 82):** EN-37 (test cases and unit and integration tests), EN-38 (test US-01) and EN-39 (test US-09), 3 points each. The line peaks at 82 and falls to about 74 when the first items were closed.
- **Total growth:** The commitment grew by 42 points, from 40 to 82. Jira shows this as "Your sprint commitment has increased by 42 story points". The guideline does not move when scope is added, so the line stays above it.
- **Work done:** From 30/11 the line goes down in steps as items are moved to Done. 54 of the 82 points are Done (66%): US-07 and US-11, EN-10, EN-11, EN-16, and EN-29 to EN-39.
- **Not done on 06/12/2026:** 28 points are open: US-02 (5), US-06 (5), US-08 (5) and US-12 (13). They did not pass their tests and move to Sprint 4. The work done on them in Sprint 3 stays recorded in the review page and under their sub-tasks and tasks. US-08 was reopened on 06/12 after the chart was taken.
-  **US-01 is not on this chart:** it is a Sprint 2 story (8 points). Its test in Sprint 3 is EN-38 (3 points, Done); it failed TC-01-2 and US-01 moves to Sprint 4.


## Sprint 4


![Sprint 4 burndown](../docs/images/burndown-sprint-4.png)

**How to read the chart**

The red line shows the story points still open in Sprint 4. The grey line shows an even burn from the starting scope of 68 points to 0 on 30/12/2026, the end of the sprint. The chart was taken from Jira on 26/12/2026. Points count on stories and tasks, and they leave the line only when the item is moved to Done.

- **Start:** 68 points on 09/12/2026. The sprint holds the five stories planned for it (US-03, US-04, US-05, US-10, US-13), the five stories whose tests failed earlier (US-01, US-02, US-06, US-08, US-12), and EN-12, EN-13 and EN-14.
- **11/12, small correction (+1, to 69):** The points were corrected on the board, with a net change of one point.
- **14/12, tasks added (+41, to 110):** The Sprint 4 backlog was completed with 15 tasks after the Sprint 3 review:

| Items added | Story points |
|---|---|
| EN-40 and EN-45 to EN-48: fix and retest the five failed stories | 15 |
| EN-49: compare the RAG baseline and the final pipeline | 3 |
| EN-50 to EN-54: test US-03, US-04, US-05, US-10 and US-13 | 15 |
| EN-41 to EN-44: answer the Sprint 3 review items | 8 |
| **Total** | **41** |

- **After 14/12, no scope change:** The total stays at 110 points. The two marks on 16/12 (110 to 108 and back to 110) cancel each other out. The guideline does not move when scope is added, so the line stays above it until the last items are closed.
- **23/12 (−5, to 105):** EN-43 and EN-54 were closed.
- **24/12 (−12, to 93):** US-04 and US-10 were closed with their tests, EN-51 and EN-53.
- **26/12 (−93, to 0):** All remaining items were closed on one day. The steep drop shows when the items were moved to Done, not when the work was done. For example, the retests of EN-40 and EN-47 were recorded on 23/12, but both items were closed on 26/12.
- **Done does not mean passed:** Six stories (39 points) did not meet all their acceptance criteria: US-01 (8), US-02 (5), US-03 (3), US-06 (5), US-08 (5) and US-12 (13). They were moved to Done because the project ended, not because they passed their tests. The line at 0 means that no item is open, not that every story passed.
