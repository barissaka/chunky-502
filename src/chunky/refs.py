"""Cross-references between articles, and one-hop expansion of the retrieved articles (experiment E5).

An article often applies a rule from another article by number, e.g. KTK Art. 118 refers to "36 ncı madde".
A question may need that second article without naming it, so retrieval misses it. Expansion adds the
articles referred to by the retrieved articles (one hop only) after them.

Rules for reading a reference:
- numbered references only: "36 ncı madde", "100 üncü maddesi", "ek 3 üncü madde", "geçici 10 uncu madde",
  lists such as "47, 48 ve 51 inci maddeler";
- the target document is the article's own document, unless the words just before the number name another one:
  "2918 sayılı" or "Karayolları Trafik Kanunu" -> KTK; "Kanunun" / "bu Kanunun" -> KTK; another law
  ("1512 sayılı …", "Türk Ceza Kanununun") or another regulation ("Adlî Sicil Yönetmeliğinin") -> outside the six
  texts, skipped; a reference with no such words right after another one in the same sentence keeps its target;
- ranges ("51 ila 55 inci maddeler"), references to the article itself and to articles that are not chunks
  (repealed or outside the document set) are skipped.
"""

import re

_NUM = r"\d+(?:\s*/\s*[A-ZÇ])?"
_ORDINAL = r"(?:['’]\s*)?(?:nci|ncı|ncü|ncu|inci|ıncı|üncü|uncu|ünci)"
REFERENCE = re.compile(
    rf"(?P<kind>\b(?:ek|geçici)\s+)?(?P<nums>{_NUM}(?:\s*,\s*{_NUM})*(?:\s+(?:ve|ile|veya)\s+{_NUM})?)"
    rf"\s*{_ORDINAL}\s+madde",
    re.IGNORECASE,
)
_RANGE_BEFORE = re.compile(r"\d+\s*(?:ila|ilâ|-|–)\s*$", re.IGNORECASE)
_KTK_CUES = ("2918 sayılı", "karayolları trafik kanun")
_OTHER_LAW = re.compile(r"\d+\s+sayılı|\w+\s+kanununun|\w+\s+kanunu\b|\w+\s+yönetmeliğinin")


def _lower(text):
    """Turkish-aware lower case ("I" -> "ı", "İ" -> "i").

    Args:
        text (str): any text.

    Returns:
        str: the text in lower case.
    """
    return text.replace("I", "ı").replace("İ", "i").lower()


def _target_doc(window, own_doc):
    """Decide which document a reference points to from the words just before it.

    Args:
        window (str): the text between the previous reference (or the sentence start) and this reference.
        own_doc (str): document code of the article that contains the reference.

    Returns:
        tuple[str | None, bool]: the target document code (None = a text outside the document set), and
        whether the window contained a cue (False means the default, the article's own document, was used).
    """
    w = _lower(window)
    if any(cue in w for cue in _KTK_CUES):
        return "KTK", True
    if "bu yönetmeliğin" in w:
        return own_doc, True
    if _OTHER_LAW.search(w):
        return None, True
    if re.search(r"\bkanunun\b", w):
        return "KTK", True
    return own_doc, False


def _chunk_id(doc, kind, num):
    """Chunk ID of a referenced article.

    Args:
        doc (str): document code, e.g. "KTK".
        kind (str): "" for an article, "ek" for an additional article, "geçici" for a provisional article.
        num (str): article number, possibly with a letter, e.g. "65/A".

    Returns:
        str: for example "KTK-m65A", "KTK-ekm3", "KTY-gm10".
    """
    prefix = {"": "m", "ek": "ekm", "geçici": "gm"}[kind]
    number = re.sub(r"[\s/]", "", num).upper()
    return f"{doc}-{prefix}{number}"


