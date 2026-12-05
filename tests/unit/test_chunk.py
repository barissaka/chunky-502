"""Unit tests for src/chunky/chunk.py (one chunk per article, amendment notes moved to metadata)."""
import pytest

from chunky import chunk as C

pytestmark = pytest.mark.unit

SAMPLE = """TEST YÖNETMELİĞİ
BİRİNCİ BÖLÜM
Genel Hükümler
Amaç
MADDE 1 – (1) Bu Yönetmeliğin amacı test etmektir.
Tanımlar
MADDE 2 – (1) (Değişik:RG-2/12/2025-33095) Bu Yönetmelikte geçen terimler şunlardır.
İKİNCİ BÖLÜM
Kurallar
Hız
MADDE 3 – (1) Hız 25 km/saati geçemez.
(2) (Mülga:RG-1/1/2020-1)
Kaldırılan madde
MADDE 4 – (Mülga:RG-3/7/2021-31530)
MADDE 4/A – (Ek:RG-1/1/2022-2) (1) Ek kural.
Ek madde
Ek Madde 1 – (1) Ek madde metni.
Geçici madde
GEÇİCİ MADDE 1 – (1) Geçici metin.
1 SAYILI CETVEL
Satır | Değer
"""
DOC = {"doc_code": "TST", "doc_title": "Test Yönetmeliği", "doc_type": "Yönetmelik",
       "source_url": "https://www.mevzuat.gov.tr/x", "accessed": "2026-11-02", "version_date": "2026-10-13"}


@pytest.fixture
def chunked(tmp_path, monkeypatch):
    (tmp_path / "sample.txt").write_text(SAMPLE, encoding="utf-8")
    monkeypatch.setattr(C, "CLEAN_DIR", tmp_path)
    chunks, dropped = C.chunk_document("sample", DOC)
    return {c["chunk_id"]: c for c in chunks}, dropped


# ----------------------------------------------------------------------------- small helpers
@pytest.mark.parametrize("line, expected", [
    ("Amaç", True), ("Tanımlar", True), ("Hız sınırları", True),
    ("(1) Bu Yönetmeliğin amacı;", False), ("a) Bakanlık:", False), ("Satır | Değer", False),
    ("Bu cümle noktayla biter.", False), ("x" * 121, False),
])
def test_is_heading(line, expected):
    assert C.is_heading(line) is expected


def test_clean_line_moves_amendment_note_to_metadata():
    text, notes, repealed = C.clean_line("a) Bakanlık: (Değişik ibare:RG-2/12/2025-33095) Çevre Bakanlığını,")
    assert text == "a) Bakanlık: Çevre Bakanlığını,"
    assert notes == [{"note": "Değişik ibare:RG-2/12/2025-33095", "at": "a) Bakanlık"}]
    assert repealed is False


def test_clean_line_flags_a_repealed_paragraph():
    text, notes, repealed = C.clean_line("(2) (Mülga:RG-1/1/2020-1)")
    assert (text, repealed) == ("(2)", True)
    assert notes[0]["note"] == "Mülga:RG-1/1/2020-1"


@pytest.mark.parametrize("line", ["(1) Sürücüler (28/4/1997 tarihinden önce alınanlar) hariç.",
                                  "(3) Bu fıkra (a) bendine göre uygulanır."])
def test_clean_line_keeps_brackets_that_are_not_amendments(line):
    assert C.clean_line(line) == (line, [], False)


def test_clean_text_of_a_repealed_article_is_none():
    text, notes = C.clean_text("MADDE 4 – (Mülga:RG-3/7/2021-31530)")
    assert text is None and notes[0]["at"] == "MADDE 4"


def test_find_units_skips_a_repeated_article_header():
    lines = ["MADDE 1 – a", "MADDE 2 – b", "MADDE 1 – eski metinden alıntı", "MADDE 3 – c"]
    assert [u["part"] for u in C.find_units(lines)] == ["m1", "m2", "m3"]


def test_find_units_keeps_articles_inside_an_annex_in_the_annex():
    lines = ["MADDE 1 – a", "EK-1", "MADDE 1 – ekteki örnek", "MADDE 2 – ekteki örnek"]
    assert [u["part"] for u in C.find_units(lines)] == ["m1", "ek1"]


# ----------------------------------------------------------------------------- whole document
def test_every_unit_kind_becomes_a_chunk(chunked):
    by_id, dropped = chunked
    assert list(by_id) == ["TST-m1", "TST-m2", "TST-m3", "TST-m4A", "TST-ekm1", "TST-gm1", "TST-cetvel1"]
    assert dropped == ["TST-m4"]                                   # repealed article: no chunk


def test_labels_headings_and_sections(chunked):
    by_id, _ = chunked
    assert (by_id["TST-m1"]["article_label"], by_id["TST-m1"]["article_heading"]) == ("Madde 1", "Amaç")
    assert by_id["TST-m1"]["section"] == "BİRİNCİ BÖLÜM – Genel Hükümler"
    assert by_id["TST-m3"]["section"] == "İKİNCİ BÖLÜM – Kurallar" and by_id["TST-m3"]["article_heading"] == "Hız"
    assert by_id["TST-m4A"]["article_label"] == "Madde 4/A"
    assert by_id["TST-ekm1"]["article_label"] == "Ek Madde 1"
    assert by_id["TST-gm1"]["article_label"] == "Geçici Madde 1"
    assert by_id["TST-cetvel1"]["section"] is None


def test_next_heading_and_section_lines_are_not_in_the_previous_text(chunked):
    by_id, _ = chunked
    assert by_id["TST-m2"]["text"] == "MADDE 2 – (1) Bu Yönetmelikte geçen terimler şunlardır."
    assert by_id["TST-m3"]["text"] == "MADDE 3 – (1) Hız 25 km/saati geçemez."     # repealed (2) and next heading gone


def test_amendments_are_kept_with_their_place(chunked):
    by_id, _ = chunked
    assert by_id["TST-m2"]["amendments"] == [{"note": "Değişik:RG-2/12/2025-33095", "at": "MADDE 2 – (1)"}]
    assert by_id["TST-m3"]["amendments"] == [{"note": "Mülga:RG-1/1/2020-1", "at": "(2)"}]
    assert by_id["TST-m4A"]["text"] == "MADDE 4/A – (1) Ek kural."


def test_document_metadata_is_copied_to_every_chunk(chunked):
    by_id, _ = chunked
    for c in by_id.values():
        assert {k: c[k] for k in ("doc_code", "doc_title", "doc_type", "source_url", "accessed", "version_date")} == DOC
        assert c["chunk_id"] == c["article_id"]


def test_annex_keeps_its_table_rows(chunked):
    by_id, _ = chunked
    assert by_id["TST-cetvel1"]["text"] == "1 SAYILI CETVEL\nSatır | Değer"
