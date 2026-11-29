"""Clarifying questions and session history (US-12, AD-11).

The answer prompt (answer_v4 and later) chooses one of four actions for a question that leaves out a
detail: answer, table, assume or ask (design document, section 5, Query handling, step 6). This module
holds the parts that need no model:

- the fixed opening of a clarifying question, and a check for it;
- a rough label of the action an answer took, used to evaluate the prompt;
- the retrieval query for a later turn, which joins the user's previous question(s) to the new one;
- the session history that is passed to the generation call.
"""

import re

# Every clarifying question starts with this sentence (prompt answer_v4, rule 4d).
CLARIFY_PREFIX = "Netleştirmem gereken bir nokta var:"

# A Markdown table needs a separator row such as |---|---|.
_TABLE_ROW = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", re.MULTILINE)
# Turkish forms of "assume" in the opening sentences, e.g. "varsayıyorum", "varsayarsak", "varsayılmıştır".
_ASSUME = re.compile(r"varsay", re.IGNORECASE)


def is_clarifying(text):
    """Tell whether an answer is a clarifying question.

    Args:
        text (str | None): the model's reply.

    Returns:
        bool: True if the reply starts with CLARIFY_PREFIX (leading spaces and Markdown bold are ignored).
    """
    return (text or "").lstrip().lstrip("*_ ").startswith(CLARIFY_PREFIX)


def clarifying_options(text):
    """Return the options listed under a clarifying question.

    Args:
        text (str): a clarifying question with its options as bullet points ("- " or "* ").

    Returns:
        list[str]: the option texts in order, without the bullet; empty if the reply is not a clarifying question.
    """
    if not is_clarifying(text):
        return []
    return [m.group(1).strip() for m in re.finditer(r"^\s*[-*•]\s+(.+)$", text, re.MULTILINE)]


def answer_action(text, declined=False):
    """Label the action an answer took, for evaluation.

    The label is read from the form of the reply, in this order: a clarifying question is "ask", a
    reply whose first two sentences say what was assumed is "assume" (also when it then lists the
    other values in a table), a reply with a Markdown table is "table", and any other reply is
    "answer". A declined question is "decline".

    Args:
        text (str | None): the reply after the decline path of answer().
        declined (bool): whether answer() returned the fixed out-of-scope reply.

    Returns:
        str: one of "decline", "ask", "table", "assume", "answer".
    """
    text = text or ""
    if declined:
        return "decline"
    if is_clarifying(text):
        return "ask"
    opening = " ".join(re.split(r"(?<=[.!?])\s+", text.strip())[:2])
    if _ASSUME.search(opening):
        return "assume"
    if _TABLE_ROW.search(text):
        return "table"
    return "answer"


def previous_questions(history, n=1):
    """Return the user's last n questions from the session history.

    Args:
        history (list[dict] | None): earlier messages, oldest first, each with "role" ("user" or
            "assistant") and "content".
        n (int): how many earlier questions to return.

    Returns:
        list[str]: at most n questions, oldest first.
    """
    if not history or n <= 0:
        return []
    asked = [m["content"] for m in history if m.get("role") == "user" and m.get("content")]
    return asked[-n:]


def retrieval_query(question, history=None, n=1):
    """Build the retrieval query of a turn (AD-11).

    The first question of a session is used as it is. For a later turn, the user's previous question(s)
    are joined to the new one, so that a follow-up or a reply to a clarifying question ("Otomobil") is
    searched together with the question it refers to.

    Args:
        question (str): the current question.
        history (list[dict] | None): earlier messages of the session, oldest first.
        n (int): how many earlier questions to join (retrieval.history_questions in config/rag.yaml).

    Returns:
        str: the query text.
    """
    return " ".join(previous_questions(history, n) + [question])


def history_messages(history, n=1):
    """Return the last n completed turns of the session as chat messages for the generation call.

    A turn is a user message followed by the assistant's reply; a user message without a reply (for
    example after an error) is left out.

    Args:
        history (list[dict] | None): earlier messages of the session, oldest first.
        n (int): how many turns to keep.

    Returns:
        list[dict]: messages with only "role" and "content", oldest first, at most 2 * n of them.
    """
    if not history or n <= 0:
        return []
    turns = []
    for i, m in enumerate(history[:-1]):
        reply = history[i + 1]
        if m.get("role") == "user" and reply.get("role") == "assistant" and m.get("content") and reply.get("content"):
            turns.append([{"role": "user", "content": m["content"]}, {"role": "assistant", "content": reply["content"]}])
    return [msg for turn in turns[-n:] for msg in turn]
