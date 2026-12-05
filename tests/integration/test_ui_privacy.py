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


def test_closing_the_page_keeps_nothing_linked_to_the_user(page):
    """US-08 AC3 (TC-08-3): a chat with a plate number leaves nothing behind when the page is closed.

    Closing and reopening the tab is a new Streamlit session, so a new AppTest stands for the reopened page.
    Checked: the reopened page is empty; the request to the service carries the masked question and no
    session or user id; no file in the repository is written while the chat runs.
    """
    start = time.time() - 1
    ask(page, "34 ABC 123 plakalı aracım için kırmızı ışık cezası nedir?")
    assert len(messages(page)) == 2

    sent = AskService.received[-1]
    assert set(sent) <= {"question", "client", "options"}                      # no session or user id
    assert "34 ABC 123" not in json.dumps(sent, ensure_ascii=False)             # masked before it is sent
    assert "34 ABC 123" not in " ".join(text for _, text in messages(page))     # and before it is shown

    reopened = st_testing.AppTest.from_file(str(H.APP), default_timeout=30)
    reopened.run()
    assert not reopened.exception
    assert messages(reopened) == []                                             # nothing of the earlier chat

    assert _files_changed_since(start) == []                                    # nothing written to disk
