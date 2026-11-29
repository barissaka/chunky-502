"""Tests for cross-reference extraction and one-hop expansion (src/chunky/refs.py, experiment E5).

The texts are short sentences in the style of the six legal texts. No model, index or network is needed.

Run from the repository root:  python -m pytest tests
"""

from chunky.refs import build_reference_map, expand_hits, find_references, hub_articles

KNOWN = {"KTK-m6", "KTK-m35", "KTK-m36", "KTK-m47", "KTK-m48", "KTK-m51", "KTK-m52", "KTK-m118", "KTK-ekm3",
         "KTY-m100", "KTY-m101", "KTY-gm8"}


def _refs(text, doc="KTK", cid="KTK-m118"):
    """Run find_references on a one-chunk example.

    Args:
        text (str): the article text.
        doc (str): document code of the article.
        cid (str): chunk ID of the article.

    Returns:
        tuple[list[str], dict]: the result of find_references.
    """
    return find_references({"chunk_id": cid, "doc_code": doc, "text": text}, KNOWN)


def test_reference_in_the_same_document():
    """KTK Art. 118 refers to Art. 36 of the same law."""
    assert _refs("Sürücü belgesi 36 ncı maddede belirtilen sürelerle geri alınır.")[0] == ["KTK-m36"]


def test_regulation_refers_to_the_law():
    """A reference after "2918 sayılı Kanunun" or "Kanunun" in a regulation points to KTK."""
    assert _refs("2918 sayılı Kanunun 51 inci maddesine göre işlem yapılır.", "KTY", "KTY-m101")[0] == ["KTK-m51"]
    assert _refs("Kanunun 52 nci maddesi uygulanır.", "KTY", "KTY-m101")[0] == ["KTK-m52"]


def test_regulation_refers_to_itself():
    """"Bu Yönetmeliğin" keeps the regulation as the target."""
    assert _refs("Bu Yönetmeliğin 100 üncü maddesindeki hız sınırları", "KTY", "KTY-m101")[0] == ["KTY-m100"]


def test_second_reference_keeps_the_target_of_the_first():
    """In "Kanunun 35 inci maddesi ve 36 ncı maddesi" both articles are KTK articles."""
    text = "Kanunun 35 inci maddesinin birinci fıkrası ile 36 ncı maddesi hükümleri uygulanır."
    assert _refs(text, "KTY", "KTY-m101")[0] == ["KTK-m35", "KTK-m36"]


def test_references_to_other_laws_are_skipped():
    """Articles of laws and regulations outside the six texts are not chunks of this project."""
    refs, skipped = _refs("Ayrıca Türk Ceza Kanununun 179 uncu maddesinin hükümleri ile 1512 sayılı Kanunun "
                          "112 nci maddesi uygulanır.")
    assert refs == []
    assert skipped["outside"] == 2


def test_list_of_articles():
    """"47, 48 ve 51 inci maddeler" refers to three articles."""
    assert _refs("47, 48 ve 51 inci maddelerde sayılan hallerde")[0] == ["KTK-m47", "KTK-m48", "KTK-m51"]


def test_additional_and_provisional_articles():
    """"ek 3 üncü madde" and "geçici 8 inci maddesi" map to ekm and gm chunk IDs."""
    assert _refs("ek 3 üncü madde uyarınca")[0] == ["KTK-ekm3"]
    assert _refs("Bu Yönetmeliğin geçici 8 inci maddesi uyarınca", "KTY", "KTY-m101")[0] == ["KTY-gm8"]


def test_ranges_self_references_and_unknown_articles_are_skipped():
    """A range, a reference to the article itself and a reference to a non-chunk article add nothing."""
    refs, skipped = _refs("51 ila 55 inci maddeler; 118 inci madde; 99 uncu madde")
    assert refs == []
    assert (skipped["range"], skipped["self"], skipped["not_a_chunk"]) == (1, 1, 1)


def test_build_reference_map_sums_the_skipped_references():
    """The map has one entry per chunk and adds up the skipped references."""
    chunks = [{"chunk_id": "KTK-m118", "doc_code": "KTK", "text": "36 ncı madde; Türk Ceza Kanununun 179 uncu maddesi"},
              {"chunk_id": "KTK-m36", "doc_code": "KTK", "text": "Geri alma süreleri."}]
    ref_map, totals = build_reference_map(chunks)
    assert ref_map == {"KTK-m118": ["KTK-m36"], "KTK-m36": []}
    assert totals["outside"] == 1


