"""Tests for clarifying questions and session history (src/chunky/clarify.py and answer(), US-12).

No model, index or network is needed: answer() is run with search and call_llm replaced.

Run from the repository root:  python -m pytest tests
"""

from chunky.clarify import (CLARIFY_PREFIX, answer_action, clarifying_options, history_messages, is_clarifying,
                            previous_questions, retrieval_query)

ASK = (f"{CLARIFY_PREFIX} Hangi yolda gidiyordunuz?\n"
       "- Yerleşim yeri içi\n- Şehirlerarası çift yönlü yol\n- Bölünmüş yol\n- Otoyol")
SESSION = [
    {"role": "user", "content": "Kamyonla 100 ile gidiyordum, hız cezası ne kadar?"},
    {"role": "assistant", "content": ASK},
]


def test_clarifying_question_is_recognised():
    """A reply that starts with the fixed sentence is a clarifying question, also in bold."""
    assert is_clarifying(ASK)
    assert is_clarifying(f"**{CLARIFY_PREFIX}** Araç cinsi nedir?")
    assert not is_clarifying("Ceza 2.000 TL'dir [KTK-m51].")
    assert not is_clarifying(None)


def test_options_are_read_from_the_bullets():
    """The options under a clarifying question are returned in order; other replies have none."""
    assert clarifying_options(ASK) == ["Yerleşim yeri içi", "Şehirlerarası çift yönlü yol", "Bölünmüş yol", "Otoyol"]
    assert clarifying_options("- Otomobil\n- Kamyon") == []


def test_action_labels():
    """Each reply form gets its action label; a declined question is 'decline'."""
    table = "| Durum | Ceza |\n|---|---|\n| İlk defa | 25.000 TL [KTK-m48] |"
    assume = "Aracınızın otomobil olduğunu varsayıyorum. Sınır 120 km/s'dir [KTY-m100]."
    assert answer_action(ASK) == "ask"
    assert answer_action(table) == "table"
    assert answer_action(assume) == "assume"
    assert answer_action("Ceza 8.000 TL'dir [KTK-m51].") == "answer"
    assert answer_action("Bu konu, asistanın kullandığı altı mevzuat metninde yer almıyor.", declined=True) == "decline"


def test_assumption_with_a_table_of_the_other_values_is_assume():
    """An answer that states its assumption first and then lists the other values in a table is 'assume'."""
    text = ("İlk ihlal olduğunu varsayıyorum. Ceza 5.000 TL'dir [KTK-m47].\n\n"
            "| İhlal | Ceza |\n|---|---|\n| 2. kez | 10.000 TL [KTK-m47] |")
    assert answer_action(text) == "assume"


def test_assumption_late_in_the_answer_is_not_assume():
    """Only the first two sentences count: a later 'varsayılır' does not make the reply an assume answer."""
    text = "Ceza 2.500 TL'dir [KTK-m78]. Belge geri alınmaz. Dört ihlalde aksi varsayılır."
    assert answer_action(text) == "answer"


def test_retrieval_query_joins_the_previous_question():
    """The first turn is searched as it is; a reply is searched with the question it answers."""
    assert retrieval_query("Hız sınırı kaç?") == "Hız sınırı kaç?"
    assert retrieval_query("Bölünmüş yolda.", SESSION) == "Kamyonla 100 ile gidiyordum, hız cezası ne kadar? Bölünmüş yolda."
    assert retrieval_query("Bölünmüş yolda.", SESSION, n=0) == "Bölünmüş yolda."


def test_previous_questions_keeps_the_last_n():
    """Only user messages are questions, and only the last n are kept."""
    history = SESSION + [{"role": "user", "content": "Peki otoyolda?"}, {"role": "assistant", "content": "..."}]
    assert previous_questions(history, 1) == ["Peki otoyolda?"]
    assert previous_questions(history, 2) == ["Kamyonla 100 ile gidiyordum, hız cezası ne kadar?", "Peki otoyolda?"]


