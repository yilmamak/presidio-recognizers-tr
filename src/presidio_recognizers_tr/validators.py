"""Checksum / structural validators for Turkish identifiers.

These helpers are deliberately dependency-free so they can be reused and
unit-tested in isolation from Microsoft Presidio. Each function accepts a
raw candidate string (which may contain spaces or separators), normalises it,
and returns ``True`` only when the value is structurally valid.

References (public standards):
  * T.C. Kimlik No. checksum: official Nüfus ve Vatandaşlık İşleri rule
    (10th and 11th digit verification).
  * IBAN check digits: ISO 13616 / ISO 7064 MOD-97-10.
  * Vergi Kimlik No. (VKN): the GİB modulo-9 weighting scheme.
"""

from __future__ import annotations

import re

__all__ = [
    "normalize_digits",
    "is_valid_tckn",
    "is_valid_iban",
    "is_valid_vkn",
]


def normalize_digits(value: str) -> str:
    """Return only the ASCII digits contained in ``value``."""
    return "".join(ch for ch in value if ch.isdigit())


def is_valid_tckn(value: str) -> bool:
    """Validate a Turkish national identification number (T.C. Kimlik No.).

    Rules:
      * Exactly 11 digits.
      * The first digit cannot be 0.
      * 10th digit = ((sum of 1st,3rd,5th,7th,9th) * 7
                       - (sum of 2nd,4th,6th,8th)) mod 10.
      * 11th digit = (sum of the first 10 digits) mod 10.
    """
    digits = normalize_digits(value)
    if len(digits) != 11:
        return False
    d = [int(c) for c in digits]
    if d[0] == 0:
        return False

    odd_sum = d[0] + d[2] + d[4] + d[6] + d[8]
    even_sum = d[1] + d[3] + d[5] + d[7]
    tenth = ((odd_sum * 7) - even_sum) % 10
    if tenth != d[9]:
        return False

    eleventh = sum(d[:10]) % 10
    if eleventh != d[10]:
        return False

    return True


_IBAN_TR_RE = re.compile(r"^TR\d{24}$")


def is_valid_iban(value: str) -> bool:
    """Validate a Turkish IBAN using the ISO 7064 MOD-97-10 checksum.

    A Turkish IBAN is ``TR`` followed by exactly 24 digits (26 chars total).
    Spaces are ignored. The check moves the first four characters to the end,
    converts letters to numbers (A=10 ... Z=35), and verifies ``mod 97 == 1``.
    """
    iban = value.replace(" ", "").upper()
    if not _IBAN_TR_RE.match(iban):
        return False

    rearranged = iban[4:] + iban[:4]
    # int(c, 36) maps 0-9 -> 0-9 and A-Z -> 10-35.
    numeric = "".join(str(int(ch, 36)) for ch in rearranged)
    return int(numeric) % 97 == 1


def is_valid_vkn(value: str) -> bool:
    """Validate a Turkish tax identification number (Vergi Kimlik No.).

    A VKN is exactly 10 digits; the 10th digit is a check digit derived from
    the GİB modulo-9 weighting algorithm applied to the first 9 digits.
    """
    digits = normalize_digits(value)
    if len(digits) != 10:
        return False
    d = [int(c) for c in digits]

    total = 0
    for i in range(9):  # positions 1..9 (0-indexed 0..8)
        tmp = (d[i] + (9 - i)) % 10
        if tmp == 9:
            total += 9
        else:
            total += (tmp * pow(2, 9 - i, 9)) % 9

    check = (10 - (total % 10)) % 10
    return check == d[9]
