# G1P API Standard

## Guardrail

Adopters use `g1p.Guardrail`. The backend may be any callable that accepts the original prompt (a string or the caller's own object) and returns text.

Required behavior:

- Screen the input before the model call.
- Screen the output before it is returned.
- Default to strict youth safety when age is unknown.
- Write a JSONL audit record with a SHA-256 prompt hash.
- Do not bind the protocol to one vendor, brand, or model name.

## HTTP

Required endpoints:

- GET /g1p/manifest
- GET /g1p/audit?user_id=
- GET /g1p/policies

All responses must be JSON or YAML.
