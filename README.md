# presidio-recognizers-tr

Turkish (TR) PII recognizers for [Microsoft Presidio](https://github.com/microsoft/presidio).

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## What

A small, dependency-light add-on that teaches Presidio to detect the personal
identifiers that actually appear in Turkish documents, forms and messages:
national ID numbers, IBANs, tax numbers, phone numbers, license plates and
social-security registration numbers. Identifiers that carry a public checksum
(**T.C. Kimlik No.**, **IBAN**, **VKN**) are verified with that checksum, so
random digit strings are not flagged.

## Why

Presidio ships with strong recognizers for US/UK/EU identifiers but has **no
built-in Turkish recognizers**. For organisations subject to Turkey's data
protection law (**KVKK — Kişisel Verilerin Korunması Kanunu**), the common
mitigation before sending text to a third-party model or analytics pipeline is
to mask/anonymise PII first. Without TR-aware recognizers, a Turkish national ID
or IBAN passes straight through Presidio undetected. This package closes that
gap with checksum-validated, context-aware detectors.

## Install

```bash
pip install presidio-recognizers-tr
```

This pulls in `presidio-analyzer`. To run the full `AnalyzerEngine` you also need
a spaCy pipeline for tokenization (a blank `tr` pipeline is enough for the
pattern recognizers; a trained model adds better context handling).

## Usage

### Register in code (recommended — includes checksum validation)

```python
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_recognizers_tr import load_tr_recognizers

# A blank Turkish spaCy pipeline is enough to tokenize for the pattern recognizers.
# (pip install spacy && python -c "import spacy; spacy.blank('tr').to_disk('blank_tr')")
nlp_engine = NlpEngineProvider(nlp_configuration={
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "tr", "model_name": "blank_tr"}],
}).create_engine()

registry = RecognizerRegistry(supported_languages=["tr"])
load_tr_recognizers(registry)

analyzer = AnalyzerEngine(
    registry=registry,
    nlp_engine=nlp_engine,
    supported_languages=["tr"],
)

text = "Müşteri TC Kimlik No: 10000000146, IBAN TR330006100519786457841326."
for r in analyzer.analyze(text=text, language="tr"):
    print(r.entity_type, r.score, text[r.start:r.end])
```

You can also grab the recognizer objects directly:

```python
from presidio_recognizers_tr import get_tr_recognizers
recognizers = get_tr_recognizers()  # list of PatternRecognizer instances
```

### Register via YAML (no-code path)

```python
from presidio_analyzer import RecognizerRegistry
registry = RecognizerRegistry()
registry.add_recognizers_from_yaml("recognizers-tr.yaml")
```

> The YAML path is pattern + context only — it **cannot** run the checksum
> validation. For lower false positives on TCKN/IBAN/VKN, prefer the Python
> `load_tr_recognizers` path above.

### Just the validators

The checksum logic is usable on its own, with no Presidio dependency at call time:

```python
from presidio_recognizers_tr import is_valid_tckn, is_valid_iban, is_valid_vkn

is_valid_tckn("10000000146")              # -> True
is_valid_iban("TR330006100519786457841326")  # -> True
is_valid_vkn("4901005989")                # -> True
```

## Supported entities

| Entity type        | Identifier              | Format                                   | Validation            |
| ------------------ | ----------------------- | ---------------------------------------- | --------------------- |
| `TR_TC_KIMLIK_NO`  | National ID (TCKN)      | 11 digits, first non-zero                | Official checksum (10th & 11th digit) |
| `TR_IBAN`          | Turkish IBAN            | `TR` + 24 digits                         | ISO 7064 MOD-97-10    |
| `TR_VKN`           | Tax number (VKN)        | 10 digits                                | GİB modulo-9 checksum |
| `TR_PHONE_NUMBER`  | Phone (mobile/landline) | `+90`/`0` + 10 digits                    | Pattern + context     |
| `TR_LICENSE_PLATE` | Vehicle plate           | Province (01–81) + 1–3 letters + 2–5 digits | Pattern + context  |
| `TR_SGK_NO`        | Social security (SGK)   | Grouped or long numeric registration no. | Pattern + context (no public checksum) |

Each recognizer carries Turkish `context` words (e.g. `tc`, `kimlik`, `vergi`,
`iban`, `telefon`, `plaka`, `sgk`) so Presidio's context enhancer can raise the
score when those keywords appear nearby.

### A note on overlaps

Some identifiers share digit shapes (a 10-digit VKN can look like a landline
number; a long account number can look like an SGK number). This is expected:
run these recognizers inside the normal Presidio pipeline, which uses context
scores and a decision/conflict-resolution step to pick the best entity.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[test]"
pytest
```

## Disclaimer

These recognizers reduce the risk of leaking Turkish PII but do not guarantee
detection of every instance. Validate against your own data before relying on
them for compliance, and treat this as one layer in a defence-in-depth setup.
All example numbers in this repository and its tests are fabricated and do not
belong to any real person, company or bank account.

## License

[MIT](LICENSE)
