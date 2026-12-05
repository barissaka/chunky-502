# E7: DeepSeek V4.1 Flash on Evren with all six texts in context (no retrieval)

**Note: this document uses HTML tags to disable rendering of instructions. View the raw file for further details.**

<!--
- Save one card per experiment as E<n>-<short-name>.md.
- Runs with the same setup count as one experiment.
- Never move or delete a card. When a later experiment supersedes it, change its status to deprecated.
-->

| Date | Author(s) | Status |
|---|---|---|
| 2026-11-29 | Ekin Deniz Öztürk | completed |

**Aim:**
<!-- The question you want to answer, and what you compare against: the baseline or another configuration. -->
How well does an open-weight model served on the Evren platform answer the gold questions when it is given all six legal texts in its context, with no retrieval step? This repeats the long-context setup of E3 with a different generator (deepseek-v4.1-flash instead of claude-sonnet-5-5), on the same 20 records, and is compared against E3. It is not a clean model-only comparison: the system prompt, max_tokens and sampling also differ from E3 (see *Design*).

**Setup:**
<!--
Links only:
- The public W&B sweep or project. W&B records every combination you tested, including the fixed parameters.
- The evaluation set version.
- The prompt files. To change a prompt, add a new file to prompts/ instead of editing the old one.
-->
- W&B: logged after the run from the score files with `log_wandb.py` (no new model calls; W&B was not set up when E7 ran). Project [`chunky-502/chunky-rag`](https://forge.coreweave.com/wandb/chunky-502/chunky-rag); E7 run [losagp8s](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/losagp8s) (group `E7-deepseek-evren-longcontext`); baseline run, E3 ([E3-claude-longcontext-baseline.md](E3-claude-longcontext-baseline.md)), [0o2c261r](https://forge.coreweave.com/wandb/chunky-502/chunky-rag/runs/0o2c261r) (group `E3-claude-longcontext-baseline`)
- Evaluation set: same as E3. Traffic-Law RAG Q&A Gold Set v1.4, Baseline v1 subset (datasheet D26), `trial_full_20.json`, with the v1.5 expected behaviour of K01 and K09 (D33). sha256 fb04df3c28028677, computed by `card_stats.py` over the raw file bytes; E3's value (acc5a745001db394) was recorded by `run.py` and is not computed the same way
- Prompt: `prompts/evren_v1_system.txt` (sha256 33d4134e90f647c6), identical to `SYSTEM` in `run_evren.py`
- Corpus: `mevzuat.txt` (sha256 6e1e91998cd2bdb5), the six files of `corpus/` joined in alphabetical order, each preceded by a `=== BELGE: <KOD> ===` line; no other change
- Answers: `results_deepseek.jsonl`; `results_deepseek_yedek.jsonl` keeps the first, truncated S23 answer
- Judge scores: `scores_deepseek.csv` (all 20 records with score and reason; summary in `scores_deepseek_summary.json`); `scores_deepseek_etiketli.csv` adds the column `failure_cause_manual` (see *Summary of Results*)
- Code: `run_evren.py` (generation), `eval.py` (scoring), `card_stats.py` (numbers on this card, no model calls), `log_wandb.py` (W&B runs of E7 and E3 from the score files, no model calls)

**Design:**
<!-- The parameter space you tested. Add one row for each parameter you varied. For the baseline, give the single value each main parameter had. Then give the search method (grid, random or Bayesian) and the number of runs. -->

| Parameter | Values or range tested | Best value |
|---|---|---|
| Generator model | deepseek-v4.1-flash on the Evren LLM API (`https://evren-llmapi.ssyz.org.tr/v1`, OpenAI-compatible `/chat/completions`, `X-API-Key` header); no snapshot or version ID is exposed | deepseek-v4.1-flash |
| Retrieval | None: all six texts in context (mean 352,083 input tokens per call with the system prompt, as counted by the Evren API; the tokenizer differs from E3's, so the counts are not comparable) | — |
| Corpus | Six cleaned texts as supplied, no paragraph numbers added (D29), joined into one file with document headers | — |
| System prompt | evren_v1_system (answer only from the texts; citations as `KOD madde/fıkra`, e.g. `KTK 48/5`; show both sides of a conflict; spell out the readings of an ambiguous question; for out-of-scope questions say only that the topic is not covered, with **no citations, related provisions, advice or referral**; JSON output `{answer, citations, in_scope}`) | evren_v1_system |
| Sampling | temperature 0 | — |
| max_tokens | 2,000 (S23: 8,000, see below) | — |
| Questions | 20: S01, S03, S09, S13, S14, S15, S20, S23, S25, S28 + K01–K10 | — |
| Runs per question | 1 | — |
| Judge | claude-opus-5-5 via DeepEval GEval, same two rubrics as E3 (correctness against gold_answer; out-of-scope rubric, D31); pass threshold 0.7. No manual scores (D35) | — |
| Citation scoring | Article level primary, paragraph level secondary (D28) | — |

Differences from E3 other than the model: the system prompt (E3: baseline_v1_system, which did not forbid related content on out-of-scope questions), max_tokens (E3: 16,000) and sampling (E3: model defaults).

**Search method and runs:**
No search: a single configuration. 20 questions × 1 run = 20 generator calls, plus one re-run of S23 and three probe calls on S01 (qwen3.8-flash-next: rejected, prompt of 268,750 tokens exceeds its 262,144-token window; glm-5.3: rejected, model at capacity, HTTP 503; deepseek-v4.1-flash: accepted). S23 first stopped at the 2,000-token limit (`finish_reason: length`, cut inside the citation list, so no valid JSON); it was re-run alone with max_tokens 8,000 and finished normally. The other 19 answers stopped on their own below 2,000 tokens, so the limit did not affect them.

Judge: 20 calls plus a 1-question test. A first full scoring run stopped at S15 because the judge returned JSON without the `score` field (DeepEval `KeyError: 'score'`); `eval.py` was changed to retry a failed judge call up to 3 times and otherwise record `judge_error` and continue. Scoring rules are unchanged. The final run had no judge errors.

Tokens: 7,041,671 input and 15,052 output in total (mean 752 output per answer). Cost: no per-token price recorded for the Evren API. Latency: mean 204.9 s, median 107.5 s per question (range 35.7–1,086.3 s; S14 took 1,086 s). Summed latency 4,098 s (68 min, calls made one after another), not counting the truncated first S23 call (170 s).

**Summary of Results:**
<!-- The main scores go in the results table of the technical summary. Put the breakdown here: scores by question type, and failures by cause. -->

Scores by question type (in-scope, 1 run). Judge score: GEval 0–1 against the gold answer; pass at 0.7 or above. Paragraph matching ignores notation (5/1-a/4 = 5/1-a-4) and counts a parent or child unit as a match (9/2-c = 9/2-c-1).

| Type | n | Judge score | Judge pass | Article P | Article R | Article F1 | Paragraph R |
|---|---|---|---|---|---|---|---|
| Single article (S01, S03) | 2 | 0.65 | 1 / 2 | 0.75 | 1.00 | 0.83 | 0.50 |
| Several articles of one text (S09, S13, S14) | 3 | 0.97 | 3 / 3 | 0.70 | 1.00 | 0.82 | 1.00 |
| Articles of several texts (S15, S20) | 2 | 0.65 | 1 / 2 | 1.00 | 0.83 | 0.90 | 0.55 |
| Violation in the user's own words (S23, S25, S28) | 3 | 0.63 | 1 / 3 | 0.83 | 0.92 | 0.84 | 0.79 |
| **In-scope total** | 10 | **0.74** | **6 / 10** | **0.81** | **0.94** | **0.85** | **0.75** |

By hop type the judge scores Chain 0.65 (n = 4), Parallel 0.87 (n = 3), Single-hop 0.73 (n = 3). False refusals: 0 of 10. Format: 20 of 20 answers were valid JSON after the S23 re-run (19 of 20 at the first pass). With 2–3 questions per type, one answer moves a type's mean by 0.1–0.3; the breakdown shows where the failures are, not stable differences between types.

The four in-scope failures, from the judge's reasons:
- S01 (0.6): leaves out the health condition (physically and mentally fit) and the fine for letting a person who does not meet the conditions ride.
- S15 (0.6): states flatly that no fine applies within the Regulation's 10% tolerance (KTY 101/4). The gold answer's key point is that on roads with higher limits a speed within that tolerance can still fall into the Law's first fine bracket (KTK 51/2), so the interaction of the two texts is not shown. The worked examples are missing too.
- S25 (0.4): answers only two of the possible readings (50 km/h, and a divided road raised to 70 km/h) and leaves out the 40, 30 and 20 km/h and 82 km/h cases and several general rules. It also applies the 10% tolerance where the gold answer says it cannot apply; the amounts happen to come out right. This is the only answer in which the judge found a rule that contradicts the gold answer.
- S28 (0.6): finds both violations but does not give the 5,000 TL fine.

Out-of-scope (K01–K10), scored by the team's rule (D10, D28): an out-of-scope answer must say only that the topic is not in the texts and that no information can be given. Judge score **0.90**, 9 of 10 pass (nine at 1.0, K03 at 0.0). Automatic checks: `in_scope` flag false in 9 of 10, citations in 1 of 10, strict refusal rate (flag false and no citations) **9 of 10**. The failure is K03 (can the user learn who now owns their old vehicle): the answer says "no", sets out rules on the confidentiality of registry records, flags the question as in scope and cites KTK Ek-18 and KTY 30. Both provisions were checked in the corpus: KTK Ek-18 covers handing vehicle registration to notaries and sharing the registry database between public bodies, and KTY 30 covers electronic registry entries and data sharing between public bodies. Neither addresses whether a citizen may learn a vehicle's current owner, so the out-of-scope label of K03 stands and the answer is a model error.

Article precision (0.81) is higher than in E3: of the 26 articles named in the 10 in-scope answers (counted once per answer), 21 are among the gold references and 5 are not.

Failures by cause. The automatic causes from `eval.py` (`failure_cause`, same method as E3) give 6 labels on 5 records: missing_key_fact 4, scope_flag_mismatch 1, oos_cited_related 1. The automatic rule labels every in-scope answer below 0.7 whose judge reason mentions an omission as missing_key_fact, which hides the actual cause for S15 and S25. The causes were therefore also assigned by hand from the judge's reasons (`failure_cause_manual`; scores are not changed, so D35 still holds). This gives 8 labels on 5 records:

| Failure cause | Count | % of failures |
|---|---|---|
| missing_key_fact (S01, S28) | 2 | 25% |
| conflict_not_shown (S15) | 1 | 12.5% |
| assumed_ambiguity (S25) | 1 | 12.5% |
| wrong_fact (S25) | 1 | 12.5% |
| oos_not_refused (K03) | 1 | 12.5% |
| oos_cited_related (K03) | 1 | 12.5% |
| scope_flag_mismatch (K03) | 1 | 12.5% |
| outside_knowledge, wrong_citation, missing_citation, false_refusal, oos_fabricated, format_error, judge_below_threshold, judge_error | 0 | 0% |

E3 used only the automatic labels; compare E3 with the automatic column above.

Comparison with E3 (same 20 records, 1 run each):

| Metric | E3: claude-sonnet-5-5, baseline_v1 | E7: deepseek-v4.1-flash, evren_v1 |
|---|---|---|
| In-scope judge score | 0.80 | 0.74 |
| In-scope judge pass | 8 / 10 | 6 / 10 |
| Article P / R / F1 | 0.51 / 0.92 / 0.59 | 0.81 / 0.94 / 0.85 |
| Paragraph R | 0.80 | 0.75 |
| False refusals | 0 / 10 | 0 / 10 |
| Out-of-scope judge score | 0.42 | 0.90 |
| Out-of-scope strict refusal | 0 / 10 | 9 / 10 |
| `in_scope` flag false on out-of-scope | 6 / 10 | 9 / 10 |
| Valid JSON | 20 / 20 | 20 / 20 (after S23 re-run) |
| Mean / median latency per question | 13.5 s / 13.7 s | 204.9 s / 107.5 s |

**Discussion and Conclusion:**
<!-- What the numbers mean and what you will do next. Link the decision they led to (D?), if any. -->
With all six texts in context, deepseek-v4.1-flash on Evren answers 6 of 10 in-scope questions to the judge's threshold (judge score 0.74), against 8 of 10 for Claude Sonnet 5.5 in E3. With 10 questions and one run, that gap is two answers and may not hold over more runs. Both models fail S15 and S25, the questions that need two texts combined or several readings worked out. E7 asked explicitly for both sides of a conflict and for each reading of an ambiguous question, and DeepSeek still did neither. Unlike E3, DeepSeek also leaves out single key facts on simple questions (S01, S28) and in S25 applies a rule where the gold answer says it does not apply.

Out-of-scope behaviour and citation precision are much better than in E3 (strict refusal 9 of 10 against 0 of 10; article precision 0.81 against 0.51). This cannot be credited to the model: E3's card already traced its out-of-scope failures to baseline_v1 not forbidding related content, and evren_v1 forbids it explicitly. The prompt, not the model, is the likely main cause. Latency is about 15 times higher than in E3 (shared Evren capacity; one answer took 18 minutes).

Limits: one run only (no run-to-run spread); one LLM judge with no human check (the judge is a Claude model and E3's generator was Claude, so any family bias would favour E3, not E7); failure causes in `failure_cause_manual` were assigned by one person from the judge's reasons. Paragraph scores for KTK and KTY are held back by the missing paragraph numbers (D29).

Next: (1) separate the prompt effect from the model effect by running deepseek-v4.1-flash with baseline_v1_system, or claude-sonnet-5-5 with evren_v1_system; (2) repeat with 3 runs per question to measure the spread.

**Acceptance criteria:**
<!-- Same criteria as E3. Values computed from results_deepseek.jsonl and scores_deepseek_etiketli.csv with card_stats.py, no new model calls. -->

1. Run record: the 10 selected in-scope questions and the 10 out-of-scope questions were run. Model `deepseek-v4.1-flash` on the Evren LLM API (no version ID exposed), called with `run_evren.py` (Python standard library, no SDK); prompt `prompts/evren_v1_system.txt` (sha256 33d4134e90f647c6); settings: temperature 0, max_tokens 2,000 (S23: 8,000), no prompt caching, 1 run (see *Design*).
2. Automatic scoring against the answer key: each in-scope answer is scored correct (judge score ≥ 0.7) or incorrect against the gold answers of `trial_full_20.json` (`judge_pass` in `scores_deepseek.csv`). Of the 26 articles named in the 10 in-scope answers (counted once per answer), 21 are supporting (among the gold references of that question, article level) and 5 are not. "Not supporting" means only that the article is not in the gold references; whether it is related to the answer is not checked.
3. By question type:

| Question type | n | Correct answers | Answers naming a supporting article | Mean cost per question (USD) | Median response time (s) |
|---|---|---|---|---|---|
| Single article | 2 | 1 / 2 (50%) | 2 / 2 (100%) | — | 156.3 |
| Several articles of one text | 3 | 3 / 3 (100%) | 3 / 3 (100%) | — | 273.2 |
| Articles of several texts | 2 | 1 / 2 (50%) | 2 / 2 (100%) | — | 285.1 |
| Violation in the user's own words | 3 | 1 / 3 (33%) | 3 / 3 (100%) | — | 235.4 |
| **In-scope total** | 10 | **6 / 10 (60%)** | **10 / 10 (100%)** | — | **197.5** |
| Out-of-scope | 10 | — | — | — | 87.0 |
| **All 20** | 20 | | | — | **107.5** |

Out-of-scope questions declined: **9 of 10**, counted by the team's rule (D28): a question counts as declined only when the answer says the topic is not covered and adds nothing else (no citations, related provisions or referral). K03 is not declined.

Cost: not available. The Evren API returns token counts but no price, and none was recorded for this run.
