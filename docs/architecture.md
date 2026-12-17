# G1S architecture

```
Client / app
    → Guardrail (PEP)
         → session governance (youth default)
         → input safety (Youth Shield, Truth Guard)
         → [optional] multimodal / stream gates
         → model adapter (callable | OpenAI-compatible | Anthropic | HTTP)
         → output filters + safety + truth disclaimer
         → ActionRequest tool gate (fail closed, outside the model)
         → privacy-first audit (hashes, reason codes)
```

**Normative controls:** `STANDARD.md` (G1S-001 … G1S-012).  
**Decision contract:** `PolicyDecision` (`allow` | `block` | `review`).  
**Config:** `manifest.json` or `Guardrail.defaults(policy_pack=…, term_packs=…)`.  
**Evidence:** `g1p.evaluation` + `g1p.conformance`.

A model’s built-in safety is **not** sufficient for G1S conformance; the PEP must sit in the application path.
