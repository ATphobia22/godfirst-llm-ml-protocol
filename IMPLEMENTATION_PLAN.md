# G1S implementation roadmap for the existing G1P repository

## Findings from existing main branch
- Existing standard-library Python package (`g1p/package/g1p`), `Guardrail.wrap`, `screen_fields`, adapters, youth shield, filters, governance and tests provide a useful foundation.
- `g1p/package/g1p/audit.py` previously defaulted `log_prompts=True` and wrote `response` and `error` strings to JSONL. This conflicted with privacy-by-default; redesign is complete in this branch.
- `g1p/package/g1p/api.py` appended a generic Truth Guard uncertainty disclaimer. It does not yet fully verify citations or claim-to-evidence correspondence (tracked for Strong level).
- A safe universal standard cannot promise to control an entire model family without an actual intermediary layer in each deployment.

## P0 completed in this branch
1. Switch audit defaults to no raw prompt/response; redact error strings, hash identifiers; introduce retention/deletion hooks.
2. Add structured PolicyDecision schema, explicit allow/block/review states, validated configuration, and fail-closed handling for action/tool use. Keep existing `Guardrail` as compatibility facade.
3. Enforce pre-tool authorization outside the LLM via `ActionRequest`.
4. Treat retrieved content as untrusted; add provenance metadata scaffolding and injection regression tests.
5. Expand adversarial tests for blocked prompts, safe educational prompts, and malformed responses.

## P1 (next)
6. Capability-declared model adapters (`text`, `vision`, `tool_calls`, `streaming`, `embedding`).
7. Preflight/postflight screening for streaming and multimodal.
8. Policy packs per scenario (consumer, youth, enterprise) that cannot override baseline anti-exploitation protections.
9. Versioned evaluation harness and CI reports.

## P2
10. Community review governance, appeals, incident disclosures.
11. Conformance evidence bundles.
12. Accessibility and internationalization audit.

## Acceptance criteria for this engineering PR
- Zero raw prompt/response text persisted in default audit logs.
- All tool actions denied without explicit scope authorization.
- Retrieved snippets cannot autonomously authorize tool calls.
- Unit tests cover safe permitted prompts, harmful prompts, and audit privacy.
- CI workflow present; independent security review still required for production claims.
