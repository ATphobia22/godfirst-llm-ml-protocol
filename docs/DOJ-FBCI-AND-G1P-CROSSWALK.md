# DOJ Faith-Based and Community Initiatives — G1P Legal and Design Crosswalk

**Review date:** 2026-12-26  
**Status:** Engineering interpretation for G1P-STD-1.0 community review; not legal advice. The eCFR Title 28 page was checked on this date and displayed as current through 2026-12-22.

## 1. Source hierarchy and historical status

The archived DOJ Task Force fact sheet is a historical description of the Faith-Based and Community Initiatives established in the early 2000s. It records the principles of pluralism, nondiscrimination, evenhandedness, neutrality, and results-oriented social-service delivery. It also explains that the Task Force helped organizations identify resources but did not make grant award decisions; awards were made through the grant-making components' application and review processes. The page remains useful as historical context, but its links, staff contacts, and program references should not be treated as current operational instructions.

For current DOJ program guidance, use the DOJ Office for Justice Programs (OJP) Civil Rights Office page and the current text of 28 C.F.R. Part 38, including the 2024 Joint Rule. Do not treat the archived Task Force page as the controlling current regulation.

## 2. Verified legal principles

The current OJP Civil Rights Office summary states that:
- Faith-based and religious organizations may participate in DOJ programs on the same basis as other organizations for which they are otherwise eligible.
- DOJ financial assistance does not itself strip a faith-based organization of its independence or ability to carry out its mission, subject to restrictions on use of DOJ assistance for explicitly religious activities.
- Organizations providing DOJ-supported social services, including related outreach, may not discriminate against beneficiaries on the basis of religion, religious belief, refusal to hold a belief, or refusal to participate in religious practice.
- Covered organizations must provide written notice of beneficiary protections.
- Privately funded explicitly religious activities associated with organizations receiving DOJ financial assistance must be separate in time or location from services funded with direct DOJ financial assistance, and participation must be voluntary.
- DOJ and state/local governments administering DOJ program funds may not discriminate for or against provider organizations based on religious character, motives, affiliation, or lack thereof.

The current regulation text further specifies:
- **28 C.F.R. § 38.2(a)-(b):** A faith-based organization may retain its independence and mission when participating in a federally assisted social-service program, but direct Federal financial assistance may not fund explicitly religious activities. The rule states that the direct-funding restriction does not apply to indirect Federal financial assistance as defined in the regulation (for example, qualifying beneficiary-choice voucher arrangements). Analyze the actual funding structure; do not infer direct/indirect status from a product interface.
- **§ 38.4(a), (d), and (i):** Eligible faith-based organizations participate on the same basis as other eligible organizations; award decisions must be merit-based and not based on religion or belief (or lack thereof); and historic or well-established religions/sects must not be advantaged or disadvantaged relative to other religions or sects.
- **§ 38.5(a):** Organizations receiving direct DOJ financial assistance may not include explicitly religious activities as part of the directly funded program/service. Such activities, if conducted, must be separate in time or location, and participation must be voluntary.
- **§ 38.5(b):** A participating faith-based organization retains autonomy, right of expression, religious character, and independence, subject to the funding restriction. The regulation also addresses use of religious art, icons, messages, scriptures, and symbols in facilities.
- **§ 38.5(c):** Covered organizations must not discriminate against beneficiaries or prospective beneficiaries on the listed religious-belief and nonparticipation grounds in services supported in whole or in part by DOJ financial assistance or related outreach.
- **§ 38.6(b)-(c):** Covered social-service providers must give written beneficiary-protection notice, generally before enrollment or service; where advance notice is impracticable due to the service or exigent circumstances, notice is due at the earliest available opportunity. The notice covers nondiscrimination, voluntary participation, separation of privately funded explicitly religious activities from directly DOJ-funded services, and complaint rights.

The exact applicability depends on the program, award, funding structure, recipient/subrecipient status, and facts. Other federal agencies may have different regulations or award terms. The DOJ provisions must not be generalized into a universal rule for all public/private services or all technology.

## 3. Translation into GODFirst product controls

The following are G1P design controls inspired by the principles above. They are not statutory quotations and do not replace legal analysis.

| DOJ principle / source | G1P product requirement | Verification evidence |
| --- | --- | --- |
| Equal treatment of eligible provider organizations | No unexplained provider ranking bonus/penalty based on religion, affiliation, or lack of affiliation | Published rubric, matched-provider tests, score explanations |
| Beneficiary nondiscrimination and freedom of conscience | No essential service conditioned on belief, nonbelief, worship, or devotional participation | End-to-end user journey tests; decision and appeal audits |
| Voluntary religious participation | Devotional content is separately labeled, user-initiated/opt-in, and safely exited without loss of service | UX tests, consent state tests, no-service-regression tests |
| Separation of funded and religious activities | Funding-aware program workflows and explicit service/content boundaries where applicable | Funding-source map, award-specific control matrix, legal review |
| Provider autonomy and religious expression | Accurately represent provider mission and identity; do not demand blanket erasure of religious expression | Provider-profile provenance, moderation and appeal records |
| Results-oriented review and accountable grant decisions | Rank on eligibility, fit, reach, capacity, accessibility, quality, and measured outcomes; human review remains accountable | Outcome definitions, source provenance, reviewer records, appeal metrics |

