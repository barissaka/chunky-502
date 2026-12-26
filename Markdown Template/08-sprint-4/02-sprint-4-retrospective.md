# Sprint 4 Retrospective

**Team:** Chunky (Barış Saka, Ekin Deniz Öztürk, Özge Çalışkan, Zehranur Aymaz Kutluyer)
**Sprint:** Sprint 4, 9 December 2026 – 30 December 2026 (the last sprint of the project)
**Retrospective held on:** 26 December 2026

Retrospective meetings allow teams to identify points of strength, issues faced during the sprint, and let members discuss how to handle them next time. Since this was the last sprint, the Action column records what we would do differently in hindsight rather than tasks for a next sprint.

## Retrospective Board

| What went well? | What went bad? | Action | Assigned to |
| --- | --- | --- | --- |
| Although some of our user stories did not meet their acceptance criteria, we delivered a working project at the end: the assistant runs end to end, from the question in the web interface to the sourced answer. | We set our goals too high. Several targets, such as the share of correct answers and declining every out-of-scope question, were more than the team could reach in the time available. | In hindsight, targets should have been set from what the team could realistically reach with its time and experience, with a smaller set of must-have goals and the rest kept as optional goals. | Whole team |
| As a team, we adapted to working with GitHub, branches and pull requests, and Jira; tools that most of us had not used in depth at the start became part of our routine. | The project scope could have been narrower. Features such as personal-data masking added work that was not essential to the core question-and-answer product. | In hindsight, the scope should have been limited to the core features, and features such as masking left out or kept as optional items to be taken up only once the core was finished. | Whole team |
| We ran the plan so that each week built on the previous one, and the project moved forward step by step across the four sprints. | We spent a large share of our time on a wide range of tests: participant tests, RAG tests and long-context LLM tests. With limited time, more of it could have gone into developing the product. | In hindsight, testing should have been sized to what the product needed at each stage, so that more time went into building the product itself. | Whole team |
|  | The system was deployed to the cloud late. Had it been deployed earlier, we would have had the chance to try a larger model and compare its results with those of the smaller one. | In hindsight, cloud deployment should have been done early in the project, so that model choices could be tested on it while there was still time to compare them. | Whole team |

## Lessons Learned

**Process**
1. Ambitious goals are useful only when they are realistic. Goals should be set from the time and experience the team actually has, with a clear line between what must be delivered and what is optional.
2. A narrow scope leaves room to finish well. Features outside the core product, such as personal-data masking, take time away from the parts that matter most.
3. Testing is important, but its amount should match the stage and the needs of the product. With limited time, the balance between testing and building has to be watched throughout the project.

**Development environment**

4. GitHub with branches and pull requests, together with Jira, worked well for the team once everyone had adapted to them.
5. The environment the product will run in, such as the cloud, should be set up early. An early cloud deployment opens options, such as trying larger models, that are no longer possible at the end.

**Team collaboration**

6. Building on the previous week's work every week kept the team moving together and led to a working product at the end, even though not every user story was completed.
