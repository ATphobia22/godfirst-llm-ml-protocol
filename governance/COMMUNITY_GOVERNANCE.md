# G1S Community Governance (P2)

**Status:** Active for G1S Candidate 0.1+  
**Scope:** Process for stewardship, appeals, incidents, and version change control. Not a claim of formal accreditation or regulatory authority.

## Principles
1. Protect children and human dignity first.
2. Independent enforcement over marketing claims.
3. Privacy by default in evidence and audit.
4. Transparent, reversible decisions where possible.
5. No user must profess a faith to receive protection.

## Roles
| Role | Responsibility |
|------|----------------|
| **Stewards** | Maintain protocol text, merge process, release tags |
| **Assessors** | Review conformance evidence; declare independence |
| **Reporters** | File incidents, appeals, or safety findings |
| **Deployers** | Apply G1S in products; own local incident response |

## Decision types
- **Normative change:** alters MUST/SHOULD in `STANDARD.md` → requires steward review + version bump + changelog entry.
- **Implementation change:** code/tests only → normal PR + CI green.
- **Conformance claim:** external system asserts G1S-Basic/Strong/Holy → evidence bundle + optional assessor note.

## Appeals
1. File an appeal via GitHub Issue with label `appeal`, including: decision reference, control IDs, desired outcome, evidence.
2. Steward acknowledges within 14 days.
3. Outcome: uphold, reverse, or escalate for community discussion.
4. Appeal records store reason codes and redacted identifiers only (G1S-004).

## Incidents
1. Label `incident` or `security`.
2. Severity: S1 (active child harm / exploitation path) → immediate mitigation; S2 policy gap; S3 documentation.
3. Public disclosure SHOULD follow fix availability for S1/S2 when safe.
4. Incident log entries: timestamp, severity, control_ids, mitigation, no raw user content by default.

## Version change control
- Semantic versioning for the package (`pyproject.toml`).
- `STANDARD.md` version noted in header; breaking normative changes require major or explicit candidate stage bump.
- Deprecations announced in `CHANGELOG.md` with migration notes.

## Independence
Assessors MUST disclose conflicts of interest. G1S-Holy is community/ethical designation only — not divine authority, not ISO certification, not legal compliance.
