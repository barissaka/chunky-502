"""Interaction log for the operator view (US-13 View the interaction log, CHUNKY-222).

Added by zehranur for CHUNKY-222.

Each answered, declined or failed turn of the chat page is written as one JSON line to a local
file on the host laptop. The question and the answer are masked with mask_personal_data
(Turkish ID numbers and plate numbers, design document AD-10) before they are written; the
question is already masked in app.py and is masked here again on purpose, so that a later
change of the call site cannot write an unmasked question.

No session id, user id, IP address or browser data is written, so no entry links a
conversation to a user (privacy review EN-32). The log folder is listed in .gitignore.

The path can be changed with the environment variable CHUNKY_LOG_PATH (used by the tests).
"""

import json
import os
from datetime import date, datetime
from pathlib import Path

from chunky.privacy import mask_personal_data

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOG_PATH = ROOT / "logs" / "interaction-log.jsonl"

OUTCOMES = ("answered", "declined", "error")

# The only fields an entry may have. A test checks that no other field (for example a
# session or user id) is ever written (TC-13-4).
FIELDS = ("ts", "question", "answer", "outcome", "clarifying", "articles", "seconds", "error_type")


def log_path():
    """Return the path of the log file.

    Returns:
        Path: CHUNKY_LOG_PATH if set, otherwise logs/interaction-log.jsonl in the repository.
    """
    return Path(os.environ.get("CHUNKY_LOG_PATH", DEFAULT_LOG_PATH))


def write_turn(question, outcome, answer=None, articles=None, seconds=None,
               error_type=None, clarifying=False, path=None):
    """Append one turn to the interaction log.

    Args:
        question (str): the user's question (masked again here).
        outcome (str): "answered", "declined" or "error".
        answer (str | None): the text shown to the user; None for an error.
        articles (list[str] | None): the article IDs named in the answer, e.g. ["KTK-m47"].
        seconds (float | None): time from question to answer.
        error_type (str | None): short error kind ("timeout", "error"); never the error message.
        clarifying (bool): True if the reply is a clarifying question (US-12).
        path (Path | None): log file; defaults to log_path().

    Returns:
        dict: the entry as written.

    Raises:
        ValueError: if outcome is not one of OUTCOMES.
    """
    if outcome not in OUTCOMES:
        raise ValueError(f"unknown outcome: {outcome!r}")
    entry = {
        "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
        "question": mask_personal_data(question or ""),
        "answer": mask_personal_data(answer) if answer else None,
        "outcome": outcome,
        "clarifying": bool(clarifying),
        "articles": list(articles or []),
        "seconds": seconds,
        "error_type": error_type,
    }
    path = Path(path) if path else log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    # ensure_ascii=False keeps Turkish letters readable, so the file can be searched by hand.
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_turns(path=None):
    """Read all entries of the interaction log, oldest first.

    Args:
        path (Path | None): log file; defaults to log_path().

    Returns:
        list[dict]: the entries; an empty list if the file does not exist yet.
        A line that is not valid JSON (for example cut off by a crash) is skipped.
    """
    path = Path(path) if path else log_path()
    if not path.exists():
        return []
    turns = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                turns.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return turns


def turn_date(turn):
    """Return the calendar day of an entry.

    Args:
        turn (dict): a log entry.

    Returns:
        date: the local day of its "ts" field.
    """
    return datetime.fromisoformat(turn["ts"]).date()


def filter_turns(turns, start=None, end=None, outcomes=None):
    """Keep the entries of a period and of the chosen outcomes (TC-13-2, TC-13-3).

    Args:
        turns (list[dict]): log entries.
        start (date | None): first day to keep, inclusive; None = no lower bound.
        end (date | None): last day to keep, inclusive; None = no upper bound.
        outcomes (list[str] | None): outcomes to keep; None = all.

    Returns:
        list[dict]: the matching entries, in their original order.
    """
    kept = []
    for t in turns:
        day = turn_date(t)
        if start and day < start:
            continue
        if end and day > end:
            continue
        if outcomes is not None and t.get("outcome") not in outcomes:
            continue
        kept.append(t)
    return kept
