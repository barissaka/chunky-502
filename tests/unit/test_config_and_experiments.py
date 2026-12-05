"""Course rules for tracked experiments, checked on the repository files.

- config/rag.yaml holds only the product configuration (one value per setting, no parameter spaces).
- Every experiment card records the parameter space it tested and links its W&B runs.
- Improvements are measured against the baseline, with a link to the baseline's W&B run.
"""
import re
from datetime import date

import pytest

import helpers as H

pytestmark = pytest.mark.unit

PRODUCT_SECTIONS = {"corpus", "embedding", "vector_store", "retrieval", "generation"}
BASELINE_CARDS = ("E1-baseline.md", "E3-")      # RAG baseline and long-context baseline
# Sprint 3 cards written before W&B was set up. Remove a card from this list when its W&B links are added;
# the test then guards it (an XPASS in the report means: remove it now).
# changed: zehranur, CHUNKY-186. E4 and E5 removed: their forge.coreweave.com W&B links are accepted now.
# changed: ozge, CHUNKY-226. E6 removed: its Aim links the baseline card (E1).
# changed: Ekin Deniz Öztürk, CHUNKY-228. E7 removed: its run and the E3 baseline run are logged now.
NOT_YET_IN_WANDB = set()
SPRINT3_START = date(2026, 11, 18)          # W&B tracking is required from Sprint 3 on
# changed: zehranur, CHUNKY-186. was: wandb.ai links only; the team's W&B runs on CoreWeave (README, "Tracking experiments")
WANDB = re.compile(r"https://(?:wandb\.ai|api\.wandb\.ai|forge\.coreweave\.com/wandb)/\S+")


def test_rag_yaml_has_only_product_sections(cfg):
    assert set(cfg) <= PRODUCT_SECTIONS, f"not product configuration: {set(cfg) - PRODUCT_SECTIONS}"


def test_rag_yaml_has_one_value_per_setting(cfg):
    """A list or a range would be a parameter space; that belongs in an experiment card and W&B."""
    for section, values in cfg.items():
        assert isinstance(values, dict), section
        for key, v in values.items():
            assert v is None or isinstance(v, (str, int, float, bool)), \
                f"{section}.{key} = {v!r}: one value per setting (the tested range goes in the card / W&B)"


def test_rag_yaml_points_to_files_that_exist(cfg):
    assert (H.ROOT / "prompts" / f"{cfg['generation']['prompt']}.txt").exists()
    assert re.fullmatch(r"[0-9a-f]{40}", cfg["embedding"]["revision"]), "pin the Hugging Face commit"
    assert cfg["generation"]["temperature"] == 0


# ----------------------------------------------------------------------------- experiment cards
def _cards():
    if not H.CARDS_DIR.exists():
        return []
    return sorted(p for p in H.CARDS_DIR.glob("E*.md"))


def _card_date(text):
    m = re.search(r"^\|\s*(\d{4}-\d{2}-\d{2})\s*\|", text, re.M)
    return date.fromisoformat(m[1]) if m else None


def _params(xfail_missing_wandb=False):
    out = []
    for p in _cards():
        marks = ()
        if xfail_missing_wandb and p.stem in NOT_YET_IN_WANDB:
            marks = pytest.mark.xfail(reason="W&B links not added to this card yet", strict=False)
        out.append(pytest.param(p, marks=marks, id=p.stem))
    return out or [pytest.param(None, marks=pytest.mark.skip("no cards"), id="none")]


cards = pytest.mark.parametrize("card", _params())
cards_wandb = pytest.mark.parametrize("card", _params(xfail_missing_wandb=True))


@cards
def test_card_has_date_author_status(card):
    text = card.read_text(encoding="utf-8")
    assert _card_date(text), "first table row must be | Date | Author(s) | Status |"
    assert re.search(r"\|\s*(planned|running|completed|deprecated)\s*\|", text, re.I)


@cards
def test_card_records_the_parameter_space(card):
    text = card.read_text(encoding="utf-8")
    assert "| Parameter | Values or range tested | Best value |" in text
    assert re.search(r"\*\*Search method and runs:\*\*", text)


@cards_wandb
def test_card_from_sprint_3_on_links_its_wandb_runs(card):
    text = card.read_text(encoding="utf-8")
    if _card_date(text) < SPRINT3_START:
        pytest.skip("Sprint 2 card: W&B was not used yet")
    setup = text.split("**Setup:**", 1)[1].split("**Design:**", 1)[0]
    assert WANDB.search(setup), "Setup must link the W&B project, sweep or run"


@cards_wandb
def test_card_other_than_the_baseline_links_the_baseline_run(card):
    """Improvements are measured against the baseline (E1, or E3 for long-context runs), with its W&B run."""
    text = card.read_text(encoding="utf-8")
    if card.stem.startswith(("E1-", "E3-")) or _card_date(text) < SPRINT3_START:
        pytest.skip("baseline card or Sprint 2 card")
    assert any(b in text for b in BASELINE_CARDS), "link the baseline card (E1-baseline.md or E3-…)"
    assert len(WANDB.findall(text)) >= 2, "link both this experiment's runs and the baseline W&B run"
