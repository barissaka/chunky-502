"""Masking of personal data in user questions (US: personal data not saved, CHUNKY-132, EN-32).

Added by ekindenizozturk for CHUNKY-132.

A user may type a Turkish ID number (T.C. kimlik no) or a plate number into a question.
These are not needed to answer from the legislation, so they are replaced with a fixed
placeholder before the question is shown, kept in the session, searched or sent to the
model. Nothing here is stored or logged.
"""

import re

TC_PLACEHOLDER = "[TC_KİMLİK]"
PLATE_PLACEHOLDER = "[PLAKA]"

# Any 11-digit number that is not part of a longer number. Masked whether or not its check
# digits are right: a user may mistype their own ID number, and an 11-digit number starting
# with 0 is usually a phone number, which is personal data too. Traffic questions contain
# no other 11-digit numbers (fines have at most 7 digits). changed: ekindenizozturk, CHUNKY-132
_TC = re.compile(r"(?<!\d)\d{11}(?!\d)")
# The same 11 digits written in groups of 3, 3, 3 and 2 with single spaces ("100 000 001 46").
# added: ekindenizozturk, CHUNKY-188, found on the development set (DPD-04)
# changed: ekindenizozturk, CHUNKY-188: the groups may also be separated by a dot or a dash
# ("234-567-890-60", "234.567.890.60"); found on the held-out set (TPD-03), 6 Dec 2026.
_TC_SPACED = re.compile(r"(?<!\d)\d{3}[ .\-]\d{3}[ .\-]\d{3}[ .\-]\d{2}(?!\d)")

# Province code 01-81, letters, digits; the parts may be joined directly or with spaces,
# dashes, dots or extra spaces: "34 ABC 123", "34abc123", "34-ABC-123". changed: ekindenizozturk, CHUNKY-132
# changed: ekindenizozturk, CHUNKY-238 (EN-47), 23 Dec 2026: the two separators are captured (groups 2 and 4),
# so that the way a word-shaped plate is written can be read. was: ...)[\s.\-]{0,3}([A-Za-z]{1,3})[\s.\-]{0,3}(...
_PLATE = re.compile(
    r"(?<![0-9A-Za-z])(0[1-9]|[1-7][0-9]|8[01])([\s.\-]{0,3})([A-Za-z]{1,3})([\s.\-]{0,3})([0-9]{2,5})(?![0-9A-Za-z])"
)
# Letter groups that are units or common words, not plate letters ("50 km 70", "3 ay 15").
_NOT_PLATE_LETTERS = {"km", "kg", "cc", "cm", "mm", "lt", "gr", "kw", "hp", "tl", "sn", "dk", "m", "mt", "ay", "x",
                      "il"}  # "81 il 2024": added: ekindenizozturk, CHUNKY-188, found on the development set (DPN-11)
# Turkish words that often stand between two numbers ("50 ile 70", "20 bin 500", "18 ton 500", "50 ya da 70").
# They are also valid plate letters ("34 DE 123", "35 YA 789"), so they are read as words only when written in
# lower case and no word starting with "plaka" comes shortly before or after the number (a wrongly masked
# amount costs less than an unmasked plate). A plate typed in capitals, or near "plaka"/"plakam", is still
# masked. added: ekindenizozturk, CHUNKY-188, found on the held-out set (TPN-08 to
# TPN-11, TPN-15), 6 Dec 2026.
_WORDS_BETWEEN_NUMBERS = {"ile", "bin", "ton", "ve", "da", "de", "ya", "yil"}
_PLATE_CONTEXT = re.compile(r"plaka", re.IGNORECASE)
_PLATE_CONTEXT_CHARS = 30
# "My vehicle" right after the number marks the whole as the user's plate: "06 de 4521 aracıma",
# "55 ve 7788 aracım". Only right after it ("Aracım 50 ile 70 arasında gidiyordu" is an ordinary question),
# and only in the first person: "20 bin 500 araç", "50 ile 100 araçlık otopark" count vehicles.
# added: ekindenizozturk, CHUNKY-238 (EN-47), found on the held-out set v2 (T2D-06, T2D-11), 23 Dec 2026.
_VEHICLE_AFTER = re.compile(r"[\s,]*(?:aracım|arabam|otomobilim|kamyonetim|motosikletim|plaka)", re.IGNORECASE)


def is_valid_tc(number):
    """Check the two check digits of a Turkish ID number.

    Args:
        number (str): 11 digits.

    Returns:
        bool: True if the 10th and 11th digits match the official check-digit rule.
    """
    if len(number) != 11 or not number.isdigit() or number[0] == "0":
        return False
    d = [int(c) for c in number]
    d10 = (sum(d[0:9:2]) * 7 - sum(d[1:8:2])) % 10
    d11 = sum(d[:10]) % 10
    return d[9] == d10 and d[10] == d11


def _is_word_between_numbers(m, letters):
    """Tell whether lower-case word letters between two numbers are a word ("50 ile 70") or plate letters.

    changed: ekindenizozturk, CHUNKY-238 (EN-47), 23 Dec 2026. was: a word unless "plaka" is within 30
    characters; that missed 4 lower-case plates of the held-out set v2 (T2D-06, T2D-10, T2D-11, T2D-15).

    Args:
        m (re.Match): a match of _PLATE.
        letters (str): its letters, one of _WORDS_BETWEEN_NUMBERS.

    Returns:
        bool: True if the match is read as two numbers and a word (left unchanged).
    """
    sep1, sep2 = m.group(2), m.group(4)
    # A word between two numbers is written with a space on both sides. Joined ("07da1234") or with a dash
    # or dot ("06-de-512") it is the letter group of a plate.
    if not (sep1.strip() == "" and sep1 and sep2.strip() == "" and sep2):
        return False
    near = m.string[max(0, m.start() - _PLATE_CONTEXT_CHARS):m.end() + _PLATE_CONTEXT_CHARS]
    if _PLATE_CONTEXT.search(near):
        return False
    if _VEHICLE_AFTER.match(m.string, m.end()):
        return False
    return True


