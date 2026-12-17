# Changelog

## 1.0.0 — 2026-12-17
- Added `g1p.privacy` implementing FTC Amended COPPA Rule (16 CFR Part 312, compliance deadline April 22, 2026): separate VPC for AI model training and third-party disclosure, written third-party security assurances, biometric/government-ID detection, and non-indefinite retention enforcement.
- Added `g1p.transparency` implementing EU AI Act Article 50 (in force August 2, 2026): user-facing AI disclosure banners, HTTP transparency headers, and verifiable SHA-256 provenance marks.
- Added `g1p.admt` implementing Colorado Revised AI Act (SB26-189, effective January 1, 2027): consequential-decision classification, consumer notice, opt-out, and human-review escalation.
- Added `g1p.regulatory` unified crosswalk and readiness report covering COPPA 2026, EU AI Act (2026/2027/2028), CO SB26-189, NIST AI RMF 1.0 / AI 600-1 / AI 100-2 E2025, ISO/IEC 42001:2023, OWASP LLM Top 10 (2026), and OWASP Agentic Top 10 (2026).
- Expanded `g1p.server` to 19 routes including `/g1p/consent/check`, `/g1p/transparency/mark`, `/g1p/admt/assess`, `/g1p/compliance/*`, and bearer-auth `/g1p/dsar/delete`.
- Expanded evaluation suite to 20 cases (`suite_version` `1.0.0`).
- Added atomic DSAR deletion with SHA-256 hash-chain re-chaining in `g1p.audit`.
- Added full architectural, regulatory, operational runbook, and certification docs under `docs/`.

## 0.5.0
- Unified stdlib HTTP server (`g1p.server`), full `g1p` CLI router, `Makefile`, non-root `Dockerfile`, and `g1p-server` console script.

## 0.4.0
- SVG XSS escaping, fail-closed `resource_budget` enforcement, full `manifest_schema.py`, SHA-256 audit hash chaining, and conformance bundle verification.

## 0.3.2
- Fixed `issubset` scope check, word-boundary and NFKC/zero-width normalization, `YOUTH_ONLY_TERMS`, safe `user_age` parsing, non-mutating context copy, and HTTP/HTTPS-only adapter validation.
