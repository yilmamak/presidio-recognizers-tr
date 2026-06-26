"""presidio-recognizers-tr.

Turkish (TR) PII recognizers for Microsoft Presidio, built for KVKK
(Turkish data-protection law) use cases that the upstream library does not
cover out of the box.

Quick start::

    from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
    from presidio_recognizers_tr import load_tr_recognizers

    registry = RecognizerRegistry()
    load_tr_recognizers(registry)
    analyzer = AnalyzerEngine(registry=registry, supported_languages=["tr"])

    results = analyzer.analyze(text="TCKN: 10000000146", language="tr")
"""

from __future__ import annotations

from typing import List

from presidio_analyzer import EntityRecognizer

from .recognizers import (
    TurkishIbanRecognizer,
    TurkishIdRecognizer,
    TurkishLicensePlateRecognizer,
    TurkishPhoneRecognizer,
    TurkishSgkRecognizer,
    TurkishVknRecognizer,
)
from .validators import is_valid_iban, is_valid_tckn, is_valid_vkn

__version__ = "0.1.0"

__all__ = [
    "TurkishIdRecognizer",
    "TurkishIbanRecognizer",
    "TurkishVknRecognizer",
    "TurkishPhoneRecognizer",
    "TurkishLicensePlateRecognizer",
    "TurkishSgkRecognizer",
    "get_tr_recognizers",
    "load_tr_recognizers",
    "is_valid_tckn",
    "is_valid_iban",
    "is_valid_vkn",
    "__version__",
]


def get_tr_recognizers(supported_language: str = "tr") -> List[EntityRecognizer]:
    """Return a fresh list of all Turkish recognizers.

    :param supported_language: language code the recognizers register under
        (defaults to ``"tr"``).
    """
    return [
        TurkishIdRecognizer(supported_language=supported_language),
        TurkishIbanRecognizer(supported_language=supported_language),
        TurkishVknRecognizer(supported_language=supported_language),
        TurkishPhoneRecognizer(supported_language=supported_language),
        TurkishLicensePlateRecognizer(supported_language=supported_language),
        TurkishSgkRecognizer(supported_language=supported_language),
    ]


def load_tr_recognizers(registry, supported_language: str = "tr") -> None:
    """Register all Turkish recognizers on a Presidio ``RecognizerRegistry``.

    :param registry: a ``presidio_analyzer.RecognizerRegistry`` instance.
    :param supported_language: language code to register under (default ``"tr"``).
    """
    for recognizer in get_tr_recognizers(supported_language=supported_language):
        registry.add_recognizer(recognizer)
