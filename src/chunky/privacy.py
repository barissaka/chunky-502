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
_TC_SPACED = re.compile(r"(?<!\d)\d{3} \d{3} \d{3} \d{2}(?!\d)")

# Province code 01-81, letters, digits; the parts may be joined directly or with spaces,
# dashes, dots or extra spaces: "34 ABC 123", "34abc123", "34-ABC-123". changed: ekindenizozturk, CHUNKY-132
_PLATE = re.compile(
    r"(?<![0-9A-Za-z])(0[1-9]|[1-7][0-9]|8[01])[\s.\-]{0,3}([A-Za-z]{1,3})[\s.\-]{0,3}([0-9]{2,5})(?![0-9A-Za-z])"
)
# Letter groups that are units or common words, not plate letters ("50 km 70", "3 ay 15").
_NOT_PLATE_LETTERS = {"km", "kg", "cc", "cm", "mm", "lt", "gr", "kw", "hp", "tl", "sn", "dk", "m", "mt", "ay", "x",
                      "il"}  # "81 il 2024": added: ekindenizozturk, CHUNKY-188, found on the development set (DPN-11)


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


def _plate_or_text(m):
    """Return the placeholder if the match has the shape of a Turkish plate, else the text itself."""
    letters, digits = m.group(2), m.group(3)
    if letters.lower() in _NOT_PLATE_LETTERS:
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