def _payload(cid, chars=10):
    """A chunk payload with a text of the given length.

    Args:
        cid (str): chunk ID.
        chars (int): length of the text.

    Returns:
        dict: the payload.
    """
    return {"chunk_id": cid, "text": "x" * chars}


def test_expand_hits_adds_referenced_articles_after_the_hits():
    """Referenced articles come after the retrieved ones, in the order of the articles that refer to them."""
    by_id = {c: _payload(c) for c in ["A", "B", "C", "D", "E"]}
    hits = [(0.9, by_id["A"]), (0.8, by_id["B"])]
    ref_map = {"A": ["C", "B"], "B": ["D", "C"]}
    expanded, added = expand_hits(hits, ref_map, by_id)
    assert added == ["C", "D"]  # B is already retrieved; C is added once
    assert [c["chunk_id"] for _, c in expanded] == ["A", "B", "C", "D"]
    assert expanded[2][0] == 0.0


def test_expand_hits_respects_the_limits():
    """max_added caps the number of added articles; max_chars skips long ones."""
    by_id = {"A": _payload("A"), "C": _payload("C", 50_000), "D": _payload("D"), "E": _payload("E")}
    hits = [(0.9, by_id["A"])]
    ref_map = {"A": ["C", "D", "E"]}
    assert expand_hits(hits, ref_map, by_id, max_added=1)[1] == ["C"]
    assert expand_hits(hits, ref_map, by_id, max_chars=10_000)[1] == ["D", "E"]
    assert expand_hits(hits, ref_map, by_id, max_added=1, max_chars=10_000)[1] == ["D"]


def test_expand_hits_per_hit_limit_and_skip_list():
    """per_hit lets every retrieved article add its first reference; skip never adds the listed articles."""
    by_id = {c: _payload(c) for c in ["A", "B", "C", "D", "E", "H"]}
    hits = [(0.9, by_id["A"]), (0.8, by_id["B"])]
    ref_map = {"A": ["H", "C", "D"], "B": ["E"]}
    assert expand_hits(hits, ref_map, by_id, per_hit=1)[1] == ["H", "E"]
    assert expand_hits(hits, ref_map, by_id, per_hit=1, skip={"H"})[1] == ["C", "E"]


def test_hub_articles():
    """An article referred to by at least min_in_degree articles is a hub."""
    ref_map = {"A": ["H", "C"], "B": ["H"], "C": ["H"], "D": ["C"]}
    assert hub_articles(ref_map, 3) == {"H"}
    assert hub_articles(ref_map, 2) == {"H", "C"}


def test_answer_adds_referenced_articles_only_when_switched_on(monkeypatch):
    """answer() expands the retrieved articles only with retrieval.expand_refs; citing an added article is not unknown."""
    import chunky.answer as ans

    payload = [{"chunk_id": "KTK-m118", "doc_code": "KTK", "text": "Belge 36 ncı maddede belirtilen sürelerle geri alınır.",
                "doc_title": "KTK", "article_label": "Madde 118", "article_heading": "", "version_date": "2026-07-31"},
               {"chunk_id": "KTK-m36", "doc_code": "KTK", "text": "Geri alma süreleri.",
                "doc_title": "KTK", "article_label": "Madde 36", "article_heading": "", "version_date": "2026-07-31"}]
    index = (None, None, payload)
    monkeypatch.setattr(ans, "search", lambda q, e, i, k, sparse_weight: [(0.9, payload[0])])
    monkeypatch.setattr(ans, "call_llm", lambda messages, gen: ("Süre için [KTK-m36] uygulanır.", {}))
    cfg = {"retrieval": {"top_k": 8, "sparse_weight": 0.3, "expand_per_hit": 1, "expand_hub_min": 10,
                         "expand_max_chars": 10000},
           "generation": {"prompt": "answer_v3", "model": "test-model"}}

    off = ans.answer("Ehliyetim geri alındı, ne kadar sürer?", None, index, cfg | {"retrieval": cfg["retrieval"] | {"expand_refs": False}})
    assert off["added_by_expansion"] == [] and off["unknown_citations"] == ["KTK-m36"]

    on = ans.answer("Ehliyetim geri alındı, ne kadar sürer?", None, index, cfg | {"retrieval": cfg["retrieval"] | {"expand_refs": True}})
    assert on["added_by_expansion"] == ["KTK-m36"]
    assert on["retrieved"] == ["KTK-m118", "KTK-m36"] and on["unknown_citations"] == []
