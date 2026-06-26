# Claude for Open Source — Application Notes

**Apply here:** https://claude.com/contact-sales/claude-for-oss

This file is a working draft for the *Ecosystem Impact* section of the
application. Replace every `<...>` placeholder before submitting.

- **Project:** presidio-recognizers-tr
- **Repository:** https://github.com/yilmamak/presidio-recognizers-tr
- **Maintainer:** Mehmet Burak Yılmaz (GitHub: @yilmamak)
- **Contact email:** brkylmztv@gmail.com
- **License:** MIT

---

## Ecosystem Impact (≤500 words)

Microsoft Presidio is a widely used open-source framework for detecting and
anonymising personally identifiable information (PII) before text is logged,
shared, or sent to a third-party model. Out of the box it ships robust
recognizers for US, UK and several EU identifiers, but it has **no built-in
support for Turkish identifiers**. For anyone building on Presidio in Turkey,
this is a real gap: a Turkish national ID number, IBAN or tax number passes
through the default pipeline undetected.

This matters because Turkey has its own data-protection law, **KVKK** (Kişisel
Verilerin Korunması Kanunu). A common, practical safeguard is to mask PII before
data leaves a trusted boundary — for example, before calling an external LLM or
analytics service. That safeguard only works if the tooling can actually find
Turkish PII.

`presidio-recognizers-tr` fills the gap. It adds checksum-validated,
context-aware recognizers for the identifiers that actually appear in Turkish
documents and forms:

- **T.C. Kimlik No.** (national ID) — validated with the official 10th/11th
  digit checksum.
- **IBAN** — validated with the ISO 7064 MOD-97-10 check.
- **VKN** (tax number) — validated with the GİB modulo-9 checksum.
- **Phone numbers, license plates, and SGK** (social-security) numbers —
  pattern plus Turkish context words.

Applying the published checksum algorithms (rather than bare regexes) is the
key design choice: it sharply reduces false positives, so the recognizers are
usable in production rather than just demos. The package is MIT-licensed,
dependency-light, fully unit-tested, and installs as a normal Presidio add-on
or via a YAML registry file — so any Presidio user can adopt it in minutes.

The work is early (initial public release) and I am not claiming adoption
numbers I do not have. The honest case for support is the gap it closes: it
makes a popular open-source privacy tool genuinely usable for Turkish data, and
it is a building block others can extend with more TR identifiers over time.

## Why I want to maintain this (maintainer rationale)

I build privacy-preserving automation for Turkish organisations and repeatedly
hit the same missing piece — reliable TR PII detection on top of Presidio. I
wrote and verified these recognizers for my own work and want to maintain them
in the open so others stop re-solving the same problem. Claude would help me
keep checksum logic correct, expand coverage to more Turkish identifiers,
improve test fixtures with safely fabricated data, and respond to issues and
contributions faster.

---

### Maintainer checklist before submitting

- [x] Replace `<github-username>`, `<First name>`, `<Last name>` above. (Mehmet Burak Yılmaz / @yilmamak)
- [x] Update `pyproject.toml` and `LICENSE` with real name/email. (brkylmztv@gmail.com)
- [ ] Create the public GitHub repo and push (see the project handoff notes).
- [ ] Confirm the repo is public and the README renders.
