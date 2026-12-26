"""Sample mode: a small vector store that needs no embedding model, no Google Cloud and no language model.

The fixture in data/sample/ holds precomputed bge-m3 embeddings of 20 articles and of the first 3 questions of
the evaluation set (docs/eval/eval-set-v2.csv). `python -m chunky.ask --sample --no-llm` builds the vector store
from it and searches it with the same code as the full system (chunky.index.search).

Files of the fixture:
  chunks.jsonl       the 20 articles, copied from the full index
  embeddings.jsonl   {"chunk_id", "dense", "sparse"} per article
  questions.jsonl    {"id", "question", "expected_first", "dense", "sparse"} per question
  manifest.json      embedding model, revision and build date

To write the fixture again after a change of the texts, the chunks or the embedding model (needs the full index
and bge-m3):  python -m chunky.sample
"""

import csv
import json
from datetime import datetime

import numpy as np

from chunky.index import ROOT, load_config, load_index, read_jsonl, save_index, search

FIXTURE = ROOT / "data/sample"
STORE = ROOT / "index/sample"  # index/ is in .gitignore
EVAL_SET = ROOT / "docs/eval/eval-set-v2.csv"

# The first 3 questions of the evaluation set and the article each one should retrieve first (its gold article).
EXPECTED_FIRST = {"S02": "MUAYENE-m14", "S04": "SAĞLIK-m10", "S05": "SKUTER-m5"}

# 15 articles from the top results of the three questions (very long ones left out, to keep the printed prompt
# readable) and 5 articles on other subjects.
CHUNK_IDS = [
    "MUAYENE-m14", "MUAYENE-m8", "MUAYENE-gm1", "KTY-m67", "KTK-m34",
    "SAĞLIK-m10", "KTK-m82", "KTY-m153", "MUAYENE-m10", "KTY-m64",
    "SKUTER-m5", "SKUTER-m10", "SKUTER-m21", "SKUTER-m6", "SKUTER-m1",
    "KTK-m36", "KTK-m47", "KTK-m78", "KTY-m100", "KURS-m5",
]


def _pack(dense, sparse):
    """Embedding as JSON values; 6 decimals change a score by less than 0.0001."""
    return {"dense": [round(float(v), 6) for v in dense], "sparse": {str(t): round(float(w), 6) for t, w in sparse.items()}}


def _unpack(row):
    return np.array(row["dense"], dtype=np.float32), {int(t): w for t, w in row["sparse"].items()}


def _write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


class SampleEmbedder:
    """Stands in for index.Embedder: returns the precomputed embedding of a fixture question."""

    def __init__(self, questions):
        self.vectors = {q["question"]: _unpack(q) for q in questions}

    def encode(self, text):
        if text not in self.vectors:
            raise KeyError("The sample mode only knows the questions in data/sample/questions.jsonl.")
        return self.vectors[text]


def build_store(fixture=FIXTURE, out=None):
    """Build the sample vector store from the fixture.

    Args:
        fixture (Path): folder of the fixture.
        out (Path | None): folder the store is written to; None = STORE.

    Returns:
        tuple: the index as load_index returns it, the embedder for the fixture questions, and the questions.
    """
    out = out or STORE
    chunks = read_jsonl(fixture / "chunks.jsonl")
    vectors = {row["chunk_id"]: _unpack(row) for row in read_jsonl(fixture / "embeddings.jsonl")}
    manifest = json.loads((fixture / "manifest.json").read_text(encoding="utf-8"))
    dense, sparse = zip(*(vectors[c["chunk_id"]] for c in chunks))
    save_index(out, dense, sparse, chunks, manifest)
    questions = read_jsonl(fixture / "questions.jsonl")
    return load_index(out), SampleEmbedder(questions), questions


def write_fixture(embedder, index, cfg, fixture=FIXTURE):
    """Write the fixture from the full index; only the three questions are embedded.

    Args:
        embedder (Embedder): bge-m3.
        index (tuple): the full index from load_index.
        cfg (dict): config/rag.yaml.
        fixture (Path): folder the fixture is written to.
    """
    dense, sparse, payload = index
    row_of = {c["chunk_id"]: i for i, c in enumerate(payload)}
    with open(EVAL_SET, encoding="utf-8-sig", newline="") as f:
        first = [row for _, row in zip(range(3), csv.DictReader(f))]
    if [q["Question ID"] for q in first] != list(EXPECTED_FIRST):
        raise ValueError("The first 3 questions of the evaluation set changed: update EXPECTED_FIRST and CHUNK_IDS.")

    questions = []
    for q in first:
        expected, text = EXPECTED_FIRST[q["Question ID"]], q["Question"].strip()
        top = search(text, embedder, index, k=1, sparse_weight=cfg["retrieval"]["sparse_weight"])[0]
        print(f"{q['Question ID']}: full index returns {top[1]['chunk_id']} first ({top[0]:.4f}), expected {expected}")
        questions.append({"id": q["Question ID"], "question": text, "expected_first": expected, **_pack(*embedder.encode(text))})

    fixture.mkdir(parents=True, exist_ok=True)
    rows = [row_of[i] for i in CHUNK_IDS]
    _write_jsonl(fixture / "chunks.jsonl", [payload[i] for i in rows])
    _write_jsonl(fixture / "embeddings.jsonl",
                 [{"chunk_id": payload[i]["chunk_id"], **_pack(dense[i], sparse[i])} for i in rows])
    _write_jsonl(fixture / "questions.jsonl", questions)
    emb = cfg["embedding"]
    manifest = {"model": emb["model"], "revision": emb["revision"], "chunks": len(rows), "questions": len(questions),
                "built": datetime.now().isoformat(timespec="seconds")}
    with open(fixture / "manifest.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(manifest, indent=2) + "\n")
    print("Fixture written:", fixture)


if __name__ == "__main__":
    from chunky.index import Embedder

    config = load_config()
    e = config["embedding"]
    write_fixture(Embedder(e["model"], e["revision"], e["max_tokens"]), load_index(), config)
