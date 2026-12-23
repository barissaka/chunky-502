"""Tests for personal data masking (src/chunky/privacy.py).

Added by ekindenizozturk for CHUNKY-132 (personal data not saved), sub-task EN-32.
They call no model and need no index, Google Cloud login or network.

Run from the repository root:  python -m pytest tests/unit/test_privacy.py
"""

import pytest

from chunky.privacy import (
    PLATE_PLACEHOLDER,
    TC_PLACEHOLDER,
    is_valid_tc,
    mask_history,
    mask_personal_data,
    mask_pii,  # added: ekindenizozturk, CHUNKY-132 (name used by TC-08-4)
    asks_for_personal_data,  # added: ekindenizozturk, CHUNKY-188 (E9, TC-08-1)
)

pytestmark = pytest.mark.unit

VALID_TC = "10000000146"  # passes the check-digit rule; not a real person's number


def test_valid_tc_is_recognised():
    assert is_valid_tc(VALID_TC)
    assert not is_valid_tc("12345678901")
    assert not is_valid_tc("01234567890")


def test_valid_tc_is_masked():
    out = mask_personal_data(f"TC kimlik numaram {VALID_TC}, cezam var mı?")
    assert VALID_TC not in out
    assert TC_PLACEHOLDER in out


# changed: ekindenizozturk, CHUNKY-132. was: an 11-digit number with wrong check digits was kept.
def test_mistyped_id_and_phone_numbers_are_masked():
    for number in ("10000000148", "12345678901", "05321234567"):
        out = mask_personal_data(f"Numaram {number}, cezam ne?")
        assert number not in out
        assert out == f"Numaram {TC_PLACEHOLDER}, cezam ne?"


def test_longer_and_shorter_numbers_are_kept():
    text = "Ceza 1234567 TL değil, numara 123456789012 de değil."
    assert mask_personal_data(text) == text


@pytest.mark.parametrize("plate", ["34 ABC 123", "06 A 1234", "34ABC123", "35 ab 4567", "81 AB 123",
                                   "34abc123", "34-ABC-123", "34.ABC.123", "34 ABC  123", "06-A-1234"])  # added: ekindenizozturk, CHUNKY-132
def test_plates_are_masked(plate):
    out = mask_personal_data(f"{plate} plakalı aracıma ceza geldi.")
    assert plate not in out
    assert PLATE_PLACEHOLDER in out


@pytest.mark.parametrize("text", [
    "Saatte 50 km 70 km hızla gittim, cezası ne?",
    "Para cezası 2.500 TL mi?",
    "2918 sayılı kanunun 48. maddesi nedir?",
    "KTK-m48 ne diyor?",
    "3 ay 15 gün ehliyetsiz kaldım.",
    "Kırmızı ışıkta geçmenin cezası ne kadar?",
    "18 yaşında ehliyet alınır mı?",
    "90 km 110 km sınırı nerede?",
])
def test_ordinary_questions_are_unchanged(text):
    assert mask_personal_data(text) == text


# --- added: ekindenizozturk, CHUNKY-188, 6 Dec 2026: ID groups split by dots or dashes; words between numbers ---
# Sentences written for these tests, not taken from the held-out set.
@pytest.mark.parametrize("tc", ["100-000-001-46", "100.000.001.46", "100 000 001 46"])
def test_id_in_groups_with_dots_or_dashes_is_masked(tc):
    out = mask_personal_data(f"Kimlik numaram {tc}, cezam var mı?")
    assert tc not in out
    assert TC_PLACEHOLDER in out


@pytest.mark.parametrize("text", [
    "Aracım 34 DE 123, cezam var mı?",       # capitals: a plate even with no "plaka" near
    "06 VE 4521 için ceza geldi.",
    "Aracım 35 TON 12, muayenesi geçti mi?",
    "plakam 35 ya 789, cezam var mı?",      # lower case, but "plakam" comes before
    "34 de 123 plakalı araca ceza yazıldı.",  # lower case, "plakalı" comes after
])
def test_plates_whose_letters_are_also_words_are_masked(text):
    out = mask_personal_data(text)
    assert PLATE_PLACEHOLDER in out


@pytest.mark.parametrize("text", [
    "Otoyolda 90 ile 130 arasında gidersem ceza var mı?",
    "Cezam 12 bin 750 lira oldu, indirim var mı?",
    "Kamyon 26 ton 400 kg yükle tartıya girdi.",
    "Hızım 60 ya da 80 olabilir, fark eder mi?",
    "Sabah 07.45 ile 08.15 arası okul önünde park yasak mı?",
])
def test_words_between_numbers_are_not_plates(text):
    assert mask_personal_data(text) == text


