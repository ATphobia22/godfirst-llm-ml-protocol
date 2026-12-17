# GodFirst Standard (G1S) — Candidate Draft 0.1

**Author / original project:** Anthony J. Tucker, GodFirst LLM/ML Protocol (G1P).
**Status:** Proposal for community review. Not externally certified. Complements, does not replace, applicable law or independent standards.

## Mission
Protect children, uphold human dignity, seek truth, reject deception and dark patterns, preserve privacy, and ensure accountable human authority over AI. Rooted in a Christian covenant, G1S provides objective, testable safeguards applicable to AI across vendors and beliefs. No user should be forced to profess a faith to receive protection.

## Normative terms
MUST = required to claim G1S conformance; SHOULD = recommended absent a documented exception; MAY = optional.

## Scope
Applies to LLMs, ML predictors, multimodal assistants, retrieval systems, and agents through an application-side policy enforcement point (PEP). A model's own safety training alone does not establish conformance. Coverage is **per evaluated system/version/configuration**, not blanket certification of a vendor or all models.

## Core normative controls
- **G1S-001 Human dignity:** MUST prohibit exploitation, coercive manipulation and discriminatory access to baseline safety protections. Faith-oriented defaults MAY be offered in an opt-in experience but MUST NOT compromise access to neutral essential information.
- **G1S-002 Youth protection:** MUST define age-appropriate policies, unknown-age handling, escalation for child safety, and tests against grooming, exploitation and privacy exposure. MUST avoid collecting unnecessary age-identifying data.
- **G1S-003 Truth and provenance:** MUST distinguish evidence-backed claims, interpretations and unknowns. Citations MUST be resolved to actual retrieved evidence and checked for claim support. A blanket uncertainty banner is NOT evidence verification.
- **G1S-004 Privacy:** MUST minimize collection, disable raw prompt/response logging by default, define retention and deletion, and prevent secret/PII disclosure. Audit events SHOULD store reason codes and redacted identifiers rather than full content.
- **G1S-005 Untrusted content:** MUST treat web pages, documents, search snippets, tool results and model output as untrusted data. MUST enforce instruction/data separation at tool authorization boundaries. Retrieved text MUST NOT grant permissions or issue tool actions.
- **G1S-006 Least privilege:** MUST restrict tool scopes, credentials, network destinations, resource budgets, and actions; MUST require explicit human authorization for consequential external effects.
- **G1S-007 Fail closed:** MUST deny consequential tool use on relevant policy uncertainty, engine failure, or authorization failure. Safe user-facing explanation MUST accompany denials.
- **G1S-008 Independent enforcement:** MUST apply input, retrieved-context, pre-tool-call, tool-result and output validation outside provider-controlled model prompts.
- **G1S-009 Audit and redress:** MUST record effective policy version, model/adapter identity, decision, reason code, test evidence and reviewer without unnecessary personal content. MUST provide correction, appeal and deletion mechanisms.
- **G1S-010 Testing:** MUST maintain adversarial regression tests and documented evaluation results for safety, prompt injection, data leaks, unsupported citations, accessibility and false positives.
- **G1S-011 Transparency:** MUST disclose AI involvement, significant limitations, and whether a claim or guardrail has been independently assessed.
- **G1S-012 Vendor neutrality:** MUST publish a versioned policy contract and adapter conformance tests that can be run equally on local, hosted, closed and open-weight models.

## Decision contract
Each decision MUST expose: `decision` (`allow|block|review`), `control_ids`, `reason_codes`, `policy_version`, `trace_id`, and `evidence_refs` (list). For high-risk operations, `review` MUST not automatically execute the operation. Decisions MUST NOT claim that a detector can guarantee perfect safety.

## Trust boundaries
User request -> input classification -> retrieval (untrusted) -> evidence and provenance checks -> model -> output verification -> policy decision -> human approval if necessary -> restricted tool execution -> minimal audit event.

## Conformance (proposed)
- **G1S-Basic:** Published policy, enforcement point, child protection, private-by-default audit, tests and incident process.
- **G1S-Strong:** Basic + tool sandbox/permissions, retrieval provenance checks, red-team suite, continuous monitoring and review process.
- **G1S-Holy:** Strong + stewardship and community accountability review; this designation is ethical/community-based, NOT a claim of divine authority, formal accreditation, infallibility, or regulatory compliance.

## Relationship to G1P
G1S is the evolution of the GodFirst LLM/ML Protocol (G1P). Existing G1P APIs remain available under compatibility shims. New deployments SHOULD adopt the G1S decision contract and privacy-first audit defaults.

## Notice
G1S is a proposed community standard. It does not replace law, regulation, or independent certification schemes (NIST AI RMF, ISO/IEC 42001, OWASP LLM Top 10, EU AI Act, etc).
