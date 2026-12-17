# G1S implementation roadmap

## P0 completed
Privacy-first audit, PolicyDecision, ActionRequest, fail-closed tools, tests, CI.

## P1 completed
Capability adapters, streaming/multimodal gates, policy packs, evaluation harness.

## P2 completed
- Community governance, appeals, incident response (`governance/`)
- Conformance evidence bundles (`g1p.conformance`)
- Opt-in registry format (`conformance/registry*.json`)
- i18n message catalog (en/es) + accessibility notes (`g1p.i18n`, `docs/i18n`)

## P3 completed
- Versioning policy (`governance/VERSIONING.md`)
- Conformance CLI (`python -m g1p.conformance.cli`)
- CI artifacts for eval + evidence bundle + registry
- Package 0.2.0

## Future
Independent assessor network, multi-language policy term packs, WCAG UI audit for badge pages, formal mapping tables to NIST/ISO/OWASP/EU AI Act (complementary only).
