# G1S implementation roadmap

## P0 completed (on main)
1. Privacy-by-default audit
2. PolicyDecision + ActionRequest
3. Fail-closed pre-tool authorization
4. Untrusted-content scaffolding
5. Unit tests + CI

## P1 completed (on main)
6. Capability-declared adapters (`capabilities.py`, `g1s_capabilities` on backends)
7. Streaming + multimodal gates (`streaming.py`, `Guardrail.stream` / `screen_multimodal`)
8. Policy packs: consumer, youth, enterprise (`policy/packs.py`; baseline protections immutable)
9. Evaluation harness (`evaluation.py`) — 8/8 cases pass; CI uploads `reports/g1s-eval.json`

## P2 (next)
10. Community review governance and appeals
11. Conformance evidence bundles + public registry
12. Accessibility and internationalization audit
