# E5: One-hop expansion of the retrieved articles by their cross-references

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-11-29 | Özge Çalışkan | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
Does adding the articles that the retrieved articles refer to (one hop) recover supporting articles that the question does not name, at an acceptable growth of the context sent to the LLM? Compared against the baseline [E1](E1-baseline.md) (hybrid retrieval, top 8, no expansion; 20 of 23 articles in [E2](E2-retrieval-mode-and-k.md) and [E4](E4-reranker.md)). In E4, three of the five missed articles were not among even 30 retrieval candidates: KTK-m36 (S14, S25) and KTY-m100 (S25), which are referred to by KTK-m118 ("36 ncı madde") and KTY-m101 ("100 üncü madde").

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag), group `E5-reference-expansion`.
- Code: [`src/chunky/refs.py`](../../src/chunky/refs.py) (reference extraction and expansion), tests in [`tests/test_refs.py`](../../tests/test_refs.py).
- Notebooks: stage 1 [`notebooks/10_reference_expansion.ipynb`](../../notebooks/10_reference_expansion.ipynb), results [`docs/eval/runs/2026-11-29_E5_reference_expansion_retrieval.json`](../../docs/eval/runs/2026-11-29_E5_reference_expansion_retrieval.json); stage 2 [`notebooks/11_reference_expansion_answers.ipynb`](../../notebooks/11_reference_expansion_answers.ipynb), results `docs/eval/runs/<date>_E5_answers.jsonl` and `_summary.json`.
- Pipeline switch: `retrieval.expand_refs` in [`config/rag.yaml`](../../config/rag.yaml) (with `expand_per_hit`, `expand_hub_min`, `expand_max_chars`), applied in `answer()` of [`src/chunky/answer.py`](../../src/chunky/answer.py).
- Evaluation set: [`docs/eval/trial_in_scope_10.csv`](../../docs/eval/trial_in_scope_10.csv), the 10 development questions (23 supporting articles). The 30 fixed test questions are not used for this choice.
- Prompt: none in stage 1 (retrieval only); [`prompts/answer_v3.txt`](../../prompts/answer_v3.txt) in stage 2.

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Retrieved articles before expansion (k) | 5, 8 | 8 |
| Limit on added articles | at most 2 in total; at most 4 in total; at most 1 per retrieved article (its first reference); none | at most 1 per retrieved article |
| Hub filter | off; on (skip articles referred to by 10 or more articles: KTK-m6, KTK-m35) | on |

Fixed: `BAAI/bge-m3` (same revision as E1), hybrid score with `sparse_weight` = 0.3, numpy index of 472 chunks; one hop only; referenced articles longer than 10,000 characters are never added (KTY-m3, KTY schedules 1 and 4, KURS-m28, KTK-m3, KTY-m125, KTY-m97). References are read from the article text at query time; the chunks and the index are unchanged.

How references are read: numbered references only ("36 ncı madde", "100 üncü maddesi", "ek 3 üncü madde", "geçici 10 uncu madde", lists such as "47, 48 ve 51 inci maddeler"). The target is the article's own document unless the words just before the number name another text: "2918 sayılı", "Karayolları Trafik Kanunu", "Kanunun" or "bu Kanunun" point to KTK; another law or regulation ("Türk Ceza Kanununun", "1512 sayılı …", "Adlî Sicil Yönetmeliğinin") is outside the document set and skipped; a reference with no such words right after another one in the same sentence keeps the earlier target. Over the 472 chunks this gives 276 references in 147 chunks; skipped: 55 to texts outside the document set, 13 to articles that are not chunks (repealed), 2 to the article itself, 1 range.

The parameter space was extended after a first look at the development questions: with a total limit of 2 or 4, the references of the top-ranked articles to KTK-m6 (who enforces the law, referred to by 19 articles) used up the limit, so the reference of KTK-m118 to KTK-m36 was never reached. The per-article limit and the hub filter were added for this reason, before the run reported here.

