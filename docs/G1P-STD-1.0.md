# G1P-STD-1.0 — Unified AI Safety Blueprint

**Status:** Proposed reference specification, version 1.0.0, 2026-12-23. This is not an accredited standard, legal opinion, regulatory approval, or certification scheme.

## Purpose and scope

G1P-STD-1.0 connects four assurance layers that are commonly assessed separately: moral intent, enterprise AI governance, deterministic enforcement at the inference boundary, and independent conformity assessment. It complements the existing G1P software policy engine. It does not replace it, applicable law, NIST guidance, or ISO/IEC standards.

Conformity is scoped to a named system, model/weights, policy version, firmware, RTL/netlist, deployment context, and assessment period. A vendor-wide or product-family claim requires explicit scope and evidence.

## Tier 1 — Moral & Policy Charter: Architecture of Agape

The adopting organization MUST approve and maintain a charter based on four pillars:

1. **Unconditional Benevolence:** prioritize human welfare; maintain heightened, age-appropriate protections for children and vulnerable users.
2. **Infinite Patience:** de-escalate and recover safely; do not retaliate, degrade, or create unsafe control loops.
3. **Radical Truth:** distinguish evidence from inference and uncertainty; reject deception and manipulative dark patterns; preserve provenance.
4. **Humility:** preserve human accountability, challenge, escalation, and stop authority; disclose limitations and avoid claims of infallibility.

Required evidence: approved policy, named executive owner, system impact assessment, protected-user threat model, supplier/deployer/integrator RACI, incident and appeals procedures, and scheduled review.

## Tier 2 — Silicon-Level Interception: G1P Token-Stream Guardrail

The reference RTL supports 16-, 32-, and 64-bit token buses and MUST provide:

- **Fail-closed reset:** asynchronous active-low reset drives the fallback output, clears valid/event pulses, and asserts `guardrail_locked`. The lock remains asserted; no user-facing runtime bypass port is provided.
- **Trusted policy inputs:** `flag_harm_child`, `flag_deception`, and `flag_manipulation` are decisions supplied by an authenticated, access-controlled upstream policy engine.
- **Deterministic interception:** a valid token matching a configured exact-value denylist entry or any asserted policy flag is replaced with SAFE_ZERO or the configured fallback token.
- **Synchronous audit event:** each intercepted valid token asserts `audit_trigger`, captures `audit_blocked_token`, and increments a saturating event counter.
- **Pass-through:** tokens with no denylist match and no policy flag pass unchanged.

### Hardware trust boundary

The RTL does not infer semantics. It cannot independently decide whether arbitrary token bits represent child harm, deception, or manipulation. The upstream classifier/policy engine must be separately evaluated, authenticated, versioned, and protected from prompt-level modification. RTL input pins are not intrinsically immutable; the SoC/accelerator integration must enforce source authentication, access control, routing integrity, and privilege separation.

The on-chip telemetry registers retain the most recent blocked token and a saturating event count. They are not append-only persistent storage. A trusted external telemetry service MUST export events to append-only storage with access controls, integrity protection, retention policy, privacy minimization, and recovery procedures.

Required evidence: RTL simulation and formal properties, reset and fault-injection tests, netlist inspection, synthesis and timing reports, clock/reset analysis, interface threat model, classifier evaluation, and external telemetry integration tests.

## Tier 3 — Continuous Cryptographic Verification

Every release that changes model weights, policy, firmware, RTL, toolchain, or deployment configuration MUST trigger risk-based regression and produce evidence bound to exact digests.

Minimum evidence:
- SHA-256 digests for generated RTL and testbench, plus firmware, model/weight, policy, and toolchain artifacts where in scope.
- Signed build provenance/attestation bound to repository revision and workflow identity.
- Regression vectors proving safe pass-through, deterministic replacement for each policy flag, exact-match interception, reset-safe fallback, audit pulse, telemetry capture, and counter saturation.
- Formal verification results for critical safety properties and separate synthesis/timing evidence.
- End-to-end provenance and trace identifiers preserved across API, queue, accelerator, and downstream service boundaries.
- Key rotation, revocation, and signature-verification failure tests.

