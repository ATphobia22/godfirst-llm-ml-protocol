# G1P faith-neutrality implementation plan

**Source:** `godfirst-standard-foundation.zip` (STANDARD.md, IMPLEMENTATION_PLAN.md, CONFORMANCE_TEMPLATE.md), extended with the verified DOJ references listed in [the legal crosswalk](DOJ-FBCI-AND-G1P-CROSSWALK.md).  
**Status (2026-12-26):** Runtime controls G1P-013 through G1P-018 are merged to software `main` at `c267b66d8074d994827c8f8d78f1521786bcc43f`; the signed decision handoff to the fixed Verilog gate is merged to hardware `main` at `437171ada122eddad0dd5d57c632244d242e1fbd`. Software post-merge CI passed across Python 3.10, 3.11, and 3.12, including the full test, strict evaluation, conformance, regulatory-report, demo, and Docker-build stages. Hardware PR-head CI passed against the merged software commit; the hardware post-merge `main` workflow is undergoing its final verification. The status below distinguishes implemented backend controls from remaining deployment, user-interface, independent-review, and program-specific legal configuration work.

## P0 — Protect beneficiary access and prevent discriminatory decisions

1. Add explicit provider identity and religious-affiliation fields only when needed, with data minimization and provenance.
2. Ensure the decision engine does not use belief, nonbelief, affiliation, or refusal to participate as an adverse feature for baseline services.
3. Add an optional-content state machine for faith-related content: undisplayed by default, explicit user activation, clear exit, no service-state mutation, and no impact on ranking or service priority.
4. Add human escalation for contested eligibility, suspected discrimination, inaccurate provider records, and service denial.
5. Implement program-specific beneficiary notices and complaint links only after legal applicability and responsible contact details are confirmed.
6. Add matched-provider and beneficiary-journey regression fixtures for faith-based, nonreligious, minority-faith, and unaffiliated organizations.

## P1 — Evidence-based ranking, referral, and outcome measurement

1. Publish a versioned ranking rubric with eligibility, service fit, geography, capacity, accessibility, quality, outcomes, and source freshness.
2. Store evidence references, observation dates, missingness, and reviewer decisions for every material provider score.
3. Run counterfactual tests that change only provider religious identity and verify no unexplained score change.
4. Add provider correction, appeal, and human-review workflows.
5. Measure service outcomes and coverage by relevant cohorts while minimizing collection of sensitive belief data.

## P2 — Funding-aware legal controls and independent review

1. Model funding sources and award conditions separately from provider identity and service content.
2. For covered DOJ-funded programs, configure the actual Part 38 requirements, including applicable notice delivery and restrictions on directly funded explicitly religious activities.
3. Do not equate a separate tab or opt-in UX with the legal "separate in time or location" requirement; obtain program-specific legal review.
4. Establish reviewer independence, conflict disclosure, sampling, corrective action, and appeal procedures.
5. Publish scoped evidence bundles and reassess after changes to funding, law, provider data, ranking logic, or interface behavior.

## Runtime implementation status

| Area | Status | Remaining operational work |
|---|---|---|
| Objective provider eligibility and identity-blind ranking | Implemented | Deploy a governed, versioned rubric and load independently verified provider evidence. |
| Ranking evidence provenance | Implemented | Define program-specific evidence source registries and reviewer sampling. |
| Beneficiary baseline access and optional devotional channel | Implemented in backend | Frontend must display the label, capture the explicit choice through the trusted consent service, provide a clear exit, and preserve the baseline path. |
| Consent receipts and revocation | Implemented with SQLite persistence | Configure production database, retention, access control, and multi-instance storage. |
| Direct-funding separation and voluntariness | Implemented as policy checks | Program owner/legal reviewer must configure the authoritative funding-scope decision and verify award terms. |
| Beneficiary notice delivery | Implemented as version/delivery gate | Load approved notice text, delivery channel, responsible complaint contact, and actual service-start event. |
| Provider expression and restrictions | Implemented with authenticated reviewer gate | Establish reviewer roster, evidence review procedure, and recorded award/legal authority. |
| Complaints, provider appeals, human resolution | Implemented with durable case storage and conflict attestation | Configure notification, service-level targets, independent reviewer assignment, sampling, and corrective-action workflow. |
| Outcome accountability | Implemented for program/service metrics with source provenance | Define outcome taxonomy, denominators, reporting cadence, and any lawful cohort analysis without inferring belief. |
| Hardware decision handoff | Implemented and tested against existing RTL handshake | Provision signing key, trusted receiver, durable sequence-store location, clock synchronization, and target-board integration. |

The reference runtime uses SQLite for local durable storage. A multi-instance production deployment must migrate case, consent, outcome, and sequence state to a shared transactional store with access controls, backup, retention, and operational monitoring. The trusted consent-capture service and reviewer endpoints must be protected with separately scoped secrets; do not reuse one token across scopes.

## Acceptance gates

- Declining optional religious material never removes or degrades baseline service access.
- Matched eligible providers receive no unexplained score change solely due to religious identity or lack thereof.
- Every material provider score can be traced to a published criterion and source evidence.
- Required notices are versioned and delivery is evidenced for applicable programs.
- A beneficiary can report a concern and receive a human-reviewed response.
- No public claim says "DOJ approved", "legally compliant", or "G1P certified" based only on these documents or internal tests.
