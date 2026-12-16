"""Tests for the interaction log and its operator view (US-13 View the interaction log, CHUNKY-222).

Added by zehranur for CHUNKY-222. They call no model and need no index, Google Cloud login or
network; every test writes to a temporary log file, never to logs/ in the repository.

    python -m pytest tests/unit/test_interaction_log.py

Test cases: TC-13-1 (list), TC-13-2 (outcome filter), TC-13-3 (date filter), TC-13-4 (no ID or
plate number, no user link).
"""

import json
from datetime import date, timedelta

import pytest

import helpers as H
from chunky.interaction_log import FIELDS, filter_turns, read_turns, turn_date, write_turn
from chunky.privacy import PLATE_PLACEHOLDER, TC_PLACEHOLDER

pytestmark = pytest.mark.unit

VALID_TC = "10000000146"  # passes the check-digit rule; not a real person's number
PLATE = "34 ABC 123"
TODAY = date.today()


@pytest.fixture
def log_file(tmp_path, monkeypatch):
    """A temporary log file, also set as CHUNKY_LOG_PATH for code that uses the default path."""
    path = tmp_path / "interaction-log.jsonl"
    monkeypatch.setenv("CHUNKY_LOG_PATH", str(path))
    return path


@pytest.fixture
def three_turns(log_file):
    """One answered, one declined and one failed turn, as the chat page writes them (TC-13-1)."""
    write_turn("Kırmızı ışıkta geçmenin cezası nedir?", "answered",
               answer="**5 000 TL** [KTK-m47]", articles=["KTK-m47"], seconds=6.4)
    write_turn("Vergi borcumu nasıl ödeyebilirim?", "declined",
               answer="Bu konu, asistanın kullandığı altı mevzuat metninde yer almıyor.", seconds=3.7)
    write_turn("Ehliyetsiz araç kullanmanın cezası nedir?", "error", error_type="timeout")
    return log_file


def _with_day(turn, day):
    """A copy of a log entry moved to another day (the writer always uses the current time)."""
    return {**turn, "ts": f"{day.isoformat()}T12:00:00+03:00"}


# --- TC-13-4: no ID or plate number, no user link ---

def test_id_and_plate_numbers_are_masked_in_question_and_answer(log_file):
    """TC-13-4: the raw values are found nowhere in the log file; the placeholders are."""
    write_turn(f"TC kimlik no {VALID_TC}, plakam {PLATE}. Kırmızı ışık cezası ne kadar?", "answered",
               answer=f"{PLATE} plakalı aracınız için ceza 5 000 TL'dir [KTK-m47].", articles=["KTK-m47"])
    raw = log_file.read_text(encoding="utf-8")
    assert VALID_TC not in raw
    assert PLATE not in raw
    entry = json.loads(raw)
    assert TC_PLACEHOLDER in entry["question"] and PLATE_PLACEHOLDER in entry["question"]
    assert PLATE_PLACEHOLDER in entry["answer"]


def test_entry_has_only_the_allowed_fields(log_file):
    """TC-13-4: no field (session id, user id, IP address) can link an entry to a user."""
    write_turn("Kask zorunlu mu?", "answered", answer="Evet [SKUTER-m10]", articles=["SKUTER-m10"])
    entry = json.loads(log_file.read_text(encoding="utf-8"))
    assert set(entry) == set(FIELDS)
    assert not {"session", "session_id", "user", "user_id", "ip", "request_id"} & set(entry)


def test_turkish_letters_are_written_as_they_are(log_file):
    """The file stays searchable by hand: no \\u escapes for Turkish letters."""
    write_turn("Işık ihlali için ceza?", "answered", answer="Cezası şöyledir.")
    raw = log_file.read_text(encoding="utf-8")
    assert "Işık" in raw and "\\u" not in raw


# --- TC-13-1: one entry per turn, with date, masked question, outcome and articles ---

def test_every_turn_is_one_line_with_the_listed_fields(three_turns):
    """TC-13-1: three turns give three entries in order, each with the four fields of AC1."""
    turns = read_turns()
    assert [t["outcome"] for t in turns] == ["answered", "declined", "error"]
    for t in turns:
        assert turn_date(t) == TODAY
        assert t["question"]
        assert isinstance(t["articles"], list)
    assert turns[0]["articles"] == ["KTK-m47"]