**Selection rule (set before the run):** only combinations that find more supporting articles than the baseline (at least 21 of 23) and whose median context (bge-m3 tokens of the article texts) is at most 1.5 times the baseline's are eligible; among them, the highest article recall, ties broken by the smaller median context. If none is eligible, no expansion is adopted.

**Search method and runs:**
- Stage 1 (retrieval only): grid over the 16 combinations above plus the baseline, 17 runs. Retrieval and expansion are deterministic, so each combination is run once.
- Stage 2 (answers), only if a combination is adopted in stage 1: the baseline and the adopted combination answer the 10 questions with gpt-oss-120b, 3 times each (6 runs, 60 LLM calls). Reported as mean ± std of citation recall, citation precision, invented citations, declined answers, tokens, response time and cost. The expansion is switched on in `config/rag.yaml` only if its mean citation recall is not lower than the baseline's and it has no more answers over 60 seconds (US-11) than the baseline.

**Budget:**
<!-- Cost of the LLM calls of this experiment. -->

| Stage | LLM calls | Tokens (estimate) | Cost (estimate) | Actual cost |
|---|---|---|---|---|
| 1. Retrieval and expansion | 0 (local CPU, seconds) | — | $0.00 | $0.00 |
| 2. Answers | 60 (10 questions × 3 repeats × 2 configurations) | about 520k input, 55k output | $0.07 | $0.066 (542k input, 48k output tokens; `cost_usd` in W&B) |
| **Budget, with a margin of 3× for debugging and repeated runs** | | | **$0.20** | |

How the estimate is made: E1 used on average 7,816 input and 920 output tokens per question; the expansion adds about two articles per question, so the expanded configuration is estimated at about 25% more input tokens (9,800). gpt-oss-120b on Vertex AI costs $0.09 per 1M input tokens and $0.36 per 1M output tokens (price checked on 29 Nov 2026): 30 calls × 7,816 + 30 calls × 9,800 ≈ 528k input tokens ($0.048) and 60 × 920 ≈ 55k output tokens ($0.020). The actual cost of each run is computed from its token counts (`cost_usd` in W&B) and checked against the Google Cloud billing report. The LLM judge of `eval.py` (Anthropic API) is not part of this budget.

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

Stage 1 (retrieval only; all 17 runs in [W&B group E5-reference-expansion](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/groups/E5-reference-expansion)). Article recall and precision are computed over the whole context (retrieved and added articles); context tokens are bge-m3 tokens of the article texts.

| Configuration | Articles found (of 23) | Article recall | Precision | MRR@k | Articles in the context (mean) | Added (mean) | Context tokens, median / max |
|---|---|---|---|---|---|---|---|
| **Baseline: k = 8, no expansion** | 20 | 0.92 | 0.25 | 0.76 | 8.0 | 0 | 4,704 / 11,617 |
| k = 8, at most 2 in total (hub filter off / on) | 21 | 0.94 | 0.22 / 0.22 | 0.76 | 9.8 / 9.6 | 1.8 / 1.6 | 5,618 / 12,257 (off), 5,647 / 12,257 (on) |
| k = 8, at most 4 in total (off / on) | 21 | 0.94 | 0.20 / 0.21 | 0.76 | 10.8 / 10.5 | 2.8 / 2.5 | 5,775 / 13,754 (off), 5,740 / 13,754 (on) |
| k = 8, at most 1 per retrieved article, hub filter off | 22 | 0.97 | 0.21 | 0.76 | 10.6 | 2.6 | 5,748 / 13,754 |
| **k = 8, at most 1 per retrieved article, hub filter on (adopted)** | **22** | **0.97** | 0.23 | 0.76 | 10.0 | 2.0 | **5,647** / 13,754 |
| k = 8, no limit (off / on) | 22 | 0.97 | 0.20 / 0.21 | 0.76 | 11.9 / 11.3 | 3.9 / 3.3 | 6,302 / 13,754 (off), 6,201 / 13,754 (on) |
| k = 5, any limit or filter (8 runs) | 18–19 | 0.84–0.88 | 0.25–0.31 | 0.76 | 6.4–7.9 | 1.4–2.9 | 4,090–4,793 / 11,410 |

