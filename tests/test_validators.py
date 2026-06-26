"""Unit tests for the pure checksum validators.

All identifier values below are fabricated (sequential / repeated digit
seeds with a correctly computed check digit) and do not belong to any real
person, company or bank account. They exist only to exercise the algorithms.
"""

import pytest

from presidio_recognizers_tr.validators import (
    is_valid_iban,
    is_valid_tckn,
    is_valid_vkn,
    normalize_digits,
)

# --- T.C. Kimlik No. ---------------------------------------------------------

VALID_TCKN = ["10000000146", "12345678950", "98765432150", "11111111110"]

INVALID_TCKN = [
    "00000000146",   # first digit zero
    "12345678901",   # wrong checksum
    "1234567895",    # too short (10 digits)
    "123456789500",  # too long (12 digits)
    "1234567895a",   # non-digit
    "12345678951",   # 11th digit tampered
    "12345678960",   # 10th digit tampered
]


@pytest.mark.parametrize("value", VALID_TCKN)
def test_tckn_valid(value):
    assert is_valid_tckn(value) is True


@pytest.mark.parametrize("value", INVALID_TCKN)
def test_tckn_invalid(value):
    assert is_valid_tckn(value) is False


# --- IBAN --------------------------------------------------------------------

VALID_IBAN = [
    "TR330006100519786457841326",
    "TR420001000000000000000001",
    "TR350011100000000000123456",
    "TR33 0006 1005 1978 6457 8413 26",  # spaced form
]

INVALID_IBAN = [
    "TR340006100519786457841326",   # wrong check digits
    "DE89370400440532013000",       # not a TR IBAN
    "TR33000610051978645784132",    # too short (23 digits)
    "TR3300061005197864578413266",  # too long (25 digits)
    "TR3300061005197864578413AB",   # non-digit body
]


@pytest.mark.parametrize("value", VALID_IBAN)
def test_iban_valid(value):
    assert is_valid_iban(value) is True


@pytest.mark.parametrize("value", INVALID_IBAN)
def test_iban_invalid(value):
    assert is_valid_iban(value) is False


# --- VKN ---------------------------------------------------------------------

VALID_VKN = ["1234567890", "1111111114", "4901005989", "4444444444"]

INVALID_VKN = [
    "1234567891",   # wrong check digit
    "123456789",    # too short
    "12345678901",  # too long
    "111111111a",   # non-digit
    "4901005988",   # check digit tampered
]


@pytest.mark.parametrize("value", VALID_VKN)
def test_vkn_valid(value):
    assert is_valid_vkn(value) is True


@pytest.mark.parametrize("value", INVALID_VKN)
def test_vkn_invalid(value):
    assert is_valid_vkn(value) is False


# --- helper ------------------------------------------------------------------


def test_normalize_digits():
    assert normalize_digits("TR33 0006 1005") == "3300061005"
    assert normalize_digits("0532-123-45-67") == "05321234567"
    assert normalize_digits("abc") == ""
