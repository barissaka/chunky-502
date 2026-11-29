"""Evaluation metrics shared by the experiment notebooks.

The definitions are the same as in notebooks/05_answer_check.ipynb (E1, E2), so that new experiments can be
compared with the Sprint 2 baseline:
- Recall@k (hit rate): 1 if at least one expected article is in the top k, else 0;
- article recall@k: share of the expected articles that are in the top k;
- Precision@k: expected articles in the top k divided by k;
- reciprocal rank: 1 / rank of the first expected article in the top k (0 if none), averaged into MRR@k.
Every metric is computed per question and then averaged over questions.
"""

import re

# Article references of the evaluation set, e.g. "KTK Art. 48/5" -> KTK-m48 (paragraphs are ignored).
_REF = re.compile(r"(KTK|KTY|KURS|SAĞLIK|MUAYENE|SKUTER) Art\. (\d+)")


def expected_articles(reference):
    """Turn the "Legal Article Reference" column of the evaluation set into chunk IDs.

    Args:
        reference (str): for example "KTK Art. 37/2; SKUTER Art. 5".

    Returns:
        list[str]: sorted unique chunk IDs, for example ["KTK-m37", "SKUTER-m5"].
    """
    return sorted({f"{doc}-m{no}" for doc, no in _REF.findall(reference or "")})


def retrieval_metrics(ranked, expected, ks):
    """Retrieval metrics of one question.

    Args:
        ranked (list[str]): retrieved chunk IDs, best first.
        expected (list[str] | set[str]): chunk IDs that answer the question.
        ks (list[int]): cut-offs to report, e.g. [5, 8]; MRR uses the largest one.

    Returns:
        dict: hit@k, recall@k and precision@k for each k, and rr (reciprocal rank within the largest k).
    """
    expected = set(expected)
    out = {}
    for k in ks:
        found = len(expected & set(ranked[:k]))
        out[f"hit@{k}"] = float(found > 0)
        out[f"recall@{k}"] = found / len(expected) if expected else 0.0
        out[f"precision@{k}"] = found / k
    out["rr"] = next((1 / rank for rank, cid in enumerate(ranked[:max(ks)], 1) if cid in expected), 0.0)
    return out


def citation_metrics(cited, expected, unknown):
    """Generation metrics of one answer.

    Args:
        cited (list[str]): chunk IDs the answer cites.
        expected (list[str] | set[str]): chunk IDs that answer the question.
        unknown (list[str]): cited IDs that were not among the articles given to the model.

    Returns:
        dict: citation_recall (expected articles cited), citation_precision (cited articles that are
        expected) and unknown_citations (count).
    """
    expected, cited = set(expected), set(cited)
    return {
        "citation_recall": len(expected & cited) / len(expected) if expected else 0.0,
        "citation_precision": len(expected & cited) / len(cited) if cited else 0.0,
        "unknown_citations": len(unknown),
    }


def mean_over_questions(rows, key):
    """Average one metric over questions.

    Args:
        rows (list[dict]): per-question metric dicts.
        key (str): metric name.

    Returns:
        float: the mean, rounded to 3 decimals (0.0 for an empty list).
    """
    values = [r[key] for r in rows]
    return round(sum(values) / len(values), 3) if values else 0.0


# CHUNKY-226 (US-12): number words the legal texts and the model use for small numbers (e.g. "altı ay", "otuz gün").
_NUMBER_WORDS = {"2": "iki", "3": "üç", "4": "dört", "5": "beş", "6": "altı", "10": "on", "14": "on dört",
                 "15": "on beş", "20": "yirmi", "30": "otuz", "60": "altmış", "90": "doksan"}


def _normalise_numbers(text):
    """Write numbers in one form: no thousands separators ("25.000", "25 000" -> "25000"), decimal point ("0,50" -> "0.50").

    The model also separates thousands with a space, a no-break space or a narrow no-break space.
    """
    text = re.sub(r"(?<=\d)[.\u0020\u00a0\u2009\u202f](?=\d{3}(?!\d))", "", text or "")
    return re.sub(r"(?<=\d),(?=\d)", ".", text)


def key_number_recall(text, keys):
    """Share of the expected key numbers that appear in an answer (CHUNKY-226, experiment E6).

    A number counts if it appears as a whole number ("2000" does not match "12000") or, for the small
    numbers in _NUMBER_WORDS, as a Turkish word ("altı ay").

    Args:
        text (str | None): the answer.
        keys (str | list[str]): the "Key numbers" column of a development set ("120; 10") or a list.

    Returns:
        float | None: found keys / all keys, or None if there are no keys.
    """
    if isinstance(keys, str):
        keys = [k.strip() for k in keys.split(";")]
    keys = [_normalise_numbers(k) for k in keys if k]
    if not keys:
        return None
    norm = _normalise_numbers(text)
    lowered = norm.lower()
    found = 0
    for k in keys:
        digits = re.search(rf"(?<![\d.]){re.escape(k)}(?![\d]|\.\d)", norm)
        word = k in _NUMBER_WORDS and re.search(rf"(?<!\w){_NUMBER_WORDS[k]}(?!\w)", lowered)
        found += bool(digits or word)
    return found / len(keys)
