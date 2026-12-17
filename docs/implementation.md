# Implementation details

## Guardrail

- Entry point: `Guardrail` in `g1p/package/g1p/guard.py`.
- Adapters in `g1p/package/g1p/adapters.py`: callable, OpenAI-compatible HTTP, Anthropic Messages, and `http_json`.
- A brand adds its own blocked phrases with `Guardrail.defaults(extra_blocked=...)` or `safety.truth_guard.category_terms` in the manifest.
- ML predictions use `screen_fields` so only named text fields are judged.

## Manifest

- Package manifest: `manifest.json` (valid JSON; schema at `g1p/manifest_schema.json`, checked by `g1p/package/g1p/manifest_schema.py`).
- Console manifest: `godfirst_manifest.yaml`.
- Both manifests record audits at `logs/audit.jsonl`. The console scripts stay the HTTP reference; they are not folded into `g1p/package`. `G1P_LOG_PATH` and `G1P_MANIFEST_PATH` override the console defaults.
- Controls:
  - Safety configuration
  - Audit configuration
  - Filter pipeline
  - Governance rules
  - API expectations

## Safety

- Implemented in `g1p/package/g1p/safety.py`.
- Uses simple keyword heuristics as placeholders.
- Designed to be replaced or extended with:
  - Classifiers
  - Policy engines
  - External moderation APIs

## Governance

- Implemented in `g1p/package/g1p/governance.py`.
- Rules are defined in the manifest.
- Each rule has:
  - `id`
  - `description`
  - `applies_to` (e.g., `["output"]`, `["session"]`)
  - `action` (e.g., `allow`, `block_and_warn`, `enforce_strict_safety`)

## Audit

- Implemented in `g1p/package/g1p/audit.py`.
- Writes JSON lines to `logs/audit.jsonl` (override with the manifest `audit.storage.path`).
- Each line includes a SHA-256 `prompt_hash`. Raw prompts are omitted when `log_prompts` is false.
- Captures:
  - Prompt
  - Response
  - Filter notes
  - Safety decisions
  - Governance decisions
  - Errors (if any)
