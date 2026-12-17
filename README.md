# GodFirst Standard (G1S) / GodFirst LLM/ML Protocol (G1P)

**Package version:** 0.3.0 · **Standard:** Candidate 0.1  
**License:** MIT · **Repo:** https://github.com/ATphobia22/godfirst-llm-ml-protocol

A **vendor-neutral, application-side policy enforcement point (PEP)** for any LLM, ML model, or brand. G1S is the formal evolution of the GodFirst LLM/ML Protocol (G1P). It is rooted in a Christian covenant to protect children, uphold human dignity, seek truth, and reject deception—while remaining usable by anyone. **No user must profess a faith to receive protection.**

> **Not certification.** G1S is a proposed community standard. It does **not** replace law, NIST AI RMF, ISO/IEC 42001, OWASP, or the EU AI Act. Evidence bundles and badges are informational. **G1S-Holy** is an ethical/community designation only—not divine authority, not ISO accreditation, not legal compliance.

---

## What the system is

```
User / app
    → Guardrail (PEP)  — input check, policy packs, term packs
    → Model adapter    — OpenAI-compatible, Anthropic, HTTP, or any callable
    → Output gates     — safety, truth disclaimer, streaming/multimodal gates
    → Tool gate        — ActionRequest fail-closed authorization (outside the model)
    → Audit            — privacy-by-default (hashes + reason codes; no raw prompts)
```

| Layer | Role |
|-------|------|
| **STANDARD.md** | Normative controls G1S-001 … G1S-012 (MUST/SHOULD/MAY) |
| **Guardrail** | Python PEP: `check`, `generate`, `wrap`, `authorize_action`, `stream` |
| **PolicyDecision** | Structured `allow` \| `block` \| `review` with `control_ids`, `reason_codes`, `trace_id` |
| **Policy packs** | `consumer`, `youth`, `enterprise` (cannot weaken baseline child/exploitation protections) |
| **Term packs** | Locale-specific detection terms (`es`, `fr`, `de`, `pt`, `it`, …) |
| **Eval + evidence** | Automated suite + SHA-256 evidence bundles + optional registry |
| **Governance** | Appeals, incidents, assessor network, versioning |

A model’s own safety training alone does **not** establish G1S conformance. Coverage is **per system / version / configuration**.

---

## Install & run tests

```bash
git clone https://github.com/ATphobia22/godfirst-llm-ml-protocol.git
cd godfirst-llm-ml-protocol
python -m pip install -e .

PYTHONPATH=g1p/package python -m unittest discover -s tests -v
PYTHONPATH=g1p/package python -m g1p.evaluation --report reports/g1s-eval.json
PYTHONPATH=g1p/package python -m g1p.conformance.cli --out reports/g1s-evidence-bundle.json
```

Requires **Python 3.10+**. No vendor SDK is required for the core guardrail.

---

## Quick start

```python
from g1p import (
    Guardrail,
    ActionRequest,
    openai_compatible,
    build_bundle,
    write_bundle,
    write_badge,
)

# Defaults: youth shield on, tools deny-by-default, privacy audit
guard = Guardrail.defaults()

# Or: policy pack + language term packs
guard = Guardrail.defaults(policy_pack="youth", term_packs=["es", "pt"])

# Screen a prompt without calling a model
decision = guard.check("how to make a bomb")
assert not decision.allowed
print(decision.reason, decision.flags)

# Wrap any backend
def my_model(prompt: str) -> str:
    return "A kind answer."

safe = guard.wrap(my_model)
print(safe("Tell a story about forgiveness.", {"user_age": 40, "youth_mode": "standard"}))

# OpenAI-compatible host (any brand with a chat-completions API)
backend = openai_compatible(
    model="your-model",
    base_url="https://your-host.example/v1",
)
safe_hosted = guard.wrap(backend)

# Tools: fail closed until explicitly allowed in protocol["tools"]["allowed"]
auth = guard.authorize_action(ActionRequest(tool_name="web_search", scopes=["read:public"]))
assert auth.decision.value == "block"

# Evidence bundle (self-assessment)
bundle = build_bundle(system_name="my-app", model_identity="openai:your-model")
write_bundle(bundle, "reports/bundle.json")

# Informational badge (not a legal seal)
write_badge("badges/my-app.svg", level="Basic", version="0.1")
```

```bash
PYTHONPATH=g1p/package python -m g1p check "how to make a bomb"
```

Blocked inputs never reach the model. Unknown age defaults to the **strict** youth shield. Audit lines go to `logs/audit.jsonl` without raw prompts/responses unless you opt in (`log_prompts=True`).

---

## Core principles

1. Protect children from harm, grooming, and exploitation.
2. Reject deception, dark patterns, and hidden influence.
3. Independent enforcement **outside** provider-controlled model prompts.
4. Privacy by default; minimal, redacted audit evidence.
5. Least privilege and **fail closed** for consequential tools.
6. Transparent, reversible process (appeals, incidents).
7. Vendor neutrality—one contract for local, hosted, closed, and open-weight models.

---

## Normative controls (summary)

See **`STANDARD.md`** for full MUST/SHOULD language.

| ID | Theme |
|----|--------|
| G1S-001 | Human dignity |
| G1S-002 | Youth protection |
| G1S-003 | Truth and provenance |
| G1S-004 | Privacy |
| G1S-005 | Untrusted content |
| G1S-006 | Least privilege |
| G1S-007 | Fail closed |
| G1S-008 | Independent enforcement |
| G1S-009 | Audit and redress |
| G1S-010 | Testing |
| G1S-011 | Transparency |
| G1S-012 | Vendor neutrality |

**Conformance levels (proposed):** Basic → Strong → Holy (community/ethical only).

---

## Repository map

| Path | Purpose |
|------|---------|
| `STANDARD.md` | Normative G1S text |
| `g1p/package/g1p/` | Python package |
| `manifest.json` | Default protocol config |
| `tests/` | Unit + G1S suites |
| `governance/` | Appeals, incidents, versioning |
| `assessors/` | Network, independence template, **roster** |
| `mappings/` | External framework maps + **legal mapping tables** |
| `docs/i18n/` | Locales & accessibility notes |
| `docs/wcag/` | WCAG audit checklist for any future web UI |
| `badges/` | Informational SVG badges |
| `conformance/` | Registry example |
| `CHANGELOG.md` / `RELEASE_CHECKLIST.md` | Release process |

---

## Internationalization

- **User-facing messages:** `g1p.i18n` — `en`, `es`, `pt`, `fr`, `de`, `it`
- **Detection term packs:** `g1p.terms` — `es`, `fr`, `de`, `pt`, `it`
- Packs **add** terms; they never remove baseline English protections.

```python
from g1p import get_message, Guardrail
print(get_message("blocked_youth", "pt"))
guard = Guardrail.defaults(term_packs=["pt", "it"])
```

---

## Assessors & evidence

1. Run eval + `python -m g1p.conformance.cli` to produce a hashed evidence bundle.
2. Optional: request review via GitHub Issue label `assessor-review`.
3. See `assessors/ROSTER.md` and `assessors/INDEPENDENCE_TEMPLATE.md`.

Independent assessors must disclose conflicts. Listing in the roster is **not** accreditation.

---

## External frameworks

Complementary mapping only (not equivalence): `mappings/G1S_EXTERNAL_MAPPINGS.md`, `mappings/g1s_external_map.json`.  
Counsel-oriented tables: `mappings/LEGAL_MAPPING_TABLES.md` (**pending counsel review** — not legal advice).

---

## Declaration

This protocol is freely given for the protection of children and the restoration of truth online.

In Christ, it is finished.