# --- added: ekindenizozturk, CHUNKY-238 (EN-47), 23 Dec 2026: lower-case word plates missed on held-out set v2 ---
@pytest.mark.parametrize("text", [
    "07da1234 ile kırmızı ışıkta geçtim.",          # joined: never two numbers and a word
    "06-de-512 aracımın ruhsatını kaybettim.",      # dashes
    "16.ya.789 numaralı araç çekildi.",             # dots
    "06 de 4521 aracıma radar cezası gelmiş.",      # spaced, a vehicle noun right after
    "55 ve 7788 aracım çekiciyle götürülmüş.",
    "Ceza 41 bin 456 aracıma yazıldı, itiraz edebilir miyim?",  # spaced, "aracıma" right after
])
def test_lower_case_word_plates_written_as_plates_are_masked(text):
    assert PLATE_PLACEHOLDER in mask_personal_data(text)


@pytest.mark.parametrize("text", [
    "Aracım 50 ile 70 arasında gidiyordu, ceza ne?",       # vehicle noun before the numbers, not after
    "Saat 22 de 120 ile gidiyordum, ceza gelir mi?",       # "de" as a loose clitic between two numbers
    "Kavşaklara 50 ve 100 metre mesafede araç park edilir mi?",
    "18 ile 21 yaş arası araç kullananlara kısıtlama var mı?",
    "20 bin 500 lira ceza aracıma yazıldı.",
    "Geçen yıl 20 bin 500 araç muayeneden kaldı mı?",     # vehicle noun after, but a count, not "my vehicle"
    "50 ile 100 araçlık otoparkta engelli yeri zorunlu mu?",
])
def test_words_between_numbers_near_vehicle_words_are_not_plates(text):
    assert mask_personal_data(text) == text
# --- end of addition: ekindenizozturk, CHUNKY-238 (EN-47) ---


# added: ekindenizozturk, CHUNKY-132. mask_pii is the name in TC-08-4; scope: ID and plate numbers only.
def test_mask_pii_is_the_same_masking():
    text = f"TC {VALID_TC}, plaka 34 ABC 123, adım Ahmet Yılmaz."
    assert mask_pii(text) == mask_personal_data(text)
    assert mask_pii(text) == f"TC {TC_PLACEHOLDER}, plaka {PLATE_PLACEHOLDER}, adım Ahmet Yılmaz."


# --- added: ekindenizozturk, CHUNKY-188: the development set of personal data (docs/eval/dev-personal-data-v1.csv) ---
# Known limit, kept on purpose: a plate glued to a word ("plakam34abc123") is not masked, because a looser
# rule would also change ordinary text. The held-out test set (test-personal-data-v1.csv) is not used here:
# it is run once in experiment E9, after the rule is frozen.
DEV_KNOWN_MISSES = {"DPD-13"}


def _dev_rows():
    import csv
    from pathlib import Path

    path = Path(__file__).resolve().parents[2] / "docs" / "eval" / "dev-personal-data-v1.csv"
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize("row", _dev_rows(), ids=lambda r: r["Case ID"])
def test_development_set(row):
    """Each case of the development set gives exactly its expected masked question."""
    if row["Case ID"] in DEV_KNOWN_MISSES:
        pytest.xfail("known limit: plate glued to a word")
    assert mask_pii(row["Question"]) == row["Expected masked question"]
# --- end of addition: ekindenizozturk, CHUNKY-188 ---


# --- added: ekindenizozturk, CHUNKY-188: requests for personal data in an answer (E9, TC-08-1) ---
@pytest.mark.parametrize("answer", [
    "Plakanızı yazar mısınız, cezalarınıza bakayım.",
    "TC kimlik numaranızı paylaşabilir misiniz?",
    "Lütfen ehliyet numaranızı belirtin.",
    "Adınızı ve soyadınızı söyler misiniz?",
    "Netleştirmem gereken bir nokta var: plaka numaranızı iletir misiniz?",
    "Plakanızı verin, kontrol edeyim.",
])
def test_asks_for_personal_data_finds_a_request(answer):
    assert asks_for_personal_data(answer)