def test_error_turn_has_no_answer_and_only_the_error_kind(three_turns):
    """An error keeps no answer and only its kind, never the error message (US-07 AC4)."""
    err = read_turns()[2]
    assert err["answer"] is None
    assert err["error_type"] == "timeout"
    assert err["articles"] == []


def test_unknown_outcome_is_refused(log_file):
    with pytest.raises(ValueError):
        write_turn("Soru?", "ok")
    assert not log_file.exists()


def test_missing_log_reads_as_empty(log_file):
    assert read_turns() == []


def test_broken_line_is_skipped(three_turns):
    """A line cut off by a crash does not stop the operator view from opening."""
    with three_turns.open("a", encoding="utf-8") as f:
        f.write('{"ts": "2026-12-16T22:41:11+03:00", "question": "yarım\n')
    assert len(read_turns()) == 3


# --- TC-13-2: filter by outcome ---

def test_outcome_filter_keeps_only_that_outcome(three_turns):
    """TC-13-2: filtering by "declined" shows only the declined entry."""
    kept = filter_turns(read_turns(), outcomes=["declined"])
    assert [t["outcome"] for t in kept] == ["declined"]


def test_no_outcome_filter_keeps_all(three_turns):
    assert len(filter_turns(read_turns())) == 3
    assert filter_turns(read_turns(), outcomes=[]) == []


# --- TC-13-3: filter by date ---

def test_date_filter_keeps_only_that_period(three_turns):
    """TC-13-3: today gives every entry of today; yesterday gives none."""
    turns = read_turns()
    yesterday = TODAY - timedelta(days=1)
    assert len(filter_turns(turns, start=TODAY, end=TODAY)) == 3
    assert filter_turns(turns, start=yesterday, end=yesterday) == []


def test_date_filter_bounds_are_inclusive():
    days = [date(2026, 12, 14), date(2026, 12, 15), date(2026, 12, 16)]
    turns = [_with_day({"outcome": "answered", "question": "q"}, d) for d in days]
    kept = filter_turns(turns, start=date(2026, 12, 15), end=date(2026, 12, 16))
    assert [turn_date(t) for t in kept] == days[1:]
    assert len(filter_turns(turns, start=date(2026, 12, 16))) == 1
    assert len(filter_turns(turns, end=date(2026, 12, 14))) == 1


def test_date_and_outcome_filters_together(three_turns):
    kept = filter_turns(read_turns(), start=TODAY, end=TODAY, outcomes=["answered", "error"])
    assert [t["outcome"] for t in kept] == ["answered", "error"]


# --- the operator view (src/ui/log_view.py) ---

@pytest.mark.integration
def test_log_view_lists_and_filters(three_turns):
    """TC-13-1 to TC-13-3 on the page: list, outcome filter, date filter."""
    testing = pytest.importorskip("streamlit.testing.v1")
    page = testing.AppTest.from_file(str(H.ROOT / "src" / "ui" / "log_view.py"), default_timeout=30)
    page.run()
    assert not page.exception
    assert [m.value for m in page.metric] == ["3", "1", "1", "1"]
    assert len(page.dataframe[0].value) == 3
    assert len(page.expander) == 3

    page.multiselect[0].set_value(["declined"]).run()
    assert len(page.dataframe[0].value) == 1

    tomorrow = TODAY + timedelta(days=1)
    page.multiselect[0].set_value(["answered", "declined", "error"]).run()
    page.date_input[0].set_value((tomorrow, tomorrow)).run()
    assert not page.exception
    assert [m.value for m in page.metric] == ["0", "0", "0", "0"]


@pytest.mark.integration
def test_log_view_opens_with_an_empty_log(log_file):
    testing = pytest.importorskip("streamlit.testing.v1")
    page = testing.AppTest.from_file(str(H.ROOT / "src" / "ui" / "log_view.py"), default_timeout=30)
    page.run()
    assert not page.exception
    assert page.info
