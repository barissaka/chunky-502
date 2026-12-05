# Cost & Funding

This page shows what the project consumes and where it comes from. Count human effort in **person-hours**. Cover every human, material and financial resource needed to produce the deliverables and meet the objectives.

"No direct budget is allocated; costs are minimal" is a weak entry. It gives no table, no hours and no source, and "minimal" is an adjective. A strong entry is a table row: "Data preparation and cleaning ([Major Activities](04-major-activities.md) rows 4–6). One-time. 40 person-hours." (illustrative only)

## What to cost

| Resource type | What it covers |
|---|---|
| **Human** | Team effort for every deliverable and in-scope activity |
| **Material** | Compute, cloud services, APIs, tools |
| **Financial** | Credits, quotas or allowances the project draws on |

Include **one-time** costs (set-up, building, a training run) and **ongoing** costs (for example, the effort to sustain data-related activities). Effort that is easy to miss in AI projects:

- Acquiring data can bring its own costs [1].
- Training models can need substantial computing power and waiting time [1].
- Operating an AI system uses compute and power, and GPUs add cost [1].
- Continuous validation is ongoing work after deployment [1].
- In-scope activities that exist only because of a constraint (for example PII masking) belong in the estimates.

## Fields

### Initial Cost Estimate

| Field | What it means | Question it answers |
|---|---|---|
| **Item** | The resource or the work, named with its [Major Activities](04-major-activities.md) row or [Milestones](02-milestones.md) deliverable where possible | What are we costing? |
| **Type (One-time/Ongoing)** | Whether the cost occurs once or repeats | Does it recur? |
| **Estimated Cost** | For human effort: person-hours. For material and financial items: the amount in currency, or in the unit the provider uses (credits, calls, GPU-hours) | How much? |
| **Notes** | Basis of the estimate and any limit it must stay within | Based on what? |

### Source of Funding

State the source(s) of funding that will support the project. Make clear where each resource comes from, and confirm that the necessary human resources have been committed. In this course there is no sponsor, and every team member manages the project in some capacity.

## Rules

1. Costs are given in table format.
2. Human effort is in person-hours.
3. Every in-scope activity in [Major Activities](04-major-activities.md) and every deliverable in [Deliverables](05-deliverables.md) is covered by at least one row.
4. The table has both one-time and ongoing rows.
5. Every row has a basis in Notes.
6. Every resource in [Facilities & Resources](09-facilities-and-resources.md) that is used up (credits, quotas) has a row here.
7. The total person-hours fit the team-capacity constraint in [Assumptions & Constraints](03-assumptions-and-constraints.md).
8. The Source of Funding names a source for every resource type.
9. The Source of Funding confirms that the team's effort is committed.

TODO(not in sources): how person-hours relate to the story points estimated with poker planning.

## Test to apply to your draft

Pick any in-scope row in [Major Activities](04-major-activities.md). Can you find its person-hours here? Then add up all the person-hours. Is the total within team size × hours per week × number of weeks from your constraints?

## Not this / this

The left column shows weak entries, each tagged with the rule it breaks.

| Not this | Rule broken | This (illustrative only) |
|---|---|---|
| A narrative only: "No direct financial budget is allocated. Human resources are provided entirely by the students. Computational resources such as local GPUs, lab computers or free cloud runtimes will be used. No licensing costs are anticipated." | No table, no figures (rules 1–3) | A table with one row per resource and per activity group, e.g. "Model fine-tuning experiments ([Major Activities](04-major-activities.md) rows 15–17). One-time. 60 person-hours. Basis: 3 experiments × 20 h." and "Notebook GPU runtime. Ongoing. Up to the free-tier session limit per day. Basis: provider's published limit." |
| "Budget: resources limited to open datasets and the cloud service provided by the university. It represents a minimal cost." | Adjective instead of a figure; no table (rule 1) | Executive Summary: "Budget: 260 person-hours of team effort and the university cloud credit." This page: one row for the effort, one row for the credit with its allocation. |
| A risk "cloud cost may be higher than estimated", while no cost estimate exists anywhere in the charter. | Nothing to compare against (rule 6) | Add a row for cloud usage here, with the allocation in Notes. The risk in [Risks](11-risks.md) can then use a trigger such as "usage exceeds 80% of the allocation before Sprint 4". |

A good statement to copy for the Source of Funding: "All human-resource effort will be contributed in-kind by the student project team, with no paid labour or external contractors." It confirms that human resources are committed, as the template requires.

## Patterns to use if you are stuck

