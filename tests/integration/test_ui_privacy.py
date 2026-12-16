"""Integration: personal data on the chat page (US-08, TC-08-3).

Uses the page and the stand-in /ask service of test_ui_api_mode.py, so it runs on every pull request
without Google Cloud. Added for CHUNKY-230 (test cases), 6 Dec 2026.
"""
from __future__ import annotations

import json
import time

import pytest

import helpers as H

st_testing = pytest.importorskip("streamlit.testing.v1")
from test_ui_api_mode import AskService, ask, messages, page, service  # noqa: E402,F401  (fixtures and helpers)

pytestmark = pytest.mark.integration


def _files_changed_since(start):
    """Files under the repository changed after `start` (caches and the environment left out)."""
    skip = {".git", ".venv", ".pytest_cache", "__pycache__", "wandb"}
    changed = []
    for p in H.ROOT.rglob("*"):
        if p.is_file() and not skip & set(p.parts) and p.stat().st_mtime > start:
            changed.append(str(p.relative_to(H.ROOT)))
    return changed


@pytest.fixture
def log_file(tmp_path, monkeypatch):
    """Point the interaction log (US-13) at a temporary file. added: zehranur, CHUNKY-222"""
    path = tmp_path / "interaction-log.jsonl"
    monkeypatch.setenv("CHUNKY_LOG_PATH", str(path))
    return path


def test_closing_the_page_keeps_nothing_linked_to_the_user(page, log_file):
    """US-08 AC3 (TC-08-3) and US-13 AC4 (TC-13-4): a chat with an ID and a plate number leaves nothing behind.

    Closing and reopening the tab is a new Streamlit session, so a new AppTest stands for the reopened page.
    Checked: the user sees the question as typed inside the open chat; the request to the service carries
    the masked question and no session or user id; the interaction log holds only the masked question and
    no session or user id; the reopened page is empty; no other file in the repository is written.
    changed: zehranur, CHUNKY-222 (US-13). was: the question was also checked to be masked on screen, and no
    file at all could be written; the open chat now shows the question as typed, and the masked log is the
    one file written, outside the repository here.
    """
    start = time.time() - 1
    ask(page, "TC kimlik no 10000000146, 34 ABC 123 plakalı aracım için kırmızı ışık cezası nedir?")
    assert len(messages(page)) == 2
    assert "34 ABC 123" in " ".join(text for _, text in messages(page))         # shown as typed in the open chat

    sent = AskService.received[-1]
    assert set(sent) <= {"question", "client", "options"}                      # no session or user id
    sent_text = json.dumps(sent, ensure_ascii=False)
    assert "34 ABC 123" not in sent_text and "10000000146" not in sent_text    # masked before it is sent

    logged = log_file.read_text(encoding="utf-8")                              # US-13: one masked line
    assert "34 ABC 123" not in logged and "10000000146" not in logged
    entry = json.loads(logged.splitlines()[-1])
    assert set(entry) == {"ts", "question", "answer", "outcome", "clarifying", "articles", "seconds", "error_type"}

    reopened = st_testing.AppTest.from_file(str(H.APP), default_timeout=30)
    reopened.run()
    assert not reopened.exception
    assert messages(reopened) == []                                             # nothing of the earlier chat

    assert _files_changed_since(start) == []                                    # nothing written in the repository
