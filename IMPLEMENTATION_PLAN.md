# G1S implementation roadmap for the existing G1P repository

## Findings from existing main branch
- Existing standard-library Python package (`g1p/package/g1p`), `Guardrail.wrap`, `screen_fields`, adapters, youth shield, filters, governance and tests provide a useful foundation.
- Audit previously defaulted to logging raw prompts/responses; redesign is complete.
- A safe universal standard cannot promise to control an entire model family without an actual intermediary layer in each deployment.

## P0 completed
1. Privacy-by-default audit (no raw prompt/response).
2. PolicyDecision schema + fail-closed tool authorization via ActionRequest.
3. Independent pre-tool authorization outside the LLM.
4. Untrusted-content treatment scaffolding.
5. G1S unit tests and CI workflow.

## P1 (next)
6. Capability-declared model adapters.
7. Streaming and multimodal gates.
8. Policy packs (consumer, youth, enterprise).
9. Versioned evaluation harness and CI reports.

## P2
10. Community review governance and appeals.
11. Conformance evidence bundles.
12. Accessibility and internationalization audit.