- **Team capacity:** members × hours per week × weeks gives the person-hours available. Take the inputs from your constraints in [Assumptions & Constraints](03-assumptions-and-constraints.md).
- **Activity groups:** one row per group of related [Major Activities](04-major-activities.md) rows, with the row numbers in Item.
- **University-provided cloud:** one row with the allocation in Notes. In the course, the cloud environment can be provided by the university.
- **Free-tier service:** one row with the provider's limit in Notes.
- **Ongoing work:** one row for monitoring and re-evaluation after deployment [1].

## What doesn't belong here

- **The budget or capacity limit itself** goes in [Assumptions & Constraints](03-assumptions-and-constraints.md) as a constraint (see CONFLICT above).
- **The list of resources, who provisions them and their status** goes in [Facilities & Resources](09-facilities-and-resources.md).
- **A cost overrun** is a risk in [Risks](11-risks.md).
- **The breakdown of deliverables into components** (work breakdown structure) belongs in [Deliverables](05-deliverables.md).

## 1. Initial Cost Estimate

Note: cost estimates should align with the budget constraint defined in the [Project Executive Summary](01-project-executive-summary.md).

Team capacity: 4 members × 7 hours per week × 11 weeks (14/10/2026 to 30/12/2026) = 308 person-hours (C-09, C-10).

| # | Item | Type (One-time/Ongoing) | Estimated Cost | Notes |
|---|---|---|---|---|
| 1 | Chartering, sprint planning, reviews and risk tracking ([Major Activities](04-major-activities.md) rows 1 and 18; D4, D14) | Ongoing | 36 person-hours | 4 sprints × 9 h; includes the charter revision in Sprint 2 (D14) |
| 2 | Default-state measurement and pilot test ([Major Activities](04-major-activities.md) rows 3 and 14; D3, D10) | One-time | 30 person-hours | 2 sessions × (10 participants × 0.5 h + 10 h for preparation and report) |
| 3 | Document set and Dataset Report ([Major Activities](04-major-activities.md) rows 4 and 5; D1) | One-time | 16 person-hours | 6 texts × 2 h for download, extraction and counts, plus 4 h for the report |
| 4 | Question set v1 and answer key, including keyword search and synthetic questions ([Major Activities](04-major-activities.md) row 6; D2) | One-time | 40 person-hours | 40 questions × 0.5 h for collection and tagging, plus 40 × 0.5 h for the answer key and the second check |
| 5 | Retrieval index, reranking, RAG pipeline, out-of-scope handling, follow-up questions and clarification ([Major Activities](04-major-activities.md) rows 7, 8, 9, 21 and 28) | One-time | 50 person-hours | Team estimate; rows 21 and 28 exist because of C-05 |
| 6 | Personal-data masking and anonymised logs ([Major Activities](04-major-activities.md) rows 10 and 17) | One-time | 10 person-hours | These rows exist because of C-12 |
| 7 | Web interface and builds on the host laptop ([Major Activities](04-major-activities.md) rows 11 and 16; D7, D9, D11) | One-time | 26 person-hours | 3 builds × about 9 h |
| 8 | Experiments and evaluation, including automated scoring with the judge model ([Major Activities](04-major-activities.md) rows 12, 13 and 15; D5, D6, D8, D11) | One-time | 48 person-hours | 4 evaluation runs with their cards × 10 h, plus 8 h to set up and check the automated scoring |
| 9 | Query guard and fine-amount notice ([Major Activities](04-major-activities.md) rows 30 and 31) | One-time | 12 person-hours | Row 30 exists because of C-13 |
| 10 | Disclaimer on the chat page ([Major Activities](04-major-activities.md) row 32) | One-time | 2 person-hours | Team estimate |
| 11 | Runtime environment of the AI customer ([Major Activities](04-major-activities.md) row 33) | One-time | 4 person-hours | Review of public documents |
| 12 | Final report (D12) | One-time | 12 person-hours | Team estimate |
| 13 | Amendment checks and credit tracking ([Major Activities](04-major-activities.md) rows 5 and 16) | Ongoing | 8 person-hours | 4 amendment checks × 1 h, plus 11 weekly credit checks × about 0.4 h |
| 14 | Hosted model calls on Google Cloud: answer generation with the baseline model (gpt-oss-120b on Vertex AI) and, from Sprint 3, the judge model (Claude Opus 5.5 on Vertex AI) ([Facilities & Resources](09-facilities-and-resources.md) row 6) | Ongoing | Up to $200 | About $3.50 spent in Sprint 2 (retrospective); about 7,800 input and 920 output tokens per question in the Sprint 2 RAG run (E1); the judge model costs 4 USD per million input and 20 USD per million output tokens at list price; spend is tracked weekly with alerts at 50% and 75% (C-08) |
| 15 | Host laptop, spare host and development laptops ([Facilities & Resources](09-facilities-and-resources.md) rows 1 to 4) | Ongoing | $0 | Member-owned; the embedding model runs locally at no charge |
| 16 | Datasheet for question set v1 ([Major Activities](04-major-activities.md) row 34; D13) | One-time | 6 person-hours | Sources, keywords and selection decisions are logged during collection (row 6); 6 h to write them up and check the counts against the D2 file |
| 17 | Anthropic API calls: long-context baseline (D5) and the judge calls of Sprint 2 ([Facilities & Resources](09-facilities-and-resources.md) row 12) | One-time | $5 of prepaid credits | The long-context run cost about 3.3 USD for 20 questions, including the one-off cache write of the corpus and not including the judge calls (E3); not used after Sprint 2 (C-15) |
| | **Total effort** | | **300 person-hours** | Within the 308 available (C-10); 8 hours spare |