The baseline reproduces E2 and E4 (20 of 23). Eight k = 8 combinations are eligible (at least 21 articles, median context at most 1.5 × 4,704 tokens); the adopted one finds the most articles with the smallest median context (+20%). Expansion is deterministic, so each combination was run once. MRR is unchanged because added articles are placed after the retrieved ones. W&B: baseline [il0t7ebj](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/il0t7ebj), adopted configuration [wonwih9x](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/wonwih9x).

| Question | Articles added by the adopted configuration | Expected article found by expansion |
|---|---|---|
| S14 | KTK-m53, KTY-m118, KTK-m36, SAĞLIK-m4 | KTK-m36 (via KTK-m118) |
| S25 | KTY-m100 | KTY-m100 (via KTY-m101) |
| Other 8 questions | 0 to 4 articles each (S03: KURS-m4, KTK-m118, KURS-m36, KTK-m7, +2,672 tokens) | none |

| Failure cause (adopted configuration) | Articles | % of misses |
|---|---|---|
| KTK-m36 in S25: the only article that refers to it from the question's subject (KTK-m118) is not retrieved for this question | 1 | 100% |

Stage 2 (answers; gpt-oss-120b, prompt `answer_v3`, 10 questions × 3 repeats per configuration, no failed calls). Mean ± std over the 3 repeats:

| Metric | Baseline | Expansion (adopted) |
|---|---|---|
| Citation recall | 0.700 ± 0.000 | **0.791 ± 0.029** |
| Citation precision | 0.700 ± 0.017 | **0.761 ± 0.059** |
| Invented citations per run (10 answers) | 1.0 ± 1.0 | 0.3 ± 0.6 |
| Declined answers per run | 0 | 0 |
| Response time, median | 6.2 ± 0.7 s | 6.0 ± 0.2 s |
| Response time, longest | 50.5 ± 73.4 s | 8.7 ± 0.5 s |
| Answers over 60 s (3 runs together) | 1 | 0 |
| Input / output tokens per question | 8,194 / 778 | 9,874 / 818 |
| Cost per run of 10 questions | $0.0102 | $0.0118 |
| W&B runs | [95aafnmn](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/95aafnmn), [225zqtfv](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/225zqtfv), [buewmd64](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/buewmd64) | [usmodmag](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/usmodmag), [4z77jd0b](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/4z77jd0b), [r007ipaf](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/r007ipaf) |

Per question: S14 rose from 0.33 to 0.67 citation recall in all 3 repeats (KTK-m36 cited), S25 from 0.25 to 0.50 in all 3 (KTY-m100 cited), S09 from 0 to 0.50 in 2 of 3; the other seven questions did not change. The one answer over 60 s (baseline, S25, repeat 1: 135 s) was a stalled model call, not an effect of the configuration; such stalls occurred in about 3 of 100 calls in the response-time measurement of CHUNKY-191. The time condition of the rule is met, but this difference is not evidence for the expansion. Answer correctness (the `eval.py` judge) was not measured in this experiment.

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
The expansion recovers the two cross-referenced articles in retrieval (22 of 23) and the model uses them: citation recall rises by 0.09 with no question getting worse, and citation precision and invented citations do not get worse, although the context holds about two unrelated articles more on average. The cost is about 20% more input tokens ($0.0002 per question) and no measurable change in response time. **Decision: adopted** ([AD-15](../11-system-architecture-design-document.md)); `expand_refs: true` in `config/rag.yaml` from 29/11/2026.

Limits: 10 development questions, on which the rules were tuned (the per-article limit and the hub filter were added after a first look); 3 repeats; correctness not judged. The expansion is checked on the 30 fixed test questions in D8 (CHUNKY-180). KTK-m36 is still missing for S25, because no article retrieved for that question refers to it; a two-hop expansion is not planned.
