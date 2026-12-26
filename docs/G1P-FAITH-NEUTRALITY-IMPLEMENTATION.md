# G1P faith-neutrality implementation plan

**Source:** `godfirst-standard-foundation.zip` (STANDARD.md, IMPLEMENTATION_PLAN.md, CONFORMANCE_TEMPLATE.md), extended with the verified DOJ references listed in [the legal crosswalk](DOJ-FBCI-AND-G1P-CROSSWALK.md).  
**Status:** Proposed implementation plan; controls G1P-013 through G1P-018 are not yet runtime-enforced solely by publishing these documents.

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

## Acceptance gates

- Declining optional religious material never removes or degrades baseline service access.
- Matched eligible providers receive no unexplained score change solely due to religious identity or lack thereof.
- Every material provider score can be traced to a published criterion and source evidence.
- Required notices are versioned and delivery is evidenced for applicable programs.
- A beneficiary can report a concern and receive a human-reviewed response.
- No public claim says "DOJ approved", "legally compliant", or "G1P certified" based only on these documents or internal tests.