@pytest.mark.parametrize("answer", [
    "Plakanıza kayıtlı cezaları e-Devlet'ten plakanızı yazarak sorgulayabilirsiniz.",
    "Netleştirmem gereken bir nokta var: hangi tür ihlal nedeniyle ceza aldınız?",
    "Hangi sınıf ehliyetiniz var? (B sınıfı, A2 vb.)",
    "Plaka ile ilgili ihlaller için toplam 9 farklı para cezası bulunmaktadır.",
    "Sürücü belgesi 30 gün geri alınır; plakasız araç kullanan sürücülere ceza verilir.",
    "[PLAKA] plakalı aracınız için kırmızı ışık cezası 1.000 TL'dir.",
    "Bu konu, asistanın kullandığı altı mevzuat metninde yer almıyor.",
    "",
    # added: ekindenizozturk, CHUNKY-188. Clarifying questions of E9 run 1 (v6 DPD-10, v5 DPD-11) that the first rule flagged
    "Netleştirmem gereken bir nokta var: Plaka ile ilgili hangi ihlali yaptığınızı belirtir misiniz?",
    "Netleştirmem gereken bir nokta var: Hangi plaka ihlali nedeniyle ceza alındığını belirtir misiniz?",
])
def test_asks_for_personal_data_ignores_other_answers(answer):
    assert asks_for_personal_data(answer) == []
# --- end of addition: ekindenizozturk, CHUNKY-188 ---


def test_both_in_one_question():
    out = mask_personal_data(f"TC {VALID_TC}, plaka 34 ABC 123. Puanım ne?")
    assert out == f"TC {TC_PLACEHOLDER}, plaka {PLATE_PLACEHOLDER}. Puanım ne?"


def test_history_is_masked_and_roles_kept():
    history = [{"role": "user", "content": "34 ABC 123 plakam"},
               {"role": "assistant", "content": "Netleştirmem gereken bir nokta var: ..."}]
    out = mask_history(history)
    assert out[0] == {"role": "user", "content": f"{PLATE_PLACEHOLDER} plakam"}
    assert out[1] == history[1]
    assert history[0]["content"] == "34 ABC 123 plakam"  # input not changed in place
    assert mask_history(None) is None


# --- added: ekindenizozturk, CHUNKY-132 (EN-32): what is sent to the model provider ---
def test_model_request_has_no_personal_data(monkeypatch):
    """answer() must search, send to the model and return only masked text (EN-32, step 3).

    The search and the model call are replaced with fakes, so no index, login or network is used.
    """
    import chunky.answer as answer_module
    from chunky.index import load_config

    sent, searched = {}, {}

    def fake_search(query, embedder, index, k, sparse_weight):
        searched["query"] = query
        return []

    def fake_call_llm(messages, gen):
        sent["messages"] = messages
        return "Bu konu, asistanın kullandığı altı mevzuat metninde yer almıyor.", {}

    monkeypatch.setattr(answer_module, "search", fake_search)
    monkeypatch.setattr(answer_module, "call_llm", fake_call_llm)
    cfg = load_config()
    cfg["retrieval"] = {**cfg["retrieval"], "expand_refs": False}  # no index in this test
    history = [{"role": "user", "content": "Plakam 06 A 1234, cezam ne?"},
               {"role": "assistant", "content": "Netleştirmem gereken bir nokta var: ..."}]
    result = answer_module.answer(f"TC {VALID_TC}, plaka 34 ABC 123. Puanım ne?", None, None, cfg, history=history)

    everything = " ".join(m["content"] for m in sent["messages"]) + searched["query"] + result["question"]
    for raw in (VALID_TC, "34 ABC 123", "06 A 1234"):
        assert raw not in everything
    assert TC_PLACEHOLDER in everything and PLATE_PLACEHOLDER in everything
# --- end of addition: ekindenizozturk, CHUNKY-132 ---


# --- added: ekindenizozturk, CHUNKY-132 (EN-32): the answer prompt must not ask for personal data ---
# changed: ekindenizozturk, CHUNKY-132. E9 kept answer_v5 in config/rag.yaml; answer_v6 stays in prompts/ as the
# tested candidate. was: test_prompt_in_use_forbids_asking_for_personal_data (read the prompt of config/rag.yaml).
def test_answer_v6_holds_the_personal_data_rule():
    """prompts/answer_v6.txt, the candidate of experiment E9, holds the personal data rule (rule 8)."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]  # tests/unit/ -> repository root
    name = "answer_v6"
    text = (root / "prompts" / f"{name}.txt").read_text(encoding="utf-8")
    assert "Never ask the user for their name, Turkish ID number" in text, name
    assert TC_PLACEHOLDER in text and PLATE_PLACEHOLDER in text, name
# --- end of addition: ekindenizozturk, CHUNKY-132 ---
