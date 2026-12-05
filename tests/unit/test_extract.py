"""Unit tests for src/chunky/extract.py on small Word files built in the test (python-docx)."""
import docx
import pytest

from chunky import extract as E

pytestmark = pytest.mark.unit


def test_clean_normalises_spaces_and_drops_unassigned_code_points():
    assert E.clean("  Madde\xa05 –\t(1)  metin \U000E0FFF ") == "Madde 5 – (1) metin"


@pytest.fixture
def legal_docx(tmp_path):
    """A text shaped like the mevzuat.gov.tr Word files: article, footnote marker, table, notes, history table."""
    d = docx.Document()
    d.add_paragraph("ÖRNEK YÖNETMELİK")
    p = d.add_paragraph("MADDE 1 – (1) Hız sınırı uygulanır.")
    sup = p.add_run("(11)")
    sup.font.superscript = True                              # footnote marker in the body
    d.add_paragraph("Ekleri için tıklayınız")                # stray link line
    t = d.add_table(rows=2, cols=2)
    t.cell(0, 0).text, t.cell(0, 1).text = "Araç", "Hız"
    t.cell(1, 0).text, t.cell(1, 1).text = "Otomobil", "50"
    d.add_paragraph("MADDE 2 – (1) Son madde.")
    d.add_paragraph("_______________")                       # notes block starts
    d.add_paragraph("(1) Dipnot metni.")
    h = d.add_table(rows=2, cols=2)
    h.cell(0, 0).text, h.cell(0, 1).text = "Yönetmeliğin Yayımlandığı Resmî Gazete’nin", "Sayısı"
    h.cell(1, 0).text, h.cell(1, 1).text = "14/4/2021", "31454"
    path = tmp_path / "ornek.docx"
    d.save(path)
    return path


def test_extract_keeps_body_and_tables_and_drops_notes(legal_docx):
    assert E.extract(legal_docx) == [
        "ÖRNEK YÖNETMELİK",
        "MADDE 1 – (1) Hız sınırı uygulanır.",
        "Araç | Hız",
        "Otomobil | 50",
        "MADDE 2 – (1) Son madde.",
    ]


def test_superscript_marker_is_not_in_the_text(legal_docx):
    assert not any("(11)" in line for line in E.extract(legal_docx))


def test_text_without_history_table_is_kept_whole(tmp_path):
    d = docx.Document()
    d.add_paragraph("MADDE 1 – (1) Metin.")
    d.add_paragraph("_______________")
    path = tmp_path / "x.docx"
    d.save(path)
    assert E.extract(path) == ["MADDE 1 – (1) Metin."]     # the separator alone is dropped, nothing else


def test_merged_cells_are_written_once(tmp_path):
    d = docx.Document()
    t = d.add_table(rows=1, cols=3)
    t.cell(0, 0).merge(t.cell(0, 1)).text = "Birleşik"
    t.cell(0, 2).text = "Tek"
    path = tmp_path / "m.docx"
    d.save(path)
    assert E.extract(path) == ["Birleşik | Tek"]