def test_history_messages_keep_completed_turns_only():
    """A question without a reply (for example after an error) is not passed to the model."""
    history = [{"role": "user", "content": "Soru 1"}, {"role": "user", "content": "Soru 2"},
               {"role": "assistant", "content": "Cevap 2", "result": {}}]
    assert history_messages(history, 1) == [{"role": "user", "content": "Soru 2"},
                                            {"role": "assistant", "content": "Cevap 2"}]
    assert history_messages(history, 0) == []
    assert history_messages(None) == []


def _run(monkeypatch, reply, question, history=None, history_questions=1):
    """Run answer() with search and call_llm replaced, and return its result and what they received.

    Args:
        monkeypatch: the pytest fixture.
        reply (str): the model's reply.
        question (str): the question of this turn.
        history (list[dict] | None): earlier messages of the session.
        history_questions (int): retrieval.history_questions.

    Returns:
        tuple[dict, dict]: the result of answer() and {"query": ..., "messages": ...}.
    """
    import chunky.answer as ans

    seen = {}
    payload = [{"chunk_id": "KTK-m51", "doc_code": "KTK", "text": "Hız sınırlarını aşanlara ceza verilir.",
                "doc_title": "KTK", "article_label": "Madde 51", "article_heading": "", "version_date": "2026-07-31"}]

    def fake_search(q, e, i, k, sparse_weight):
        seen["query"] = q
        return [(0.9, payload[0])]

    def fake_llm(messages, gen):
        seen["messages"] = messages
        return reply, {}

    monkeypatch.setattr(ans, "search", fake_search)
    monkeypatch.setattr(ans, "call_llm", fake_llm)
    cfg = {"retrieval": {"top_k": 8, "sparse_weight": 0.3, "expand_refs": False, "history_questions": history_questions},
           "generation": {"prompt": "answer_v4", "model": "test-model"}}
    return ans.answer(question, None, (None, None, payload), cfg, history=history), seen


def test_answer_flags_a_clarifying_question(monkeypatch):
    """A clarifying reply is flagged, cites nothing and is not declined."""
    result, seen = _run(monkeypatch, ASK, SESSION[0]["content"])
    assert result["clarifying"] and not result["declined"] and result["cited"] == []
    assert seen["query"] == SESSION[0]["content"]
    assert [m["role"] for m in seen["messages"]] == ["system", "user"]


def test_answer_passes_the_previous_turn(monkeypatch):
    """The reply to a clarifying question is searched with the question and sent after the earlier turn."""
    result, seen = _run(monkeypatch, "Ceza 2.000 TL'dir [KTK-m51].", "Bölünmüş yolda.", history=SESSION)
    assert seen["query"] == "Kamyonla 100 ile gidiyordum, hız cezası ne kadar? Bölünmüş yolda."
    assert result["retrieval_query"] == seen["query"]
    assert [m["role"] for m in seen["messages"]] == ["system", "user", "assistant", "user"]
    assert seen["messages"][2]["content"] == ASK
    assert seen["messages"][3]["content"].endswith("Question: Bölünmüş yolda.")
    assert not result["clarifying"] and result["cited"] == ["KTK-m51"]


def test_history_can_be_switched_off(monkeypatch):
    """With retrieval.history_questions = 0 the earlier turn is neither searched nor sent."""
    _, seen = _run(monkeypatch, "Ceza 2.000 TL'dir [KTK-m51].", "Bölünmüş yolda.", history=SESSION, history_questions=0)
    assert seen["query"] == "Bölünmüş yolda."
    assert [m["role"] for m in seen["messages"]] == ["system", "user"]


def test_key_numbers_are_found_in_either_form():
    """Thousands dots, decimal commas and number words are accepted; a part of a larger number is not."""
    from chunky.metrics import key_number_recall

    answer = "İlk defada 25.000 TL ceza ve belge altı ay geri alınır; sınır 0,50 promildir."
    assert key_number_recall(answer, "25000; 6; 0.50") == 1.0
    assert key_number_recall("Ceza 12.000 TL'dir.", "2000") == 0.0
    assert key_number_recall("Sınır 120 km/s.", ["120", "10"]) == 0.5
    assert key_number_recall("Metin", "") is None
    assert key_number_recall("Ceza 2\u202f000 TL, sınır 85 km/s.", "85; 2000") == 1.0
    assert key_number_recall("Ceza 6 000 TL.", "6000") == 1.0