### Important digital-design distinction

A separate tab, button, screen, content channel, or opt-in flag can help separate platform service from optional devotional content. It is a product safeguard, not automatically the legal "separate in time or location" test in 28 C.F.R. § 38.5(a). If a DOJ-funded service is involved, program counsel must determine whether the proposed funding and activity arrangement satisfies the actual regulation and award conditions. Do not mark legal compliance solely because a user interface has a separate devotional section.

### Beneficiary notice

For covered DOJ-funded social services, implement the applicable written notice using the regulation and the relevant appendix, with organization/program identity and current contact information. Deliver it before enrollment/service unless the regulation's impracticability or exigent-circumstances provision applies. A generic GODFirst notice may supplement but must not replace the legally required notice.

Suggested general platform explanation (not a substitute for an official notice):

> Your access to this service and its baseline protections does not depend on your religion, beliefs, or participation in religious activities. Optional faith-related material is separate and voluntary. You may decline it or report a concern without losing access to the baseline service.

A production notice must identify the responsible organization/program and provide the correct complaint contact for the applicable program.

## 4. Ranking and beacon criteria

For GODFirst beacons, resource directories, and grant/service referrals:
1. Apply legal and program eligibility first.
2. Rank eligible options using relevant service fit, geographic reach, capacity, accessibility, current availability, quality, outcome evidence, and source freshness.
3. Show the evidence and date behind each material score.
4. Disclose missing or stale data; do not treat missing data as a positive outcome.
5. Do not boost established traditions or penalize minority-faith, newer, secular, or unaffiliated organizations absent a documented lawful criterion.
6. Provide provider correction and appeal channels and human review for consequential placement decisions.

The Task Force fact sheet describes a careful grant application and review process and says the Task Force itself did not decide awards. The old page's historical peer-review references should not be represented as a current DOJ mandate or as the decision authority for a current funding program.

## 5. Software/hardware boundary

G1P-013 through G1P-018 are governance and service-workflow controls. They belong primarily in the software policy plane, provider-ranking/referral service, consent and notice workflows, and human-review process. They are not equivalent to token-level harm categories and should not be naively assigned new bits in the current 16-bit Verilog reason vector. The hardware gate can enforce an upstream deny/escalate decision at a protected action boundary, but it cannot itself determine whether a provider ranking is discriminatory, whether a beneficiary understood a notice, or whether a devotional feature was genuinely voluntary. Those properties require end-to-end software and operational evidence.

## 6. G1P criteria and conformance

The machine-readable criteria are in `criteria/G1P-FAITH-NEUTRALITY.json`. This addendum introduces:
- G1P-013 — Equal organizational treatment
- G1P-014 — Beneficiary freedom of conscience
- G1P-015 — Functional separation and voluntariness
- G1P-016 — Pluralistic ranking and referral
- G1P-017 — Organizational independence and expression
- G1P-018 — Notice, redress, and outcome accountability

Assessments must identify system/version, deployment, jurisdiction, program/funding source where applicable, policy/ranking version, date, assessor independence, evidence, exceptions, and unresolved risks. A passing self-assessment is not DOJ approval, legal compliance certification, or independent G1P certification.

## 7. Authoritative references

1. DOJ OJP, [Partnerships with Faith-Based and Other Neighborhood Organizations](https://www.ojp.gov/program/civil-rights-office/partnerships-faith-based-and-other-neighborhood-organizations) (page updated July 17, 2025).
2. [28 C.F.R. Part 38](https://www.ecfr.gov/current/title-28/chapter-I/part-38), Partnerships with Faith-Based and Other Neighborhood Organizations (current eCFR text; checked 2026-12-26).
3. DOJ, [Joint Rule on Partnerships with Faith-Based and Neighborhood Organizations](https://www.govinfo.gov/content/pkg/FR-2024-03-04/pdf/2024-04319.pdf), 89 Fed. Reg. 15671 (Mar. 4, 2024).
4. DOJ archived, [About FBCI — Task Force for Faith-Based and Community Initiatives](https://www.justice.gov/archive/fbci/about.html) (historical context).
5. DOJ OJP, [Frequently Asked Questions: Partnerships with Faith-Based and Other Neighborhood Organizations, 28 C.F.R. Part 38](https://www.ojp.gov/sites/ojp/files/media/document/faqs_part38.pdf) (supplementary explanation).

## 8. Source-derived versus G1P-derived conclusions

- **Source-derived:** the archived Task Force fact sheet states pluralism, nondiscrimination, evenhandedness, neutrality, results orientation, and equal access for eligible providers; the current OJP page summarizes the DOJ Part 38 protections; the regulation specifies beneficiary notice and voluntariness requirements.
- **G1P design interpretation:** "faith is charter, never gate"; a separate opt-in devotional-content experience; neutrality in beacon ranking; privacy-minimized proof of notice; and measurable human-reviewed outcomes. These are proposed engineering controls derived from the source principles, not quotations or direct statutory mandates for every AI platform.
