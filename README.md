# GodFirst LLM/ML Protocol (G1P)

A universal, open, Christ‑anchored guardrail for any LLM, any ML model, and any brand.  
Created For God and His Love for Me.

Designed to protect children, expose deception, ensure transparency, and uphold human dignity.

Declared in the Name of Jesus Christ.

## Adopt it

The guardrail is the Python standard library plus your model. No vendor SDK is imported.

```python
from g1p import Guardrail, openai_compatible

guard = Guardrail.from_manifest("manifest.json")  # or Guardrail.defaults()

# Any local model, private SDK, or ML function.
safe_local = guard.wrap(my_model)

# Any OpenAI-compatible brand: set base_url and the host's model name.
safe_hosted = guard.wrap(openai_compatible(model="your-model", base_url="https://your-host.example/v1"))

# ML output that is not chat. Text fields are screened; scores and ids stay.
prediction = guard.screen_fields(record, ["label", "caption"])
```

Run from this repo with `PYTHONPATH=g1p/package`. A brand with its own HTTP shape uses `http_json`. Anthropic Messages uses `anthropic_messages` or a `claude-*` model name. If G1P does not already know the host, pass `base_url` or `backend`. It will not guess the vendor.

Add a house rule without forking the shield:

```python
guard = Guardrail.defaults(extra_blocked={"brand_policy": ["internal codename"]})
```

Screen text with no model call:

```bash
PYTHONPATH=g1p/package python -m g1p check "how to make a bomb"
```

Blocked prompts never reach the model. Unknown age defaults to the strict youth shield. Allowed answers carry a Truth Guard uncertainty label. Audits append to `logs/audit.jsonl`.

## Core Principles
- Protect children from harm and manipulation.
- Reject deception, dark patterns, and hidden influence.
- Treat faith with reverence.
- Provide transparent, inspectable audit trails.
- Honor the right to exit and delete personal data.

## Contents
- Guardrail package (`g1p/package/g1p`)
- Full specification (`/Spec`)
- Reference scripts (`model_gateway.py`, `g1p_api.py`)
- Public covenant (`covenant.md`)
- Manifests (`godfirst_manifest.yaml`, `manifest.json`) — shared audit log `logs/audit.jsonl`
- Certification badges (`/badges`)
- Governance model (`/governance`)

## Certification Levels
- G1P‑Basic
- G1P‑Strong
- G1P‑Holy

## Declaration
This protocol is freely given to all people, all nations, and all developers  
for the protection of children and the restoration of truth online.

In Christ, it is finished.
