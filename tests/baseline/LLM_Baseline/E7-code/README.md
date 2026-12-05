# E7 code: DeepSeek V4.1 Flash on Evren, all six texts in context

Code used for experiment card `E7-deepseek-evren-longcontext.md`.

| File | Purpose |
|---|---|
| `run_evren.py` | Sends the questions to a model on the Evren LLM API and writes `results.jsonl` in the format `eval.py` reads. Standard library only. |
| `eval.py` | Scoring: citation metrics (rule-based) and LLM judge (DeepEval GEval, Claude). Same rubrics as E3; a failed judge call is retried up to 3 times. |
| `card_stats.py` | Computes the numbers on the experiment card from the result files. Makes no model calls. |
| `log_wandb.py` | Logs one W&B run for E7 and one for its baseline E3 from the score files (E7 was run before W&B was set up). Makes no model calls. |
| `prompts/evren_v1_system.txt` | System prompt evren_v1 (sha256 33d4134e90f647c6), identical to `SYSTEM` in `run_evren.py`. |

## Requirements

- Python 3.13 (on macOS with the python.org installer, run `Install Certificates.command` once)
- `pip install deepeval pandas anthropic` (only `eval.py` and `card_stats.py` need them)
- `EVREN_API_KEY` (Evren panel) and `ANTHROPIC_API_KEY` (judge) as environment variables. Never commit keys.

## Reproducing E7

```bash
# 1. Corpus: the six texts joined into one file with document headers
for f in corpus/*.txt; do echo "=== BELGE: $(basename "$f" .txt) ==="; cat "$f"; echo; done > mevzuat.txt

# 2. Generation (about 70 min; a re-run skips finished questions)
export EVREN_API_KEY="evren_llm_..."
python3 run_evren.py --list-models
caffeinate -i python3 run_evren.py --model deepseek-v4.1-flash --context mevzuat.txt --out results_deepseek.jsonl
#    In E7, S23 hit max_tokens 2000 and was re-run alone with --max-tokens 8000
#    after removing its line from results_deepseek.jsonl.

# 3. Scoring
export ANTHROPIC_API_KEY="sk-ant-..."
export DEEPEVAL_TELEMETRY_OPT_OUT=YES
python3 eval.py --results results_deepseek.jsonl --out scores_deepseek.csv

# 4. Card numbers (after adding failure_cause_manual to a copy of the scores)
python3 card_stats.py --scores scores_deepseek_etiketli.csv --results results_deepseek.jsonl

# 5. W&B (from the repository root, after `wandb login`; --dry-run first to compare with the card)
python tests/baseline/LLM_Baseline/E7-code/log_wandb.py --e7-scores scores_deepseek_etiketli.csv --dry-run
```

`trial_full_20.json` (evaluation set, same as E3) and `corpus/` are not included here.
