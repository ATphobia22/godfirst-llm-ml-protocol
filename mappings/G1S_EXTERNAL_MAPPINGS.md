# G1S ↔ External Framework Mappings (P4)

**Status:** Complementary reference only. G1S does not claim equivalence, certification, or regulatory compliance with any of these frameworks.

## NIST AI RMF (1.0) — function mapping

| NIST function | G1S controls | Notes |
|---------------|--------------|-------|
| GOVERN | G1S-009, G1S-011, governance docs | Accountability, transparency, appeals |
| MAP | G1S-012, STANDARD scope | System context, vendor neutrality |
| MEASURE | G1S-010, evaluation harness | Tests, evidence bundles |
| MANAGE | G1S-006, G1S-007, G1S-008, incident response | Fail-closed, least privilege, independent PEP |

## ISO/IEC 42001 themes

| Theme | G1S | Notes |
|-------|-----|-------|
| AI policy & objectives | STANDARD.md, policy packs | Organizational MS still required by ISO |
| Risk assessment | G1S-010, control matrix | Complementary inputs only |
| Data quality / privacy | G1S-004 | Not a full PIMS |
| Human oversight | G1S-006, G1S-007 `review` | |
| Transparency | G1S-011 | |

## OWASP LLM Top 10 themes

| OWASP theme | G1S controls |
|-------------|--------------|
| Prompt injection | G1S-005, G1S-008 |
| Insecure output handling | G1S-001, G1S-002 |
| Sensitive info disclosure | G1S-004 |
| Insecure plugin design | G1S-006, G1S-007 |
| Excessive agency | G1S-006, G1S-007 |
| Overreliance | G1S-003 |

## EU AI Act (high-level, non-legal)

| Topic | G1S relevance |
|-------|----------------|
| Transparency | G1S-011 |
| Human oversight | G1S-006/007 |
| Testing | G1S-010 |
| Privacy | G1S-004 |
| Prohibited exploitation patterns | G1S-001, G1S-002 |

**Legal notice:** Not legal advice. Deployers remain responsible for applicable law.
