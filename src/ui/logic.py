"""Chunky web interface: the logic of the page that needs no Streamlit.

Jira: US-07 / CHUNKY-185 (error messages, delay notice), US-01 / CHUNKY-163 (blank and long questions),
US-05 / CHUNKY-138 (coverage note).
Tests: tests/unit/test_pending_features.py (check_question, local_error, load_documents, coverage_markdown).

Kept apart from app.py because app.py draws the page as soon as it is imported, so its functions
cannot be called from a unit test. Everything here is plain Python and imports no Streamlit.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import requests
import yaml

from texts import T

# added: zehranur, CHUNKY-138 (US-05). The document set of D1; the page reads it, nothing is copied into texts.py.
DOCS_YAML = Path(__file__).resolve().parents[2] / "data" / "legal" / "documents.yaml"

MAX_QUESTION_CHARS = 1000


class UIError(Exception):
    """Error whose message is a Turkish text from ``texts.T``, shown to the user as is."""


class DelayError(UIError):
    """The answer did not come within the time limit (US-07 AC2).

    The page shows the message together with the delay notice and the "Tekrar dene" button.
    """


def check_question(text: str | None) -> tuple[str | None, str | None]:
    """Check the user's question before it is sent (US-01 AC4).

    Args:
        text: the text typed in the question box or the label of the button that was pressed.

    Returns:
        tuple: ``(question, None)`` for a normal question, stripped of leading and trailing
        spaces; ``(None, "empty_question")`` for an empty or blank text, which must not be sent;
        ``(first MAX_QUESTION_CHARS characters, "input_too_long")`` for a longer text. The second
        item is a key of ``texts.T``.
    """
    q = (text or "").strip()
    if not q:
        return None, "empty_question"
    if len(q) > MAX_QUESTION_CHARS:
        return q[:MAX_QUESTION_CHARS], "input_too_long"
    return q, None


def local_error(e: Exception, project: str) -> str:
    """Turn an error of the local pipeline into a Turkish message that says what to do next.

    Moved from app.py (``_local_error``). Only the class name of the error and a hint for the
    developer are printed to the terminal; ``str(e)`` is not printed because it may hold the
    user's question (US-08).

    Args:
        e: the exception raised by ``chunky.answer.answer``.
        project: the Google Cloud project of ``config/rag.yaml``; used in the terminal hint only.

    Returns:
        str: the text of ``texts.T`` for the failure: ``err_auth`` (no or expired Google Cloud
        login), ``err_permission`` (HTTP 401/403/404), ``err_model_unavailable`` (HTTP 429/5xx or a
        network error), ``err_timeout`` (no reply within ``generation.timeout_s``) or
        ``err_generic`` (anything else). The texts hold no technical details (US-07 AC4).
    """
    name = type(e).__name__
    print(f"[app] local pipeline error: {name}", flush=True)
        # changed: zehranur, CHUNKY-185 (US-07, found in E8). was: TransportError fell through to err_generic.
    # google.auth.exceptions.TransportError: the login token could not be refreshed because of the network.
    # Checked first, because its message can contain "credentials" (that would make it err_auth).
    if name == "TransportError":
        print("[app] hint: network error while refreshing the Google Cloud login; check the connection", flush=True)
        key = "err_model_unavailable"
    elif name in ("DefaultCredentialsError", "RefreshError") or "credentials" in str(e).lower():
        print("[app] hint: run `gcloud auth application-default login` and reload the page", flush=True)
        key = "err_auth"
    elif isinstance(e, requests.exceptions.HTTPError) and e.response is not None:
        status = e.response.status_code
        if status in (401, 403, 404):
            print(f"[app] hint: HTTP {status}; check that your account can use the project {project}", flush=True)
            key = "err_permission"
        elif status in (429, 500, 502, 503):
            key = "err_model_unavailable"
        else:
            key = "err_generic"
    elif isinstance(e, requests.exceptions.Timeout):  # must come before RequestException (Timeout is a subclass)
        key = "err_timeout"
    elif isinstance(e, requests.exceptions.RequestException):
        key = "err_model_unavailable"
    else:
        key = "err_generic"
    # The texts have no {code} or {project} any more; format() keeps working if one is added back.
    code = getattr(getattr(e, "response", None), "status_code", name)
    return T[key].format(code=code, project=project)


# --- added: zehranur, CHUNKY-138 (US-05 AC1-AC3) ---
def load_documents(path: Path = DOCS_YAML) -> list[dict]:
    """Read the document set (D1) for the coverage note.

    Args:
        path: the document register, ``data/legal/documents.yaml`` by default.

    Returns:
        list[dict]: one item per text, in the order of the register, with ``code`` (``doc_code``),
        ``title`` (``doc_title``), ``url`` (``source_url``) and ``accessed`` (the retrieval date as
        ``datetime.date``, or ``None`` when the register has none).
    """
    with open(path, encoding="utf-8") as f:
        documents = yaml.safe_load(f)["documents"]
    out = []
    for d in documents:
        accessed = d.get("accessed")
        if isinstance(accessed, str):
            accessed = date.fromisoformat(accessed)
        out.append({"code": d["doc_code"], "title": d["doc_title"], "url": d["source_url"], "accessed": accessed})
    return out


def coverage_markdown(documents: list[dict]) -> str:
    """Build the coverage note shown under the heading: the note, then one line per text.

    Each line is a Markdown link to the official source (Streamlit opens it in a new tab) followed by
    the retrieval date as DD.MM.YYYY. A text without a retrieval date gets no date (US-05 AC3: "where a
    text has a retrieval date").

    Args:
        documents: the list returned by ``load_documents``.

    Returns:
        str: Markdown text.
    """
    lines = [T["coverage_note"], ""]
    for d in documents:
        if d["accessed"]:
            lines.append("- " + T["coverage_item"].format(title=d["title"], url=d["url"],
                                                          accessed=d["accessed"].strftime("%d.%m.%Y")))
        else:
            lines.append(f"- [{d['title']}]({d['url']})")
    return "\n".join(lines)
# --- end of addition: zehranur, CHUNKY-138 ---