def find_references(chunk, known_ids):
    """List the articles one article refers to.

    Args:
        chunk (dict): a chunk with "chunk_id", "doc_code" and "text".
        known_ids (set[str]): IDs of all chunks; references to other IDs are skipped.

    Returns:
        tuple[list[str], dict]: referenced chunk IDs in order of first appearance (unique, the article itself
        excluded), and counts of the skipped references by reason: "outside" (another law or regulation),
        "range", "self", "not_a_chunk".
    """
    refs, skipped = [], {"outside": 0, "range": 0, "self": 0, "not_a_chunk": 0}
    for line in chunk["text"].split("\n"):
        prev_end, prev_doc = 0, None
        for m in REFERENCE.finditer(line):
            window = line[prev_end:m.start()]
            sentence_break = "." in window.rstrip(". ")
            if sentence_break:
                window = window[window.rstrip(". ").rfind(".") + 1:]
            window = window[-80:]
            doc, has_cue = _target_doc(window, chunk["doc_code"])
            if not has_cue and prev_doc is not None and not sentence_break:
                doc = prev_doc  # "… Kanunun 35 inci maddesi ve 36 ncı maddesi": the second keeps the first's target
            prev_end, prev_doc = m.end(), doc
            if _RANGE_BEFORE.search(line[:m.start()]):
                skipped["range"] += 1
                continue
            if doc is None:
                skipped["outside"] += 1
                continue
            kind = _lower(m["kind"] or "").strip()
            for num in re.findall(_NUM, m["nums"]):
                cid = _chunk_id(doc, kind, num)
                if cid == chunk["chunk_id"]:
                    skipped["self"] += 1
                elif cid not in known_ids:
                    skipped["not_a_chunk"] += 1
                elif cid not in refs:
                    refs.append(cid)
    return refs, skipped


def build_reference_map(chunks):
    """Find the references of every chunk.

    Args:
        chunks (list[dict]): all chunks (chunks.jsonl).

    Returns:
        tuple[dict[str, list[str]], dict]: chunk ID -> referenced chunk IDs, and the skipped references
        summed over all chunks by reason.
    """
    known = {c["chunk_id"] for c in chunks}
    ref_map, totals = {}, {"outside": 0, "range": 0, "self": 0, "not_a_chunk": 0}
    for c in chunks:
        ref_map[c["chunk_id"]], skipped = find_references(c, known)
        for reason, n in skipped.items():
            totals[reason] += n
    return ref_map, totals


def hub_articles(ref_map, min_in_degree):
    """Articles referred to by many other articles, such as KTK Art. 6 (who enforces the law).

    Such references name a general rule rather than the subject of the referring article, so expansion can
    skip them, as frequent words are skipped in keyword search.

    Args:
        ref_map (dict[str, list[str]]): chunk ID -> referenced chunk IDs (build_reference_map).
        min_in_degree (int): number of referring articles from which an article counts as a hub.

    Returns:
        set[str]: chunk IDs referred to by at least min_in_degree articles.
    """
    counts = {}
    for targets in ref_map.values():
        for cid in targets:
            counts[cid] = counts.get(cid, 0) + 1
    return {cid for cid, n in counts.items() if n >= min_in_degree}


def expand_hits(hits, ref_map, by_id, max_added=None, max_chars=None, per_hit=None, skip=()):
    """Add the articles referred to by the retrieved articles (one hop) after them.

    Args:
        hits (list[tuple[float, dict]]): retrieved (score, payload) pairs, best first.
        ref_map (dict[str, list[str]]): chunk ID -> referenced chunk IDs (build_reference_map).
        by_id (dict[str, dict]): chunk ID -> chunk payload.
        max_added (int | None): most articles to add in total; None adds all.
        max_chars (int | None): skip referenced articles longer than this many characters; None keeps all.
        per_hit (int | None): most articles one retrieved article may add (its first references); None = no limit.
        skip (set[str] | tuple): chunk IDs never added, e.g. hub_articles(...).

    Returns:
        tuple[list[tuple[float, dict]], list[str]]: the hits followed by the added articles (score 0.0),
        and the IDs of the added articles in the order they were added (by the rank of the article that
        refers to them).
    """
    present = {c["chunk_id"] for _, c in hits}
    added = []
    for _, c in hits:
        from_this_hit = 0
        for cid in ref_map.get(c["chunk_id"], []):
            if max_added is not None and len(added) >= max_added:
                break
            if per_hit is not None and from_this_hit >= per_hit:
                break
            if cid in present or cid in added or cid in skip:
                continue
            if max_chars is not None and len(by_id[cid]["text"]) > max_chars:
                continue
            added.append(cid)
            from_this_hit += 1
    return hits + [(0.0, by_id[cid]) for cid in added], added
