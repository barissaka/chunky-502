"""Shared paths and parsers for the Chunky tests (no pytest fixtures here)."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CONFIG = ROOT / "config" / "rag.yaml"
DOCS_YAML = ROOT / "data" / "legal" / "documents.yaml"
CHUNKS = ROOT / "data" / "chunks" / "chunks.jsonl"
INDEX_DIR = ROOT / "index" / "bge-m3"
EVAL_SET = ROOT / "docs" / "eval" / "Eval_Set_1.csv"          # D2: S01-S30 in scope, K01-K10 out of scope
DEV10 = ROOT / "docs" / "eval" / "trial_in_scope_10.csv"      # development questions
CARDS_DIR = ROOT / "Markdown Template" / "12-experiment-cards"
APP = ROOT / "src" / "ui" / "app.py"

DOC_CODES = ("KTK", "KTY", "KURS", "SAĞLIK", "MUAYENE", "SKUTER")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def read_questions(path: Path = EVAL_SET) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# Gold reference -> chunk id, e.g. "KTK Art. 37/1" -> KTK-m37, "KTK Additional Article 3" -> KTK-ekm3,
# "KTY Annex-1 Table (...)" -> KTY-ek1, "KTK Art. 84/a,d" -> KTK-m84.
_REF = re.compile(
    r"^(?P<doc>KTK|KTY|KURS|SAĞLIK|MUAYENE|SKUTER)\s+"
    r"(?:(?P<add>Additional Article)\s+(?P<ano>\d+)"
    r"|(?P<tmp>Provisional Article)\s+(?P<tno>\d+)"
    r"|Annex-(?P<annex>\d+)"
    r"|Art\.\s*(?P<art>\d+)(?P<letter>/[A-Z](?![a-z]))?)"
)


def gold_chunk_id(ref: str) -> str | None:
    """Turn one line of 'Legal Article Reference' into the chunk id used in chunks.jsonl."""
    m = _REF.match(ref.strip())
    if not m:
        return None
    doc = m["doc"]
    if m["add"]:
        return f"{doc}-ekm{m['ano']}"
    if m["tmp"]:
        return f"{doc}-gm{m['tno']}"
    if m["annex"]:
        return f"{doc}-ek{m['annex']}"
    return f"{doc}-m{m['art']}{(m['letter'] or '').lstrip('/')}"


def gold_chunk_ids(cell: str) -> list[str]:
    if not cell or cell.startswith("None"):
        return []
    return [cid for line in cell.splitlines() if (cid := gold_chunk_id(line))]
