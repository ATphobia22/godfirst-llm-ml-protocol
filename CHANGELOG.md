# Changelog

## 1.1.0 — Guardrail for any model

- Added `Guardrail`, the adoption entrypoint for any LLM, ML model, or brand.
- Backends are a Python callable, any OpenAI-compatible host, the Anthropic Messages API, or a caller-supplied HTTP client. No vendor SDK is required.
- Brands can add their own blocked phrases with `Guardrail.defaults(extra_blocked=...)`.
- ML records can be screened by field without sending them to a chat model.
- `call_model` no longer accepts only two hardcoded model names.


## 1.0.1 — Safety defaults, shared audit path

- Youth shield defaults to safe when age is unknown (`likely_minor=True`).
- Console and package shields cover self-harm, sexual content with minors, violence instructions, illegal-activity instructions, and hate or harassment.
- Severe harm categories are blocked before any model call.
- Audit logs default to `logs/audit.jsonl` in both `manifest.json` and `godfirst_manifest.yaml`. `G1P_LOG_PATH` and `G1P_MANIFEST_PATH` override those repo-relative paths.
- `manifest.json` is real JSON again, with schema `g1p/manifest_schema.json`.
- Model clients load lazily and only `gpt-4o-mini` / `claude-*` are routed. Audit timestamps are timezone-aware UTC.

## 1.0.0 — Initial public reference implementation

- Added covenant and manifest for G1P.
- Implemented core Python package:
  - Safety (youth shield, truth guard)
  - Filters (risk classification and sanitisation)
  - Governance (rule engine)
  - Audit (structured logging and redemptive errors)
  - API wrapper for LLM/ML backends
  - Loader and manifest validation
- Added docs and examples.
- Added console hook and badge.
