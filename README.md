# GodFirst Standard (G1S) / GodFirst LLM/ML Protocol (G1P)

A universal, open, Christ‑anchored guardrail for any LLM, any ML model, and any brand.  
Created For God and His Love for Me.

Designed to protect children, expose deception, ensure transparency, and uphold human dignity.

**G1S Candidate 0.1** evolves G1P into a formal, testable standard with:

- Privacy-by-default audit (no raw prompts/responses)
- Structured `PolicyDecision` (`allow` | `block` | `review`)
- Independent pre-tool authorization (`ActionRequest`)
- Fail-closed tool policy
- Normative controls G1S-001 … G1S-012 (see `STANDARD.md`)

## Adopt it

```python
from g1p import Guardrail, openai_compatible, ActionRequest, PolicyDecision

guard = Guardrail.from_manifest("manifest.json")  # or Guardrail.defaults()

safe_local = guard.wrap(my_model)
safe_hosted = guard.wrap(openai_compatible(model="your-model", base_url="https://your-host.example/v1"))

decision = guard.check("how to make a bomb")
assert not decision.allowed

action = ActionRequest(tool_name="web_search", scopes=["read:public"])
auth = guard.authorize_action(action)
assert auth.decision.value == "block"  # until explicitly allowed in policy
```

```bash
PYTHONPATH=g1p/package python -m g1p check "how to make a bomb"
```

Blocked prompts never reach the model. Unknown age defaults to the strict youth shield. Audits append privacy-safe records to `logs/audit.jsonl`.

## Core Principles
- Protect children from harm and manipulation.
- Reject deception, dark patterns, and hidden influence.
- Treat faith with reverence.
- Provide transparent, inspectable audit trails with privacy by default.
- Honor the right to exit and delete personal data.
- Independent enforcement outside the model prompt.

## Contents
- Guardrail package (`g1p/package/g1p`)
- Normative standard (`STANDARD.md`)
- Implementation plan (`IMPLEMENTATION_PLAN.md`)
- Conformance worksheet (`CONFORMANCE_TEMPLATE.md`)
- CI workflow (`.github/workflows/ci.yml`)

## Certification Levels
- G1S-Basic / G1P-Basic
- G1S-Strong / G1P-Strong
- G1S-Holy / G1P-Holy (ethical/community designation only)

## Declaration
This protocol is freely given to all people, all nations, and all developers  
for the protection of children and the restoration of truth online.

In Christ, it is finished.