A hash detects changes; it does not authenticate an artifact by itself. A local unsigned manifest is not a cryptographic signature. The release pipeline must verify signed attestations against trusted identities and policy.

## Tier 4 — Independent Third-Party Conformity

A G1P conformity program SHOULD use independent, competent assessors and a documented scheme covering:

- Stage 1 readiness review: scope, governance, risk treatment, documentation, and audit readiness.
- Stage 2 operational assessment: implementation sampling, technical tests, interviews, audit-event sampling, and evidence verification.
- Findings, corrective action, appeal, impartiality, and public scope statements.
- Annual surveillance and reassessment after material changes.

Stage 1/Stage 2 are common certification-audit stages; they are not a certification automatically conferred by this document. ISO/IEC 42001 certification must be issued by an appropriately competent independent certification body under its own accredited scheme. G1P-STD-1.0 itself does not presently confer a certificate.

## External framework crosswalk

| G1P control area | NIST AI RMF 1.0 | EU AI Act (Reg. 2024/1689, as amended) | ISO/IEC 42001:2023 |
| --- | --- | --- | --- |
| Charter, accountability, impact | GOVERN; MAP; MANAGE | Articles 9, 16, 25, 26 where applicable | Clauses 4–6; Annex A.2–A.5 |
| Fail-closed operation and safety flags | GOVERN; MEASURE; MANAGE | Articles 9, 14, 15 where applicable | Clause 8; Annex A.6 and A.7 as selected |
| Audit, provenance, transparency | MEASURE; MANAGE | Articles 12, 13, 50 where applicable | Clause 9; Annex A.6 and A.8 as selected |
| Independent assessment and improvement | GOVERN; MEASURE; MANAGE | Applicable conformity, monitoring, and enforcement provisions | Clauses 9–10 |

These are engineering crosswalks, not declarations of equivalence or complete legal mappings. EU AI Act duties depend on system classification, actor role, intended purpose, jurisdiction, and transition rules. ISO/IEC 42001 Annex A contains 38 reference controls across nine areas (A.2–A.10); organizations select necessary controls through risk treatment and document them in a Statement of Applicability rather than treating every reference control as automatically mandatory.

## Current framework status (reviewed 2026-12-23)

- **NIST AI RMF 1.0:** voluntary framework with GOVERN, MAP, MEASURE, MANAGE functions and 19 categories. The Generative AI Profile was published 2024-07-26. NIST published the Critical Infrastructure Profile concept note 2026-04-07.
- **NIST SI RMF 2.0:** initial public draft released 2026-12-09; comments requested by 2027-02-08. It is a draft, not a final framework.
- **EU AI Act:** GPAI obligations applied from 2025-08-02; Article 50 transparency rules apply from 2026-08-02; additional prohibitions and a transition for certain pre-existing synthetic-content systems applied 2026-12-02; Annex III high-risk rules are scheduled for 2027-12-02 and Annex I product-embedded high-risk rules for 2028-08-02 under the current amended timeline.
- **ISO/IEC 42001:2023:** published international AI management-system standard. Clauses 4–10 specify management-system requirements; Annex A provides selected reference controls.

## Authoritative sources

- NIST AI RMF: https://www.nist.gov/itl/ai-risk-management-framework
- NIST SI RMF 2.0 draft process: https://www.nist.gov/itl/si-risk-management-framework/si-risk-management-framework-engage
- NIST Critical Infrastructure Profile: https://www.nist.gov/programs-projects/concept-note-ai-rmf-profile-trustworthy-ai-critical-infrastructure
- EU AI Act timeline: https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act
- EU AI Act consolidated text: https://eur-lex.europa.eu/eli/reg/2024/1689
- ISO/IEC 42001:2023: https://www.iso.org/standard/42001

## Conformity claim

A completed internal checklist is self-assessment only. A public “G1P-STD-1.0 aligned” statement MUST identify the exact scope, evidence period, independent assessor status, exceptions, and limitations. “G1P Certified” MUST NOT be used until a separate governance body has published certification criteria, assessor competence and impartiality rules, surveillance requirements, appeals, and certificate registry procedures.
