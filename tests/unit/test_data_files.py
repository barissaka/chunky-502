"""Unit tests on the real data files: document set, chunks, index and gold articles.

Stories: US-02 (answer rests on the six texts, gold articles exist), US-05 (coverage, dates, only listed texts).
Marked `data`: skipped when data/ or index/ is not in the checkout.
"""
import json
import re

import numpy as np
import pytest

import helpers as H

pytestmark = [pytest.mark.unit, pytest.mark.data]


def test_document_set_has_six_texts_with_title_link_and_dates(documents):
    assert [d["doc_code"] for d in documents] == list(H.DOC_CODES)
    for d in documents:
        assert d["doc_title"].strip()
        assert d["source_url"].startswith("https://www.mevzuat.gov.tr/")
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d["accessed"]))          # D1 retrieval date (US-05 AC3)
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d["version_date"]))
        assert str(d["version_date"]) <= str(d["accessed"])


def test_chunk_ids_are_unique(chunks):
    ids = [c["chunk_id"] for c in chunks]
    assert len(ids) == len(set(ids)), sorted({i for i in ids if ids.count(i) > 1})


def test_every_chunk_comes_from_a_listed_text(chunks, documents):
    """US-05 AC5: the assistant uses no text outside the document set."""
    listed = {d["doc_code"]: d for d in documents}
    assert {c["doc_code"] for c in chunks} == set(listed)
    for c in chunks:
        d = listed[c["doc_code"]]
        assert c["chunk_id"].startswith(f"{c['doc_code']}-")
        assert (c["doc_title"], c["source_url"], c["version_date"]) == (d["doc_title"], d["source_url"], str(d["version_date"]))


def test_chunks_have_text_and_no_amendment_notes(chunks):
    note = re.compile(r"\((?:Değişik|Ek|Mülga|İptal)[^()]*\d{1,2}/\d{1,2}/\d{4}[^()]*\)")
    for c in chunks:
        assert c["text"].strip(), c["chunk_id"]
        assert not note.search(c["text"]), f"{c['chunk_id']}: {note.search(c['text'])[0]}"


@pytest.mark.parametrize("cid", ["KTK-m48", "KTK-m51", "KTK-m65A", "KTK-islenemeyen", "KTY-m100", "KTY-ek1",
                                 "SKUTER-m5", "MUAYENE-m14", "KURS-m21", "SAĞLIK-m9"])
def test_known_articles_are_chunked(chunk_by_id, cid):
    assert cid in chunk_by_id


def test_index_matches_chunks_and_config(chunks, cfg):
    dense, manifest = H.INDEX_DIR / "dense.npy", H.INDEX_DIR / "manifest.json"
    if not dense.exists() or not manifest.exists():
        pytest.skip("index/bge-m3 not built")
    vectors = np.load(dense)
    m = json.loads(manifest.read_text(encoding="utf-8"))
    assert vectors.shape == (len(chunks), m["dim"]) == (m["chunks"], 1024)
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-3)          # normalised dense vectors
    assert (m["model"], m["revision"]) == (cfg["embedding"]["model"], cfg["embedding"]["revision"])


def test_index_payload_is_the_current_chunk_file():
    built, source = H.INDEX_DIR / "chunks.jsonl", H.CHUNKS
    if not built.exists() or not source.exists():
        pytest.skip("index or data/chunks missing")
    assert H.read_jsonl(built) == H.read_jsonl(source), "rebuild the index: python -m chunky.index"


def test_every_gold_article_of_the_question_set_is_in_the_index(questions, chunk_by_id):
    """US-02: an article named in a gold answer must be retrievable; a miss is a chunking error."""
    missing = [(q["Question ID"], ref) for q in questions for ref in q["Legal Article Reference"].splitlines()
               if q["Question ID"].startswith("S") and H.gold_chunk_id(ref) not in chunk_by_id]
    assert not missing


def test_question_set_shape(questions):
    ids = [q["Question ID"] for q in questions]
    assert ids == [f"S{i:02d}" for i in range(1, 31)] + [f"K{i:02d}" for i in range(1, 11)]
    assert all(q["Legal Article Reference"].startswith("None") for q in questions if q["Question ID"].startswith("K"))


def test_development_questions_are_part_of_d2_and_named_in_the_plan():
    dev = [q["Question ID"] for q in H.read_questions(H.DEV10)] if H.DEV10.exists() else pytest.skip("DEV-10 missing")
    assert dev == ["S01", "S03", "S09", "S13", "S14", "S15", "S20", "S23", "S25", "S28"]
