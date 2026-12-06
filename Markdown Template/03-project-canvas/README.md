# Project Canvas

**Project:** Traffic rules and penalties assistant · **Team:** Chunky · **Timeline:** 14/10/2026 – 30/12/2026 (4 sprints)

Drivers and driving-licence candidates in Türkiye ask a question about traffic rules and penalties in Turkish, in their own words, and get an answer that names the article of the law it rests on. The assistant is a retrieval-augmented generation (RAG) system over six texts of Turkish traffic legislation and runs on a team laptop.

*Cells marked with \* are the red cells.*

| [Scope\*](01-project-executive-summary.md) | [Milestones\*](02-milestones.md) | [Assumptions & Constraints\*](03-assumptions-and-constraints.md) |
|---|---|---|
| • Scope: a question-answering assistant in Turkish over six texts: Highway Traffic Law No. 2918, Highway Traffic Regulation and the regulations on driver courses, driver health, vehicle inspection and electric scooters<br>• Vision: one place to ask, with the article behind the answer<br>• Objectives: median time to a correct answer under 77 s; at least 80% correct answers and 80% supported article references on 30 questions; at least 7 of 10 pilot participants would use it again and rate it clear; 10 of 10 out-of-scope questions declined | • M1–M3 (Sprint 1): document set fixed, default state measured (77 s), charter v1 signed off (D4)<br>• M4 (13/11) and M5 (18/11): long-context and RAG baselines on the development set, alpha<br>• M6 (18/11) and M8 (09/12): go/no-go checkpoints at the end-of-sprint presentations; revised charter (D14) approved at M6<br>• M7 (09/12): Objective 2 measured on the beta<br>• M9 (24/12): pilot completed<br>• M10 (30/12): release candidate accepted | • Assumptions A-01–A-06: official texts can be extracted by article; real sources yield enough questions; 10 participants take part twice; no amendment changes the answer key; terms of use permit collection; EGM can host on CPU-only hardware<br>• Constraints C-01–C-15: six texts only, as a snapshot; Turkish only; RAG; at most one clarifying question; runs on a 16 GB laptop, with the LLM hosted on Vertex AI and no local or fallback model; no link to EGM systems; $200 Google Cloud budget and $5 of prepaid Anthropic API credits; 4 sprints; 4 students × 7 h/week; no advice on an individual case; no personal data stored; query guard |