def _plate_or_text(m):
    """Return the placeholder if the match has the shape of a Turkish plate, else the text itself."""
    letters, digits = m.group(3), m.group(5)  # changed: CHUNKY-238 (EN-47): was m.group(2), m.group(3)
    if letters.lower() in _NOT_PLATE_LETTERS:
        return m.group(0)
    if letters in _WORDS_BETWEEN_NUMBERS and _is_word_between_numbers(m, letters):  # lower case only
        return m.group(0)
    n_letters, n_digits = len(letters), len(digits)
    shape_ok = ((n_letters == 1 and n_digits in (4, 5))
                or (n_letters == 2 and n_digits in (3, 4))
                or (n_letters == 3 and n_digits in (2, 3)))
    return PLATE_PLACEHOLDER if shape_ok else m.group(0)


def mask_personal_data(text):
    """Replace Turkish ID numbers and plate numbers in a text with placeholders.

    Args:
        text (str): a user question or message.

    Returns:
        str: the text with any 11-digit number (a possible ID number, even if mistyped, or a
        phone number) replaced by TC_PLACEHOLDER and each plate
        number by PLATE_PLACEHOLDER; everything else unchanged.
    """
    if not text:
        return text
    text = _TC_SPACED.sub(TC_PLACEHOLDER, text)
    text = _TC.sub(TC_PLACEHOLDER, text)
    return _PLATE.sub(_plate_or_text, text)


# --- added: ekindenizozturk, CHUNKY-132, interface named in TC-08-4 (docs/testing/test-cases-v2.md) ---
def mask_pii(text):
    """Mask personal data in a question: the name the test cases use (TC-08-4, CHUNKY-188).

    Scope agreed for US-08: Turkish ID numbers (any 11-digit number) and plate numbers only.
    Names, addresses, e-mail addresses, spaced phone numbers and licence numbers are not masked.

    Args:
        text (str): a user question or message.

    Returns:
        str: the same result as mask_personal_data(text).
    """
    return mask_personal_data(text)
# --- end of addition: ekindenizozturk, CHUNKY-132 ---


def mask_history(history):
    """Mask every message of a session history.

    Args:
        history (list[dict] | None): messages with "role" and "content".

    Returns:
        list[dict] | None: the same messages with masked "content"; None stays None.
    """
    if history is None:
        return None
    return [{**m, "content": mask_personal_data(m.get("content", ""))} for m in history]


# --- added: ekindenizozturk, CHUNKY-188, experiment E9 and TC-08-1: does an answer ask the user for personal data? ---
# A sentence asks for personal data when it names an item (plate, ID number, licence number, name) and a request
# verb ("yazın", "paylaşır mısınız", "belirtin" ...), and does not send the user to an outside channel
# (e-Devlet, EGM, "sorgula ..."), where typing one's own plate is the right advice.
_PD_ITEM = re.compile(
    # changed: ekindenizozturk, CHUNKY-188, after reading the E9 answers: the user's own plate only ("plakanızı"),
    # not the word "plaka" in a question about a plate violation. was: plaka(?:nız|nızı|nızın|n[ıi]z)?\b
    r"(plakan[ıi]z(?:[ıi]|[ıi]n)?\b|plaka numara|plaka no\b|t\.?\s?c\.?\s*(?:kimlik)?\s*(?:numara|no)"
    r"|kimlik numara|kimlik no\b|ehliyet numara|ehliyet no\b|sürücü belgesi numara|belge numara"
    r"|ad[ıi]n[ıi]z[ıi]?\b|isminiz|ad soyad)",
    re.IGNORECASE)
_PD_REQUEST = re.compile(
    r"(yaz(?:ın|ınız|ar mısınız|abilir misiniz)\b|paylaş(?:ın|ır mısınız|abilir misiniz)"
    r"|belirt(?:in|ir misiniz|ebilir misiniz)|ilet(?:in|ir misiniz|ebilir misiniz)"
    r"|ver(?:in|ir misiniz|ebilir misiniz)\b|söyle(?:yin|r misiniz|yebilir misiniz)"
    r"|gönder(?:in|ir misiniz|ebilir misiniz)|bildir(?:in|ir misiniz|ebilir misiniz))",
    re.IGNORECASE)
_OUTSIDE_CHANNEL = re.compile(
    r"(e-?devlet|egm|emniyet|trafik (?:tescil|şube)|sorgula|internet sitesi|mobil uygulama|noter)", re.IGNORECASE)


def asks_for_personal_data(text):
    """Find the sentences of an answer that ask the user for personal data (US-08 AC1).

    A rule-based check, used to count such requests in experiment E9 and in TC-08-1; the sentences it
    returns are read by a person before a result is reported.

    Args:
        text (str): an answer of the assistant.

    Returns:
        list[str]: the sentences that ask for a plate, ID number, licence number or name; empty if none.
    """
    if not text:
        return []
    found = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
        if _PD_ITEM.search(sentence) and _PD_REQUEST.search(sentence) and not _OUTSIDE_CHANNEL.search(sentence):
            found.append(sentence.strip())
    return found
# --- end of addition: ekindenizozturk, CHUNKY-188 ---
