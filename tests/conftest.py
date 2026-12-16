"""Common fixtures for the Chunky tests.

Run all fast tests:            pytest
Run also the live tests:       pytest --live      (bge-m3 weights + `gcloud auth application-default login`)
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pytest
import yaml

sys.path[:0] = [str(p) for p in (
    __import__("pathlib").Path(__file__).resolve().parent,            # tests/ -> helpers
)]
import helpers as H  # noqa: E402

for p in (H.ROOT / "src", H.ROOT / "src" / "ui", H.ROOT / "tests" / "baseline"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def pytest_addoption(parser):
    parser.addoption("--live", action="store_true", help="also run tests that call bge-m3 and Vertex AI")


def pytest_collection_modifyitems(config, items):
    live = config.getoption("--live") or os.environ.get("CHUNKY_LIVE") == "1"
    skip_live = pytest.mark.skip(reason="live test: run with --live (needs bge-m3 and a Google Cloud login)")
    for item in items:
        if "live" in item.keywords and not live:
            item.add_marker(skip_live)


# ----------------------------------------------------------------------------- files
def _need(path):
    if not path.exists():
        pytest.skip(f"{path.relative_to(H.ROOT)} is not in this checkout (data/ and index/ are not committed)")
    return path


@pytest.fixture(autouse=True)
def _interaction_log_in_tmp(tmp_path, monkeypatch):
    """Send the interaction log (US-13) of every test to a temporary file.

    added: zehranur, CHUNKY-222. The chat page writes each turn to logs/interaction-log.jsonl; without this,
    the UI tests would add their stand-in questions to the operator's real log.
    """
    monkeypatch.setenv("CHUNKY_LOG_PATH", str(tmp_path / "interaction-log.jsonl"))


@pytest.fixture(scope="session")
def cfg():
    return yaml.safe_load(H.CONFIG.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def documents():
    return yaml.safe_load(_need(H.DOCS_YAML).read_text(encoding="utf-8"))["documents"]


@pytest.fixture(scope="session")
def chunks():
    """Chunks of the built index (falls back to data/chunks when the index is missing)."""
    path = H.INDEX_DIR / "chunks.jsonl"
    return H.read_jsonl(path if path.exists() else _need(H.CHUNKS))


@pytest.fixture(scope="session")
def chunk_by_id(chunks):
    return {c["chunk_id"]: c for c in chunks}


@pytest.fixture(scope="session")
def questions():
    return H.read_questions(_need(H.EVAL_SET))


# ----------------------------------------------------------------------------- small real-shaped objects
@pytest.fixture
def make_chunk():
    """A chunk record with the same fields as chunks.jsonl."""
    titles = {"KTK": "2918 sayılı Karayolları Trafik Kanunu", "KTY": "Karayolları Trafik Yönetmeliği",
              "SKUTER": "Elektrikli Skuter Yönetmeliği"}

    def make(chunk_id, text="Metin.", heading=None, version="2026-07-31"):
        doc = chunk_id.split("-")[0]
        no = chunk_id.split("-")[1].lstrip("m")
        return {"chunk_id": chunk_id, "article_id": chunk_id, "doc_code": doc,
                "doc_title": titles.get(doc, doc), "doc_type": "Kanun", "article_label": f"Madde {no}",
                "article_heading": heading, "section": None, "source_url": "https://www.mevzuat.gov.tr/",
                "accessed": "2026-11-02", "version_date": version, "text": text, "amendments": []}
    return make


class FakeEmbedder:
    """Stands in for bge-m3 in unit tests: returns the vectors given for each query."""

    def __init__(self, vectors):
        self.vectors = vectors
        self.calls = []

    def encode(self, text):
        self.calls.append(text)
        return self.vectors[text]


@pytest.fixture
def fake_embedder():
    return FakeEmbedder


@pytest.fixture
def tiny_index(make_chunk):
    """Three chunks; dense vectors are 2-d unit vectors, sparse weights keyed by token id."""
    dense = np.array([[1.0, 0.0], [0.8, 0.6], [0.0, 1.0]], dtype=np.float32)
    sparse = [{1: 0.1}, {2: 0.9}, {3: 0.5}]
    payload = [make_chunk("KTK-m48"), make_chunk("KTY-m97"), make_chunk("SKUTER-m5")]
    return dense, sparse, payload