| [Major Activities](04-major-activities.md) | [Deliverables\*](05-deliverables.md) | [Dependencies](06-dependencies.md) |
|---|---|---|
| • 24 in-scope activities: document and question sets, retrieval index and RAG pipeline, out-of-scope handling, clarification and follow-ups, personal-data masking, web interface, baselines and evaluation, pilot, datasheet, project management<br>• 10 out-of-scope activities: training or fine-tuning, other legislation, other languages, personal record queries, advice on contesting a penalty, user accounts, multi-turn clarification, public release, market analysis, maintenance after the project | • Sprint 1: D1 Document set and Dataset Report, D2 Q&A Generation-Dataset v1, D3 Default-state measurement report, D4 Project Charter v1<br>• Sprint 2: D5 Long-context baseline experiment card, D6 RAG baseline experiment card, D7 Alpha prototype, D13 Datasheet for Q&A Generation-Dataset v1, [D14 Project Charter v2](05-deliverables.md#sprint-2) (revised charter)<br>• Sprint 3: D8 MVP validation experiment card, D9 Beta release<br>• Sprint 4: D10 Pilot test report, D11 Release candidate, D12 Final report | • Index building waits for the document set (21/10)<br>• Long-context baseline and Sprint 2 scoring wait for Anthropic API access; the alpha waits for gpt-oss-120b on Vertex AI (04/11)<br>• D8 scoring waits for the judge model on Vertex AI (01/12)<br>• Alpha waits for the bge-m3 embedding model running on the host laptop and for access to the hosted models (04/11)<br>• Beta waits for M6 (18/11); pilot waits for M8 and 10 confirmed participants (09/12)<br>• Release-candidate evaluation waits for the committee's unseen question set (23/12) |

| [Cost & Funding](07-cost-and-funding.md) | [Project Organization\*](08-project-organization.md) | [Facilities and Resources](09-facilities-and-resources.md) |
|---|---|---|
| • Initial cost estimate: 300 person-hours of the 308 available (4 members × 7 h × 11 weeks); up to $200 of Google Cloud calls; $5 of Anthropic API calls<br>• Source of funding: in-kind effort of the four students; $200 Google Cloud credit ($50 per member); $5 of prepaid Anthropic API credits; member-owned laptops; public data | • Stakeholders: drivers, licence candidates and driving-school instructors (AI users); EGM (AI customer); EGM IT unit (AI application provider); EGM Legal Department (data provider); Ministries of Interior and of Transport; other road users<br>• Team structure: one Scrum Team, no hierarchy; reviewed by the course instructors and a peer group<br>• Roles: Product Owner Zehranur Aymaz Kutluyer; Business Analyst / Domain Expert Ekin Deniz Öztürk; Data Science Architect Özge Çalışkan; Data Scientists: all four members, including Barış Saka; Scrum Master rotates each sprint | • Host laptop (PC 1, 16 GB RAM; bge-m3 on its CPU); spare hosts PC 2 and PC 4<br>• Google Cloud project with $200 of credits (baseline language model; judge model from Sprint 3); Anthropic API with $5 of prepaid credits (long-context baseline and judge, Sprint 2)<br>• mevzuat.gov.tr, the EGM FAQ page and public forums<br>• GitHub, Jira, Confluence, Weights & Biases |

| [Release Plan](10-release-plan.md) | [Risks](11-risks.md) | Result |
|---|---|---|
| • Sprint 1 · Discovery (14–28/10): Pre-alpha<br>• Sprint 2 · Baseline (28/10–18/11): Alpha 0.1, used by the team<br>• Sprint 3 · Pipeline (18/11–09/12): Beta 0.5, for the 10 pilot participants<br>• Sprint 4 · Product (09/12–30/12): Release candidate 1.0, shown in the live demo<br>• Deliverables are uploaded by each sprint's upload deadline (27/10, 14/11, 05/12, 30/12) and reviewed before the end-of-sprint presentation | • 20 risks across the five layers (data, model, infrastructure, integration, people / process)<br>• 6 high risks (score 12), each with a trigger, contingency plan and owner: too few real questions, too few participants, out-of-scope questions answered, Objective 2 not met, automated scoring wrong, slow answers on the laptop<br>• No critical risk | • Problem: drivers and licence candidates cannot easily tell which rule applies and where it is written, because texts are amended and fines are revalued every year<br>• Value: one answer in Turkish with the article and the quoted provision, faster than searching the texts and the web<br>• Impacted: drivers, licence candidates, instructors, EGM and its traffic units, other road users<br>• Conflicts: advice on contesting a penalty and questions on other legislation are declined (C-11, C-01) |

## Subpages

- [Project Executive Summary](01-project-executive-summary.md)
- [Milestones](02-milestones.md)
- [Assumptions & Constraints](03-assumptions-and-constraints.md)
- [Major Activities](04-major-activities.md)
- [Deliverables](05-deliverables.md)
- [Dependencies](06-dependencies.md)
- [Cost & Funding](07-cost-and-funding.md)
- [Project Organization](08-project-organization.md)
- [Facilities & Resources](09-facilities-and-resources.md)
- [Release Plan](10-release-plan.md)
- [Risks](11-risks.md)
- [Software Bill of Materials](../10-software-bill-of-materials.md)
- [Datasheets](../11-datasheets/README.md)

## Glossary

| Term | Meaning |
|---|---|
| Document set | The six legal texts the assistant draws on, as retrieved on the dates recorded in D1 (C-01, C-02) |
| Question set (D2) | The test set: 40 questions with an answer key, 30 in scope and 10 out of scope; none of them is in the development set |
| Question type | One tag per question: answered from a single article; two or more articles of one text; articles from two or more texts; a violation described in the user's own words; out of scope |
| Answer key | The correct answer and supporting article(s) for each in-scope question, written from the legal texts before any system is tested |
| Ambiguity label | Whether a question is ambiguous: the answer key gives different answers depending on a condition the question does not state (vehicle type, driver status, location or repeat offence). Ambiguous questions also record the missing condition, a scripted user reply and the answer for that reply. The labels are the reference for scoring the assistant's decision to ask a clarifying question (R-15) |
| Follow-up question | A question that depends on an earlier question of the same session |
| Synthetic question | A question written by the team to fill a question type with too few real questions; labelled as such, at most 10 of 30 |
| Long-context baseline | A hosted model (Claude Sonnet 5.5) that reads the full document set with no retrieval; the comparison point for the RAG results (D5) |
| Development set | The 20 questions used to tune the pipeline and the decline prompt in Sprint 2 (in scope: S01, S03, S09, S13, S14, S15, S20, S23, S25, S28; out of scope: K01–K10). The long-context baseline (D5) ran on all 20 and the RAG baseline (D6) on the 10 in-scope ones. Kept apart from D2 and not counted in any formal score |
| Decision-log entry | An entry of the team's decision log, cited in the experiment cards with numbers from D26 upward (for example D30, D35); these are not deliverables, which are numbered D1–D14 |
| Recall@k | Share of in-scope questions for which at least one supporting article is among the k retrieved chunks |
| Article recall@k | Share of all supporting articles of the answer key that are among the k retrieved chunks |
| Query guard | Rule-based check before retrieval for prompt injection (C-13); a request for advice on an individual case is answered with what the texts say, with no advice (C-11) |
