# Sprint 3 Retrospective

**Team:** Chunky (Barış Saka, Ekin Deniz Öztürk, Özge Çalışkan, Zehranur Aymaz Kutluyer)
**Sprint:** Sprint 3, 18 November 2026 – 9 December 2026 (deliverables submitted on 6 December 2026)
**Retrospective held on:** 6 December 2026

Retrospective meetings allow teams to identify points of strength, issues faced during the sprint, and let members discuss how to handle them next time.

## Retrospective Board

| What went well? | What went bad? | Action | Assigned to |
| --- | --- | --- | --- |
| We kept to the deadlines throughout the sprint and met no surprises: the Sprint 3 deliverables were submitted on time, on 6 December 2026. | Sprint 3 was planned too heavily. Some of its items could have been planned for Sprint 4 instead. | At Sprint 4 planning, add up the story points of the planned items and compare the total with the capacity the team can give; items not needed for the final demo on 30 December 2026 stay in the backlog. | Zehranur Aymaz Kutluyer |
| In story points, this was one of the heaviest sprints of the project: the commitment reached 82 points, almost twice the 43 points of Sprint 2, and 54 of them (66%) were closed (burndown chart). *(Corrected 23 Dec 2026, Sprint 3 review A.4, CHUNKY-246; was: "82 points were planned … and the team managed it.")* | Some of the tests run in Sprint 3 did not meet our acceptance criteria and were added to Sprint 4 as work items. Sprint 4 will therefore be heavier than first planned. | Give every carried-over test its own Jira item with an owner, an estimate and its acceptance criteria at Sprint 4 planning, and plan these items first, before any new work is added. | Barış Saka |
| Working on the project at the same time as four people was an open question at the start. Our growing familiarity with Git and the use of pull requests (feature branches, review and merge through pull requests) solved this problem. |  |  |  |
|  | The scope changed during the sprint: four stories were re-estimated on 19/11 (+9 points) and eleven test and measurement tasks were added on 22–23/11 (+33 points), so the commitment grew from 40 to 82 points (burndown chart). *(Corrected 23 Dec 2026, Sprint 3 review A.4, CHUNKY-246; was: "Sprint 3 was planned well, and its scope did not change during the sprint.")* | At sprint planning, write the test and measurement tasks of each story together with the story, so that they are part of the starting scope. | Team |
| Because the test failures showed up in Sprint 3, we have time in Sprint 4 to fix them rather than finding them at the end of the project. |  |  |  |
| As a team we kept to the agreed meeting schedule. |  |  |  |
| The feedback on testing we received from Mustafa Barak made a useful contribution to our test process. |  |  |  |

## Lessons Learned

**Process**
1. The tests and measurements of a story are part of its work. In Sprint 3 they were added as tasks after the sprint had started (+33 points), and four stories were re-estimated (+9), so the commitment grew from 40 to 82 points. Planning the test tasks with their stories keeps the starting scope honest. *(Corrected 23 Dec 2026, Sprint 3 review A.4, CHUNKY-246; was: "A carefully made sprint plan keeps the scope stable: in Sprint 3 nothing was added or removed during the sprint. We will plan Sprint 4 in the same way.")*
2. A sprint that can be done is not always a sprint that should be planned. Sprint 3 was finished, but some of its items could have waited for Sprint 4. At planning we will compare the total story points with the capacity, not only check that each item is needed.
3. Running the tests within the sprint, and not at its end, shows the failures while there is still time to act on them. Work that fails its acceptance criteria is carried into the next sprint as its own work item, so it is planned rather than lost.

**Development environment**
1. Feature branches and pull requests made it possible for all four members to work on the repository at the same time. We will keep this workflow in Sprint 4.
2. Feedback on testing from outside the team improved our test process. We will continue to ask for it before the tests of Sprint 4 are written.

**Team collaboration**
1. Keeping to the meeting schedule and to the deadlines meant that the sprint ran without surprises; we will keep both in Sprint 4.
2. Sprint 4 starts with more work than first planned. Sharing the carried-over tests out at planning, with one owner each, keeps the load visible and balanced across the team.
