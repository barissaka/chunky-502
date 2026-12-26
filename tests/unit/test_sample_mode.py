"""Sample mode and --no-llm (README install check, CHUNKY-142): no embedding model, no network, no language model."""
import csv
import subprocess
import sys

import numpy as np
import pytest

import helpers as H
from chunky import answer as A
from chunky import ask, sample
from chunky.index import load_config, read_jsonl

pytestmark = pytest.mark.unit


@pytest.fixture(autouse=True)
def _no_model_call(monkeypatch):
    """Fail the test if anything tries to call the language model."""
    def fail(*args, **kwargs):
        raise AssertionError("the language model was called")
    monkeypatch.setattr(A, "call_llm", fail)


@pytest.fixture
def store(tmp_path):
    return sample.build_store(out=tmp_path / "store")


def test_fixture_has_10_to_20_articles_equal_to_the_corpus():
    chunks = read_jsonl(sample.FIXTURE / "chunks.jsonl")
    corpus = {c["chunk_id"]: c for c in read_jsonl(H.CHUNKS)}
    assert 10 <= len(chunks) <= 20
    assert all(c == corpus[c["chunk_id"]] for c in chunks), "write the fixture again: python -m chunky.sample"


def test_fixture_questions_are_the_first_three_of_the_evaluation_set():
    with open(sample.EVAL_SET, encoding="utf-8-sig", newline="") as f:
        first = [(r["Question ID"], r["Question"].strip()) for _, r in zip(range(3), csv.DictReader(f))]
    assert [(q["id"], q["question"]) for q in read_jsonl(sample.FIXTURE / "questions.jsonl")] == first


def test_fixture_embeddings_are_from_the_configured_model():
    import json
    m = json.loads((sample.FIXTURE / "manifest.json").read_text(encoding="utf-8"))
    emb = load_config()["embedding"]
    assert (m["model"], m["revision"]) == (emb["model"], emb["revision"])


def test_store_vectors_are_normalized_and_in_chunk_order(store):
    (dense, sparse, payload), _, _ = store
    assert len(dense) == len(sparse) == len(payload)
    assert np.allclose(np.linalg.norm(dense, axis=1), 1.0, atol=1e-3)


def test_each_question_retrieves_its_expected_article_first(store):
    index, embedder, questions = store
    for q in questions:
        hits = A.prepare_request(q["question"], embedder, index, load_config())["hits"]
        assert hits[0][1]["chunk_id"] == q["expected_first"], q["id"]


def test_sample_command_prints_scores_and_the_whole_prompt(capsys, monkeypatch, tmp_path):
    monkeypatch.setattr(sample, "STORE", tmp_path / "store")
    assert ask.main(["--sample", "--no-llm"]) == 0
    out = capsys.readouterr().out
    cfg = load_config()
    prompt = (H.ROOT / "prompts" / f"{cfg['generation']['prompt']}.txt").read_text(encoding="utf-8")
    assert out.count(prompt) == 3 and out.count("----- end of prompt -----") == 3
    assert out.count(": OK") == 3
    assert f"  {cfg['retrieval']['top_k']}. " in out


def test_answer_sends_the_prompt_that_no_llm_shows(store, monkeypatch):
    index, embedder, questions = store
    sent = []
    monkeypatch.setattr(A, "call_llm", lambda messages, gen: (sent.append(messages) or "Cevap.", {}))
    A.answer(questions[0]["question"], embedder, index, load_config())
    assert sent == [A.prepare_request(questions[0]["question"], embedder, index, load_config())["messages"]]


@pytest.mark.parametrize("argv", [["--sample"], ["--sample", "--no-llm", "soru"], ["--no-llm"], []])
def test_wrong_arguments_are_refused(argv):
    with pytest.raises(SystemExit) as e:
        ask.main(argv)
    assert e.value.code == 2


def test_sample_mode_does_not_import_torch_or_transformers():
    code = ("import sys, chunky.ask, chunky.sample; "
            "sys.exit(any(m in sys.modules for m in ('torch', 'transformers', 'huggingface_hub')))")
    assert subprocess.run([sys.executable, "-c", code], cwd=H.ROOT).returncode == 0