Monitoring and updating the assistant after the project ends is out of scope ([Major Activities](04-major-activities.md) row 27), so it has no row here.

## 2. Source of Funding

All human-resource effort is contributed in-kind by the four students of the project team (300 person-hours planned of the 308 available), with no paid labour or external contractors; each member has committed to at most 7 hours per week (C-10). The assistant runs on member-owned laptops at no charge. Calls to the baseline language model and, from Sprint 3, the judge model are paid from the $200 of Google Cloud credits, $50 for each member (C-08); the long-context baseline and the judge calls of Sprint 2 were paid from $5 of prepaid Anthropic API credits (C-15). The legal texts and the FAQ and forum questions are public and used at no charge. The test participants take part as unpaid volunteers.

## Example (illustrative only)

Scenario: a legal research assistant. Four members × 5 hours per week × 13 weeks = 260 person-hours available. All figures are illustrative.

| # | Item | Type (One-time/Ongoing) | Estimated Cost | Notes |
|---|---|---|---|---|
| 1 | Chartering and sprint documentation ([Major Activities](04-major-activities.md) rows 1–3) | Ongoing | 40 person-hours | 4 sprints × 10 h |
| 2 | Data acquisition, cleaning, PII masking and log anonymization ([Major Activities](04-major-activities.md) rows 4–8) | One-time | 45 person-hours | Includes rows 7–8, which exist because of C-03 |
| 3 | Indexing and retrieval pipeline ([Major Activities](04-major-activities.md) rows 9–11) | One-time | 50 person-hours | Based on the Sprint 1 spike |
| 4 | Evaluation set and experiments ([Major Activities](04-major-activities.md) rows 14–17) | One-time | 60 person-hours | 3 experiment cards × 20 h |
| 5 | Monitoring and re-evaluation after deployment | Ongoing | 25 person-hours | Weekly checks in Sprint 4 |
| 6 | Reviews, demos and retrospectives | Ongoing | 30 person-hours | Includes peer review at Sprints 2–4 |
| 7 | Cloud GPU usage | Ongoing | Up to $100 | Allocation from the university; tracked weekly |
| | **Total effort** | | **250 person-hours** | Within the 260 available (C-01) |

Source of Funding: team effort (250 person-hours) is contributed in-kind by the four members, who have committed to the hours in C-01. Compute comes from the university cloud credit. The document set is used under its published licence, at no charge.

## Checklist before submitting

- [ ] Costs are in a table (rule 1)
- [ ] Human effort is in person-hours (rule 2)
- [ ] Every in-scope activity and deliverable is covered (rule 3)
- [ ] The table has one-time and ongoing rows (rule 4)
- [ ] Every row has a basis in Notes (rule 5)
- [ ] Every used-up resource in [Facilities & Resources](09-facilities-and-resources.md) has a row (rule 6)
- [ ] Total person-hours fit the capacity constraint in [Assumptions & Constraints](03-assumptions-and-constraints.md) (rule 7)
- [ ] The Source of Funding names a source for every resource type and confirms that effort is committed (rules 8–9)
- [ ] The budget statement matches [Project Executive Summary](01-project-executive-summary.md) and [Assumptions & Constraints](03-assumptions-and-constraints.md) (CONFLICT above)

---

## References

[1] ISO/IEC JTC 1/SC 42, *ISO/IEC 5338:2023 Information technology — Artificial intelligence — AI system life cycle processes*, 1st ed. Geneva, Switzerland: International Organization for Standardization and International Electrotechnical Commission, Dec. 2023. UK implementation: BS ISO/IEC 5338:2023, London, UK: BSI Standards Limited, 2024.
