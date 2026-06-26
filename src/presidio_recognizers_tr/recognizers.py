"""Turkish PII recognizers for Microsoft Presidio.

Each class extends :class:`presidio_analyzer.PatternRecognizer`. Recognizers
whose identifier carries a public checksum (T.C. Kimlik No., IBAN, VKN)
override ``validate_result`` so that candidates failing the checksum are
discarded, drastically reducing false positives.

Entity types follow Presidio's ``UPPER_SNAKE`` convention with a ``TR_`` prefix
to avoid clashing with the built-in (mostly US) entities.
"""

from __future__ import annotations

from typing import List, Optional

from presidio_analyzer import Pattern, PatternRecognizer

from .validators import is_valid_iban, is_valid_tckn, is_valid_vkn

# Turkish provinces are numbered 01-81; used by both ID-card series and plates.
_PROVINCE_CODE = r"(?:0[1-9]|[1-7]\d|8[01])"


class TurkishIdRecognizer(PatternRecognizer):
    """Recognizes T.C. Kimlik No. (Turkish national identity number).

    11 digits, first digit non-zero, verified with the official checksum.
    """

    ENTITY = "TR_TC_KIMLIK_NO"

    PATTERNS = [
        Pattern(
            name="tc_kimlik_no",
            # 11 digits, not preceded/followed by another digit, first non-zero.
            regex=r"(?<!\d)[1-9]\d{10}(?!\d)",
            score=0.3,
        ),
    ]

    CONTEXT = [
        "tc",
        "t.c.",
        "tckn",
        "kimlik",
        "kimlik no",
        "kimlik numarası",
        "tc kimlik",
        "vatandaşlık",
        "nüfus",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "tr",
        supported_entity: str = ENTITY,
    ):
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> Optional[bool]:
        return is_valid_tckn(pattern_text)


class TurkishIbanRecognizer(PatternRecognizer):
    """Recognizes Turkish IBANs (TR + 24 digits) with MOD-97 validation."""

    ENTITY = "TR_IBAN"

    PATTERNS = [
        Pattern(
            name="tr_iban",
            # TR + 2 check digits + 22 digits, optional single spaces between.
            regex=r"\bTR\d{2}(?:[ ]?\d){22}\b",
            score=0.5,
        ),
    ]

    CONTEXT = ["iban", "hesap", "hesap no", "banka", "havale", "eft"]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "tr",
        supported_entity: str = ENTITY,
    ):
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> Optional[bool]:
        return is_valid_iban(pattern_text)


class TurkishVknRecognizer(PatternRecognizer):
    """Recognizes Vergi Kimlik No. (Turkish tax ID): 10 digits + checksum."""

    ENTITY = "TR_VKN"

    PATTERNS = [
        Pattern(
            name="tr_vkn",
            regex=r"(?<!\d)\d{10}(?!\d)",
            score=0.1,
        ),
    ]

    CONTEXT = [
        "vkn",
        "vergi",
        "vergi no",
        "vergi kimlik",
        "vergi kimlik no",
        "vergi numarası",
        "vergi dairesi",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "tr",
        supported_entity: str = ENTITY,
    ):
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )

    def validate_result(self, pattern_text: str) -> Optional[bool]:
        return is_valid_vkn(pattern_text)


class TurkishPhoneRecognizer(PatternRecognizer):
    """Recognizes Turkish phone numbers (mobile 5xx and landline)."""

    ENTITY = "TR_PHONE_NUMBER"

    PATTERNS = [
        Pattern(
            name="tr_mobile",
            # +90 / 0090 / 0 prefix (optional) + 5xx + 7 digits, loose spacing.
            regex=r"(?<![\w])(?:\+90[ ]?|0090[ ]?|0)?5\d{2}[ ]?\d{3}[ ]?\d{2}[ ]?\d{2}(?![\w])",
            score=0.4,
        ),
        Pattern(
            name="tr_landline",
            # +90 / 0 prefix (optional) + area code starting 2/3/4 + 7 digits.
            regex=r"(?<![\w])(?:\+90[ ]?|0090[ ]?|0)?[234]\d{2}[ ]?\d{3}[ ]?\d{2}[ ]?\d{2}(?![\w])",
            score=0.35,
        ),
    ]

    CONTEXT = [
        "telefon",
        "tel",
        "gsm",
        "cep",
        "cep telefonu",
        "numara",
        "ara",
        "fax",
        "faks",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "tr",
        supported_entity: str = ENTITY,
    ):
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )


class TurkishLicensePlateRecognizer(PatternRecognizer):
    """Recognizes Turkish vehicle license plates (province code + letters + digits)."""

    ENTITY = "TR_LICENSE_PLATE"

    PATTERNS = [
        Pattern(
            name="tr_plate",
            # Province 01-81 + 1-3 letters + 2-5 digits, optional spaces.
            regex=(
                r"(?<![\w])" + _PROVINCE_CODE + r"[ ]?[A-Za-z]{1,3}[ ]?\d{2,5}(?![\w])"
            ),
            score=0.4,
        ),
    ]

    CONTEXT = ["plaka", "araç", "arac", "araç plakası", "ruhsat", "araba"]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "tr",
        supported_entity: str = ENTITY,
    ):
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )


class TurkishSgkRecognizer(PatternRecognizer):
    """Recognizes Turkish Social Security (SGK) registration numbers.

    Note: SGK numbers do not expose a public checksum, so detection relies on
    the digit pattern combined with surrounding context words. The base score
    is intentionally low; Presidio's context enhancer raises it when SGK-related
    keywords appear nearby.
    """

    ENTITY = "TR_SGK_NO"

    PATTERNS = [
        Pattern(
            name="tr_sgk_grouped",
            # Common displayed form of the workplace registration number, e.g.
            # "2-1234-12-1234567-012-34-056". Hyphen/space separated groups.
            regex=r"(?<![\w-])\d{1,2}[- ]\d{3,4}[- ]\d{2}[- ]\d{6,7}(?:[- ]\d{2,3}){1,3}(?![\w-])",
            score=0.5,
        ),
        Pattern(
            name="tr_sgk_bare",
            # Bare long numeric registration number (13-26 digits). Low score:
            # only surfaced when SGK context words are nearby.
            regex=r"(?<!\d)\d{13,26}(?!\d)",
            score=0.1,
        ),
    ]

    CONTEXT = [
        "sgk",
        "sigorta",
        "sigorta sicil",
        "sicil",
        "sicil no",
        "sicil numarası",
        "işyeri sicil",
        "isyeri sicil",
        "ssk",
        "emekli",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "tr",
        supported_entity: str = ENTITY,
    ):
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns or self.PATTERNS,
            context=context or self.CONTEXT,
            supported_language=supported_language,
        )
