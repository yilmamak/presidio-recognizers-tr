"""Tests for registry registration helpers (no NLP model required)."""

from presidio_analyzer import RecognizerRegistry

from presidio_recognizers_tr import get_tr_recognizers, load_tr_recognizers

EXPECTED_ENTITIES = {
    "TR_TC_KIMLIK_NO",
    "TR_IBAN",
    "TR_VKN",
    "TR_PHONE_NUMBER",
    "TR_LICENSE_PLATE",
    "TR_SGK_NO",
}


def test_get_tr_recognizers_returns_all():
    recs = get_tr_recognizers()
    entities = {e for r in recs for e in r.supported_entities}
    assert EXPECTED_ENTITIES <= entities


def test_recognizers_default_language_is_tr():
    for r in get_tr_recognizers():
        assert r.supported_language == "tr"


def test_load_tr_recognizers_registers_on_registry():
    registry = RecognizerRegistry()
    before = len(registry.recognizers)
    load_tr_recognizers(registry)
    after = len(registry.recognizers)
    assert after - before == 6

    registered_entities = {
        e for r in registry.recognizers for e in r.supported_entities
    }
    assert EXPECTED_ENTITIES <= registered_entities
