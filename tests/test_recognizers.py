"""Recognizer-level tests.

These call ``recognizer.analyze`` directly (pattern matching + checksum
validation) which does not require a spaCy language model. Context-based
score enhancement is exercised separately by the full AnalyzerEngine and is
out of scope for these fast unit tests.

All identifiers are fabricated (see test_validators.py).
"""

import pytest

from presidio_recognizers_tr import (
    TurkishIbanRecognizer,
    TurkishIdRecognizer,
    TurkishLicensePlateRecognizer,
    TurkishPhoneRecognizer,
    TurkishSgkRecognizer,
    TurkishVknRecognizer,
)


def _entities(recognizer, text):
    results = recognizer.analyze(text, entities=recognizer.supported_entities)
    return [text[r.start : r.end] for r in results]


# --- TCKN --------------------------------------------------------------------


def test_tckn_detected_when_checksum_valid():
    rec = TurkishIdRecognizer()
    found = _entities(rec, "TC Kimlik No: 10000000146 olarak kayıtlıdır.")
    assert "10000000146" in found


def test_tckn_rejected_when_checksum_invalid():
    rec = TurkishIdRecognizer()
    # Valid 11-digit shape but a deliberately broken checksum -> dropped.
    found = _entities(rec, "Numara: 12345678901 hatalıdır.")
    assert found == []


# --- IBAN --------------------------------------------------------------------


def test_iban_detected_spaced_and_unspaced():
    rec = TurkishIbanRecognizer()
    assert _entities(rec, "IBAN: TR330006100519786457841326")
    assert _entities(rec, "IBAN: TR33 0006 1005 1978 6457 8413 26")


def test_iban_rejected_when_mod97_fails():
    rec = TurkishIbanRecognizer()
    assert _entities(rec, "Hesap TR340006100519786457841326 geçersiz") == []


# --- VKN ---------------------------------------------------------------------


def test_vkn_detected_when_checksum_valid():
    rec = TurkishVknRecognizer()
    assert "4901005989" in _entities(rec, "Vergi No: 4901005989")


def test_vkn_rejected_when_checksum_invalid():
    rec = TurkishVknRecognizer()
    assert _entities(rec, "Vergi No: 4901005988") == []


# --- Phone -------------------------------------------------------------------


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Cep: 0532 123 45 67", "0532 123 45 67"),
        ("Tel: +90 532 123 45 67", "+90 532 123 45 67"),
        ("Sabit: 0212 555 12 34", "0212 555 12 34"),
        ("Numara: 05321234567", "05321234567"),
    ],
)
def test_phone_detected(text, expected):
    rec = TurkishPhoneRecognizer()
    assert expected in _entities(rec, text)


# --- License plate -----------------------------------------------------------


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Plaka: 34 ABC 123", "34 ABC 123"),
        ("Araç: 06 K 1234", "06 K 1234"),
        ("Plaka 81AB45", "81AB45"),
    ],
)
def test_plate_detected(text, expected):
    rec = TurkishLicensePlateRecognizer()
    assert expected in _entities(rec, text)


def test_plate_invalid_province_not_matched():
    rec = TurkishLicensePlateRecognizer()
    # Province code 99 does not exist (valid range 01-81).
    assert _entities(rec, "Plaka: 99 ABC 123") == []


# --- SGK ---------------------------------------------------------------------


def test_sgk_grouped_detected():
    rec = TurkishSgkRecognizer()
    found = _entities(rec, "İşyeri Sicil: 2-1234-12-1234567-012-34-056")
    assert any("1234567" in f for f in found)


def test_sgk_bare_detected():
    rec = TurkishSgkRecognizer()
    assert _entities(rec, "SGK sicil no 12345678901234567890")
