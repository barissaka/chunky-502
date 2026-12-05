"""Unit tests for the interface texts (src/ui/texts.py) and their use in app.py.

Stories: US-09 (everything in Turkish), US-07 (error messages say what to do, no technical details),
US-10 (at least 3 examples), US-05 (six document names).
"""
import re

import pytest

import helpers as H
from texts import DOC_NAMES, T

pytestmark = pytest.mark.unit

ERROR_KEYS = ["err_bad_request", "err_model_unavailable", "err_auth", "err_permission", "err_index_missing",
              "err_timeout", "err_connection", "err_generic"]
TURKISH = re.compile(r"[çğıöşüÇĞİÖŞÜ]")


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def test_every_key_used_in_app_exists():
    used = set(re.findall(r'T\["(\w+)"\]', H.APP.read_text(encoding="utf-8")))
    assert used, "no T[...] keys found in app.py"
    assert not used - set(T), f"missing in texts.T: {sorted(used - set(T))}"


def test_no_text_is_empty():
    assert all(s.strip() for s in _strings(T))


def test_at_least_three_example_questions():
    assert len(T["examples"]) >= 3 and all(q.endswith("?") for q in T["examples"])


@pytest.mark.parametrize("key", ERROR_KEYS)
def test_error_message_is_turkish_and_has_no_technical_details(key):
    msg = T[key]
    assert TURKISH.search(msg), "message should be Turkish"
    assert not re.search(r"Traceback|Exception|Error\b|File \"|\bline \d+", msg)


@pytest.mark.parametrize("key", ERROR_KEYS)
def test_error_message_says_what_to_do_next(key):
    """US-07 AC1: what happened and what the user can do next (retry, wait, check, run)."""
    assert re.search(r"tekrar deneyin|biraz sonra|emin olun|çalıştırıp|kontrol edip", T[key]), T[key]


def test_placeholder_and_buttons_are_turkish():
    for key in ("input_placeholder", "new_chat", "ask_heading", "spinner_answering", "opt_show_text"):
        assert TURKISH.search(T[key]) or key == "new_chat", key
    assert T["new_chat"] == "Yeni Sohbet"


def test_refusal_texts_cover_every_reason_of_the_ask_contract():
    assert {"out_of_scope", "injection", "empty_or_invalid", "not_in_corpus", "default"} <= set(T["refusal"])


def test_document_names_cover_the_six_texts():
    assert set(DOC_NAMES) == set(H.DOC_CODES)


@pytest.mark.parametrize("key", ERROR_KEYS)
def test_error_message_names_no_code_address_or_command(key):
    """US-07 AC4: no status code, URL, project id or terminal command in what the user reads."""
    assert not re.search(r"\{|gcloud|python -m|https?://|di502", T[key]), T[key]


def test_retry_and_delay_texts_exist():
    """US-07 AC2: the delay notice and the retry button have Turkish texts."""
    assert "gecik" in T["delay_notice"].lower() and T["retry"] == "Tekrar dene"
    assert T["empty_question"].strip()

def test_mistakes_and_revaluation_notice_is_on_every_page():
    """TC-09-3 (Major Activities rows 31-32): the notice is drawn with CSS, so AppTest cannot see it."""
    notice = T["ai_notice"]
    assert "hata yapabilir" in notice and "yeniden değerleme" in notice
    assert "T['ai_notice']" in H.APP.read_text(encoding="utf-8")
