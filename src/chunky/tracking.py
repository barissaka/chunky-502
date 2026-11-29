"""Experiment tracking: log one evaluation run to Weights & Biases, and estimate the LLM cost of a run.

Runs go to team "chunky-502", project "chunky-rag" (see README, "Tracking experiments (W&B)").
wandb is imported only when a run is logged, so the assistant itself does not depend on it.
"""

ENTITY = "chunky-502"
PROJECT = "chunky-rag"


def llm_cost(input_tokens, output_tokens, price_in, price_out):
    """Cost of LLM calls from their token counts.

    Args:
        input_tokens (int): total prompt tokens.
        output_tokens (int): total completion tokens (reasoning tokens included).
        price_in (float): USD per 1M input tokens.
        price_out (float): USD per 1M output tokens.

    Returns:
        float: cost in USD, rounded to 6 decimals.
    """
    return round(input_tokens / 1e6 * price_in + output_tokens / 1e6 * price_out, 6)


def log_run(name, group, config, summary, rows=None, job_type="eval", project=PROJECT, entity=ENTITY):
    """Log a finished evaluation run to W&B.

    Args:
        name (str): run name, e.g. "E4-bge-reranker-v2-m3-n30-k5".
        group (str): experiment the run belongs to, e.g. "E4-reranker".
        config (dict): the parameters of the run (models, revisions, k, ...).
        summary (dict): the metrics of the run (one number per key).
        rows (list[dict] | None): per-question results, logged as the table "per_question".
        job_type (str): kind of run, e.g. "retrieval-eval" or "rag-eval".
        project (str): W&B project.
        entity (str): W&B team.

    Returns:
        str: the URL of the run.
    """
    import wandb

    run = wandb.init(entity=entity, project=project, name=name, group=group, job_type=job_type,
                     config=config, reinit="finish_previous")
    run.summary.update(summary)
    if rows:
        columns = list(rows[0])
        run.log({"per_question": wandb.Table(columns=columns,
                                             data=[[_cell(r.get(c)) for c in columns] for r in rows])})
    url = run.url
    run.finish()
    return url


def _cell(value):
    """Make a value fit in a W&B table cell (lists become comma-separated text).

    Args:
        value: any value of a per-question row.

    Returns:
        the value, with lists and tuples joined into one string.
    """
    return ", ".join(map(str, value)) if isinstance(value, (list, tuple)) else value
