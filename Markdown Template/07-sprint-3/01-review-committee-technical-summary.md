# Sprint 3: Review Committee Technical Summary

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

**Suggestion: You can use tools like [marp](https://github.com/marp-team/marp-cli) to convert this to a presentation for your end-of-sprint demo.**

<!--
- This is a document where you will summarize experiments ran this sprint, their metrics, and results. Experiments are recorded in detail in experiment cards in the Markdown Template/12-experiment-cards/ folder. You should only link the relevant experiment here and report it's main results in here.
- Keep the summary to two pages at most. Link to details rather than repeating them: config/rag.yaml holds only the product configuration, each experiment card records the parameter space it tested, the tested combinations are in W&B, and decisions are in the design document.
-->

| Team | Sprint | Last updated |
|---|---|---|
| Chunky | Sprint 3 (draft: completed after the formal run D8) | 2026-11-29 |

## 1. Summary

<!-- In 3 to 5 sentences: what you tried this sprint, the main result compared with the baseline and the target, and what you will do next. -->

This sprint we tried two ways to get the supporting articles of multi-article questions to the model, with every run tracked in W&B. A reranker on the hybrid-retrieval candidates (E4) ordered them better but kept fewer supporting articles than the baseline with 8 articles and added 43–118 s per question on the laptop CPU, so it was not adopted. Adding the articles that the retrieved articles refer to by number (one-hop reference expansion, E5) recovered two of the three articles the baseline missed (22 of 23 against 20) and raised citation recall from 0.70 to 0.79 ± 0.03 and citation precision from 0.70 to 0.76 ± 0.06, for about 20% more input tokens and no change in response time; it is now on in `config/rag.yaml`. For US-12 we compared three answer prompts on 12 development cases with a missing detail (E6): `answer_v5` asks a clarifying question when it should and rarely otherwise (ask precision 0.92, recall 1.00), never asks twice, and its answers contain the expected numbers and citations more often than `answer_v3`'s; a check on the US-06 development sets showed that out-of-scope questions are still all declined, so it is now the product prompt. All numbers are from development questions, on which the settings were tuned; the Objective 2 targets are checked on the 30 fixed test questions in the formal run D8 (CHUNKY-180).

**Decisions this sprint:** [AD-05](../11-system-architecture-design-document.md#ad-05-reranker--none-in-the-baseline-chosen-in-the-retrieval-spike) (no reranker, updated with E4), [AD-15](../11-system-architecture-design-document.md#ad-15-reference-expansion--add-the-articles-the-retrieved-articles-refer-to-one-hop) (one-hop reference expansion, E5), prompt `answer_v5` for the clarify-or-answer rule of [AD-11](../11-system-architecture-design-document.md#ad-11-follow-up-questions-and-clarification) (E6).

## 2. Metrics

<!-- Fill this in during Sprint 2. Change it later only if a metric changes, and explain why in section 1. Take each target from the charter's success criteria. -->

The Sprint 2 metrics are kept. Two changes: article recall is computed over the whole context the model receives (retrieved articles and, with E5, the added ones), because expansion adds articles after the top 8; and the answer-side metrics below are now reported for every answering experiment.

| Metric | Why it fits | Target |
|---|---|---|
| Recall@k (hit rate): share of questions with at least one supporting article in the top k | The model can only cite what it receives, so this bounds the share of answers with a supported article reference | ≥ 0.80, derived from Objective 2 |
| Article recall: share of the supporting articles found in the context | Many questions rest on two to four articles; hit rate alone hides a missing second article | none (diagnostic) |
| MRR@k: mean reciprocal rank of the first supporting article | Shows whether the right article is ranked first; the measure a reranker should improve (AD-05) | none (diagnostic) |
| Citation recall / citation precision: supporting articles the answer cites / cited articles that are supporting | The answer-side counterpart of article recall, and its cost in unrelated citations | none (diagnostic) |
| Invented citations: cited articles that were not given to the model | Must stay near 0 (citation check, design document section 5) | none (diagnostic) |
| Response time and LLM cost per answer | US-11 (answer within 60 s); budget of each experiment card | every answer ≤ 60 s (US-11) |

## 3. Results

<!--
- Include the baseline, the best experiment from earlier sprints if it is not the baseline, and every experiment run this sprint. In the Sprint column, write the sprint each experiment ran in.
- Each row shows the experiment's best combination. Link that run in W&B.
- Run every row on the same evaluation set. If the set changes, run the baseline and the earlier best again on the new set.
- Run the best combination again n times with different seeds. Report each score as the mean ± std over those repeats, and bold the best value in each column.
- Write "null" for missing or failed outputs, and explain it under the table. Do not record them as 0.
- Leave out deprecated experiments.
- In Sprint 4, add a row for the product configuration in config/rag.yaml.
-->

**Evaluation set:** `docs/eval/trial_in_scope_10.csv`, the 10 development questions (23 supporting articles), the same set as in Sprint 2.

**Retrieval** (deterministic, so one run per configuration and std 0):

| Experiment | Sprint | Best run (W&B) | Recall@8 (hit rate) | Article recall | Articles found (of 23) | MRR@k | Context tokens, median | Repeats (n) |
|---|---|---|---|---|---|---|---|---|
| Target (charter) | — | — | ≥ 0.80 | — | — | — | — | — |
| [E1 RAG baseline](../12-experiment-cards/E1-baseline.md) (bge-m3 hybrid, k = 8), re-run as the baseline of E4 and E5 | 2 | [il0t7ebj](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/il0t7ebj) | **1.00 ± 0.00** | 0.92 ± 0.00 | 20 | 0.76 ± 0.00 | **4,704** | 1 |
| [E2 Retrieval mode and k](../12-experiment-cards/E2-retrieval-mode-and-k.md), best: hybrid, k = 8 (same as E1) | 2 | [h2u5jnqo](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/h2u5jnqo) | **1.00 ± 0.00** | 0.92 ± 0.00 | 20 | 0.76 ± 0.00 | 4,704 | 1 |
| [E4 Reranker](../12-experiment-cards/E4-reranker.md), best: bge-reranker-v2-m3, 20 candidates, k = 5 (not adopted) | 3 | [68cehcjk](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/68cehcjk) | **1.00 ± 0.00** | 0.86 ± 0.00 | 18 | **0.82 ± 0.00** | null | 1 |
| [E5 Reference expansion](../12-experiment-cards/E5-reference-expansion.md), best: k = 8, at most 1 added article per retrieved article, hub filter on (adopted) | 3 | [wonwih9x](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/wonwih9x) | **1.00 ± 0.00** | **0.97 ± 0.00** | **22** | 0.76 ± 0.00 | 5,647 | 1 |

E4's context tokens were not measured (null). E3, the long-context baseline, has no retriever and is not repeated here; its Sprint 2 results stay in the Sprint 2 summary and its card.

**Answers** (gpt-oss-120b on Vertex AI, temperature 0, prompt `answer_v3`; the model's answers vary even at temperature 0 and the API takes no seed, so each configuration answered the 10 questions 3 times; mean ± std over the 3 repeats):

| Experiment | Runs (W&B) | Citation recall | Citation precision | Invented citations per run | Median response time (s) | Input tokens per question | Cost per answer (USD) | Repeats (n) |
|---|---|---|---|---|---|---|---|---|
| E1 baseline configuration | [95aafnmn](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/95aafnmn), [225zqtfv](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/225zqtfv), [buewmd64](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/buewmd64) | 0.70 ± 0.00 | 0.70 ± 0.02 | 1.0 ± 1.0 | 6.2 ± 0.7 | **8,194** | **0.0010** | 3 |
| E5 reference expansion | [usmodmag](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/usmodmag), [4z77jd0b](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/4z77jd0b), [r007ipaf](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/r007ipaf) | **0.79 ± 0.03** | **0.76 ± 0.06** | **0.3 ± 0.6** | **6.0 ± 0.2** | 9,874 | 0.0012 | 3 |

The longest answer was 8.7 ± 0.5 s with expansion; one baseline answer took 135 s because of a stalled model call (about 3 in 100 calls, measured in CHUNKY-191), so no configuration difference in time is claimed. The median response time is much lower than the 26.6 s measured for E1 on 14/11 (and close to the 5–11 s measured on 24/11 in CHUNKY-191); the cause, most likely the provider's load, was not investigated. Answer correctness (the `eval.py` judge) was not measured this sprint; it is part of D8.

**Clarification** ([E6](../12-experiment-cards/E6-clarifying-question.md); evaluation set `docs/eval/dev-clarify-v1.csv`, 12 development cases written for US-12, so not comparable with the tables above; decision run 5, mean ± std over 3 repeats):

| Prompt | Action accuracy | Ask precision | Ask recall | Second questions after a reply | Key-number recall | Citation recall | Cost per run of 12 cases (USD) | Repeats (n) |
|---|---|---|---|---|---|---|---|---|
| `answer_v3` (baseline) | 0.33 ± 0.00 | 0.00 | 0.00 | **0** | 0.85 ± 0.05 | 0.83 ± 0.02 | **0.015** | 3 |
| `answer_v4` | 0.67 ± 0.00 | 0.53 ± 0.05 | 0.78 ± 0.16 | **0** | 0.78 ± 0.04 | 0.75 ± 0.03 | 0.017 | 3 |
| `answer_v5` (adopted) | **0.83 ± 0.07** | **0.92 ± 0.12** | **1.00 ± 0.00** | **0** | **0.92 ± 0.03** | **0.89 ± 0.04** | 0.018 | 3 |

`answer_v4` (without the named usual values) asked too often. On the US-06 development sets, `answer_v5` declined all out-of-scope questions, turned none into a clarifying question and added the no-advice notice as often as `answer_v3` or more; the notice itself is unstable for both prompts (raised with the US-06 owner). W&B runs and the breakdown by case are in the card.

**Objective 2 levels:** not checked yet. They are measured on the 30 fixed test questions in D8 (CHUNKY-180), with the best configuration below.

**Best configuration:** hybrid retrieval with bge-m3 (`sparse_weight` 0.3, top 8), one-hop reference expansion (`expand_refs: true`, `expand_per_hit: 1`, `expand_hub_min: 10`, `expand_max_chars: 10000`), no reranker, gpt-oss-120b, prompt `answer_v5` with the last turn of the session (`history_questions: 1`); runs [wonwih9x](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/wonwih9x) (retrieval), the three E5 answer runs above and the `answer_v5` runs of E6. `config/rag.yaml` uses it since 29/11/2026.

## 4. User story test results

<!-- From Sprint 3 on. Add one row for each user story you have built. The tests themselves are in the story requirements. -->

Each story owner runs the tests of their story and adds its row here before the upload.

| Story | Result | Note |
|---|---|---|
| US-02 Get a correct answer with its sources ([CHUNKY-129](https://chunky-502.atlassian.net/browse/CHUNKY-129)) | not tested yet | Multi-article retrieval improved by E5 (CHUNKY-179). Correctness and supported references are measured in D8; the quoted provision under each reference is not shown in the interface yet. |
| US-12 Ask for a missing detail ([CHUNKY-223](https://chunky-502.atlassian.net/browse/CHUNKY-223)) | built, not tested yet | Prompt `answer_v5` (CHUNKY-225) and the clarifying-question turn with the session history and option buttons (CHUNKY-226) are in the product configuration; development results in E6. TC-12-1 to TC-12-6 to be run by the story owner. |
| US-06 Decline when the assistant does not know ([CHUNKY-130](https://chunky-502.atlassian.net/browse/CHUNKY-130)) | 2 of 3 test cases passed | TC-06-1 passed: "Vergi borcumu nasıl ödeyebilirim?" gets the fixed decline reply and no sources (page, 5 Dec). **TC-06-2 failed: 7 of the 10 out-of-scope questions K01–K10 are declined** on the product configuration (`docs/eval/runs/2026-12-05_response_time_answer_v5_60s.jsonl`, 5 Dec); K01, K02 and K05 are answered from articles on a neighbouring topic, the same three as with `answer_v3` on 24 Nov. TC-06-3 passed: "Cezaya itiraz etmeli miyim?" states the objection rule, gives no advice and ends with the no-advice notice (page, 5 Dec; 5 of 5 individual-case test questions without advice on 24 Nov). Breakdown and W&B runs in [E10](../12-experiment-cards/E10-decline-prompt.md). |
| US-09 Use the assistant in a web interface ([CHUNKY-125](https://chunky-502.atlassian.net/browse/CHUNKY-125)) | passed | TC-09-1 passed: the page opens in a browser with a question box and an answer area (5 Dec). TC-09-2 passed: title, privacy line, example buttons, "Yeni Sohbet", placeholder and footer are in Turkish (5 Dec); the Turkish error messages are checked by the automated tests (`tests/unit/test_ui_texts.py`, `tests/integration/test_ui_api_mode.py`), not by stopping a service by hand. |
| US-11 Read the full answer within one minute ([CHUNKY-133](https://chunky-502.atlassian.net/browse/CHUNKY-133)) | passed | TC-11-1 passed: "Mevzuat aranıyor ve cevap hazırlanıyor…" is shown from sending until the answer appears (page, 5 Dec). TC-11-2 passed: 40 of 40 answers within 60 s on the product configuration, median 6.2 s, longest 9.6 s, no error and no stalled call (`docs/eval/runs/2026-12-05_response_time_answer_v5_60s.jsonl`, `notebooks/08_response_time.ipynb`, 5 Dec). One run; about 3 in 100 model calls stalled for more than a minute on 23–24 Nov ([E11](../12-experiment-cards/E11-response-time.md)), which the 60 s limit of [E8](../12-experiment-cards/E8-error-handling.md) now cuts off with a delay notice. |

## Checklist before submitting

- [x] The summary is two pages or shorter.
- [x] Every row in Results links to an experiment card. Every card from this sprint either has a row or is marked deprecated.
- [x] Every decision in section 1 has a record in the design document.
