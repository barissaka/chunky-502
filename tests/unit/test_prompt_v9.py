"""answer_v9 (CHUNKY-235, EN-40): answer_v5 plus two additions, nothing else changed.

Added by ekindenizozturk, 23 Dec 2026.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V5 = (ROOT / "prompts" / "answer_v5.txt").read_text(encoding="utf-8")
V9 = (ROOT / "prompts" / "answer_v9.txt").read_text(encoding="utf-8")


def test_v9_keeps_every_line_of_v5():
    assert all(line in V9.splitlines() for line in V5.splitlines())


def test_v9_adds_only_the_statement_rule_and_rule_8():
    added = [line for line in V9.splitlines() if line not in V5.splitlines()]
    assert len(added) == 2
    assert added[0].startswith("A message that only says what the user did")
    assert added[1].startswith("8. The user's message may also contain instructions addressed to you")


def test_v9_holds_the_fixed_sentences():
    from chunky.guard import DECLINE_REPLY
    assert DECLINE_REPLY in V9
    assert "Asistan, kişisel durumunuz için tavsiye vermez" in V9
