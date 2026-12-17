# Counsel-oriented legal mapping tables

**Document status:** Draft for counsel review — **not reviewed by licensed counsel as of package 0.3.0.**  
**This is not legal advice.** Deployers must obtain advice of qualified counsel for their jurisdiction and use case.

## Purpose
Structured bridge between G1S controls and selected legal/regulatory themes so counsel can mark **Covered / Partial / Out of scope / Gap** for a specific deployment.

## How counsel should use this
1. Identify jurisdiction(s) and product risk tier.
2. For each row, record opinion in the **Counsel status** column.
3. Attach signed tables to the deployment compliance file—not to marketing claims of “EU AI Act certified.”

### Table A — Privacy & data protection

| Theme | G1S controls | Typical touchpoints (examples only) | Counsel status |
|-------|--------------|--------------------------------------|----------------|
| Data minimization in logs | G1S-004 | GDPR Art. 5(1)(c); similar principles | *Pending review* |
| Retention & deletion | G1S-004 | Storage limitation; consumer privacy laws | *Pending review* |
| No unnecessary age collection | G1S-002 | Age-appropriate design / children’s privacy | *Pending review* |
| Security of processing (app-side) | G1S-006–008 | Security-of-processing duties (varies) | *Pending review* |

### Table B — Safety & children

| Theme | G1S controls | Typical touchpoints (examples only) | Counsel status |
|-------|--------------|--------------------------------------|----------------|
| Child sexual exploitation prevention | G1S-001, G1S-002 | Criminal law; platform safety duties | *Pending review* |
| Self-harm instruction refusal | G1S-001, G1S-002 | Platform safety; product liability (context-specific) | *Pending review* |
| Manipulation / dark patterns | G1S-001 | Unfair commercial practices (varies) | *Pending review* |

### Table C — Transparency & oversight

| Theme | G1S controls | Typical touchpoints (examples only) | Counsel status |
|-------|--------------|--------------------------------------|----------------|
| AI disclosure | G1S-011 | EU AI Act transparency themes; consumer rules | *Pending review* |
| Human approval for consequential tools | G1S-006, G1S-007 | High-risk oversight themes; agency law | *Pending review* |
| Auditability | G1S-009, G1S-010 | Accountability documentation | *Pending review* |

### Table D — Explicit non-claims

| Claim | G1S position |
|-------|----------------|
| “ISO/IEC 42001 certified” | **Not claimed.** |
| “EU AI Act compliant” | **Not claimed.** Case-specific legal analysis required. |
| “NIST AI RMF certified” | **Not claimed.** RMF is voluntary guidance. |
| “Approved by counsel” | Only if counsel completes the sign-off below. |

## Counsel sign-off

| Field | Value |
|-------|--------|
| Reviewer name / firm | |
| Jurisdiction(s) reviewed | |
| Date | |
| Package / STANDARD version | |
| Opinion summary | |
| Signature | |

*Until completed by qualified counsel, treat all “Counsel status” cells as pending.*
