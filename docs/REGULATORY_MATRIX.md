# 2026 Regulatory Crosswalk & Compliance Matrix

> Note: This engineering crosswalk maps technical controls in G1P v1.0.0 to published regulatory requirements and standards. It is technical guidance, not formal legal advice.

| Framework / Law | Key Milestone / Status (Dec 2026) | Core Requirement | G1P v1.0.0 Module & Enforcement |
| --- | --- | --- | --- |
| **FTC Amended COPPA Rule** (16 CFR Part 312) | **In force** — compliance deadline **April 22, 2026** | Separate VPC for AI model training & third-party disclosures; biometric & gov-ID definitions; written non-indefinite retention policy; written security program & vendor assurances. | `g1p.privacy` (`evaluate_coppa_consent`, `detect_sensitive_identifiers`, `evaluate_retention_compliance`), `g1p.audit` (`delete_by_user_hash`) |
| **EU AI Act** (Reg. (EU) 2024/1689, amended by Digital Omnibus Reg. (EU) 2026/1744) | **Art. 50 & GPAI in force August 2, 2026**; Annex III high-risk **Dec 2, 2027**; Annex I **Aug 2, 2028** | Mandatory AI interaction disclosure; machine-readable synthetic content marking; GPAI technical docs & Art. 55 adversarial testing/weight security. | `g1p.transparency` (`create_transparency_mark`, `verify_transparency_mark`, `X-G1P-*` HTTP headers), `g1p.evaluation` |
| **Colorado Revised AI Act** (SB26-189) | Signed May 14, 2026; **effective January 1, 2027** | Replaces SB24-205 with Automated Decision-Making Technology (ADMT) rules for consequential decisions (credit, lending, housing, employment, insurance, healthcare, admissions). | `g1p.admt` (`assess_admt_decision` requiring consumer notice, opt-out, and human review escalation) |
| **NIST AI RMF 1.0** (`AI 100-1`), **GenAI Profile** (`AI 600-1`), **Adversarial ML** (`AI 100-2 E2025`) | Active voluntary US standard | Govern, Map, Measure, Manage lifecycle functions; information integrity, privacy, security, value chain. | `g1p.manifest_schema`, `g1p.evaluation` (20-case suite), `g1p.audit`, `g1p.conformance` |
| **ISO/IEC 42001:2023** | Active auditable AI management system | Clauses 6 & 8 risk treatment & operational controls; Annex A.6 lifecycle logging & A.7 data controls. | `g1p.conformance.bundle`, `g1p.audit`, `docs/COMPLIANCE_RUNBOOK.md` |
| **OWASP Top 10 for LLM Applications (2026)** | Published August 2026 (renumbered) | LLM01 Prompt Injection, LLM02 Sensitive Info Disclosure, LLM03 Excessive Agency, LLM08 Hidden Context Exposure, LLM10 Improper Output Handling. | `g1p.safety`, `g1p.normalization`, `g1p.api`, `g1p.badges` (SVG XSS escaping) |
| **OWASP Top 10 for Agentic Applications (2026)** | Published December 9, 2025 | ASI01 Goal Hijack, ASI02 Tool Misuse, ASI03 Identity/Privilege Abuse, ASI06 Memory/Context Poisoning — **Least Agency** runtime enforcement. | `g1p.api` (`issubset` scopes + fail-closed budgets), `g1p.governance`, `g1p.server` |

## Primary Regulatory Sources

- European Commission AI Act Enforcement Framework: https://digital-strategy.ec.europa.eu/en/policies/enforcement-ai-act
- OWASP Top 10 for LLM Applications: https://owasp.org/projects/top-10-for-large-language-model-applications
- FTC Amended COPPA Rule Compliance Analysis (Finnegan): https://www.finnegan.com/en/insights/articles/coppas-amended-rule-is-now-in-full-effect-what-operators-need-to-know.html
- Colorado Revised AI Act SB26-189 Summary (Norton Rose Fulbright): https://www.nortonrosefulbright.com/en/insights/publications/2026/05/colorado-enacts-revised-ai-law
- AI Security Framework Crosswalk (ATLAS, OWASP, NIST, ISO): https://hardshell.ai/ai-security-framework-crosswalk
