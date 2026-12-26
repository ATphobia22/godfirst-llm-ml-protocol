# G1P-013–018 Runtime Enforcement

Status: implemented in the Python reference runtime; hardware adapter contract implemented; physical RTL port-level integration remains pending target-repository verification.

## Runtime components

The zero-dependency package exposes `FaithNeutralityEngine` through `Guardrail.faith_neutrality` and convenience methods on `Guardrail`.

| Control | Runtime enforcement | Fail-closed behavior |
|---|---|---|
| G1P-013 | Provider eligibility uses the same closed set of objective program criteria for every provider; ranking accepts only the fixed service-evidence feature set. Religious affiliation, identity, mission, or lack of affiliation is never read as an eligibility or ranking feature. | Missing/invalid eligibility evidence or unsupported features require review; invalid ranking features suppress ranked output. |
| G1P-014 | Baseline beneficiary eligibility is evaluated independently from devotional-content choice. | Ineligible baseline service remains blocked for service eligibility reasons; declining devotional content never changes an otherwise eligible baseline decision. |
| G1P-015 | Devotional participation requires voluntary choice. For a configured covered direct-DOJ funding scope, explicitly religious activity cannot be charged to direct assistance and must be separate in time or location. | Non-voluntary activity, directly charged religious activity, or missing required separation is blocked. |
| G1P-016 | Provider rankings require complete, bounded, source-referenced service evidence with timezone-aware observation dates and a configurable maximum age. Provider appeals are persisted for independent human review. | Missing evidence suppresses rank claims; unsupported ranks are not emitted. |
| G1P-017 | Provider-authored mission and expression are preserved and attributed. | A requested restriction without a documented legal, award, or platform basis is escalated for human review. |
| G1P-018 | Program-scoped notice version/delivery checks, durable complaints and appeals, conflict-aware case resolution, and provenance-backed outcome metrics. | Missing/late/wrong-version required notices block; conflicted reviewers cannot resolve cases. |

The funding-scope booleans are explicit deployment configuration inputs, not legal conclusions inferred by the library. A program owner must establish whether Part 38 applies and which funding restrictions govern the activity. This runtime is not legal advice or a DOJ compliance certification.

## HTTP API

The stdlib server exposes these endpoints:

- `POST /g1p/faith-neutrality/eligibility`
- `POST /g1p/faith-neutrality/rank` (requires `required_eligibility_criteria`, boolean eligibility evidence, and a source reference plus timezone-aware observation timestamp for every scored feature; stale evidence suppresses ranking)
- `POST /g1p/faith-neutrality/service`
- `POST /g1p/faith-neutrality/consents` and `POST /g1p/faith-neutrality/consents/revoke` (trusted consent-capture service only)
- `POST /g1p/faith-neutrality/notice`
- `POST /g1p/faith-neutrality/devotional-activity`
- `POST /g1p/faith-neutrality/provider-profile`
- `POST /g1p/faith-neutrality/complaints`
- `POST /g1p/faith-neutrality/appeals`
- `POST /g1p/faith-neutrality/resolve-case`
- `POST /g1p/faith-neutrality/outcomes`
- `GET /g1p/faith-neutrality/outcomes?program_id=PROGRAM`
- `POST /g1p/hardware/envelope`

The hardware signing endpoint requires both `G1P_HARDWARE_API_TOKEN` and `G1P_HARDWARE_SIGNING_KEY`. Consent receipt capture/revocation requires `G1P_CONSENT_CAPTURE_API_TOKEN`; consent receipts are stored against beneficiary and content IDs, and revoked/declined receipts cannot authorize devotional output. Case resolution requires `G1P_CASE_REVIEW_API_TOKEN`; verified expression restrictions require `G1P_RESTRICTION_REVIEW_API_TOKEN` and an identified reviewer; outcome ingestion requires `G1P_OUTCOME_API_TOKEN`. The signing key must contain at least 32 UTF-8 bytes. Do not commit any of these values. Use a secrets manager in deployed environments.

## Persistence and audit

Complaints, appeals, case reviews, and outcome metrics are stored in a SQLite database configured by `faith_neutrality.database_path` in the manifest. If omitted, the database is created beside the configured audit log. G1P audit events contain case references and routing metadata; beneficiary narratives are stored in the case database and are not copied into audit metadata.

Outcome metrics require a program, service, metric name, numeric value, and source reference. Aggregates are descriptive evidence, not proof of causation or an independent impact evaluation.

## Hardware handoff contract

`HardwareDecisionBridge` signs a canonical JSON envelope with HMAC-SHA256. The receiver must validate:

1. Signature and schema version.
2. Exact policy version.
3. Timestamp freshness (default 30 seconds).
4. Strictly increasing sequence number, persisted by the trusted receiver across restarts.
5. Decision/flag consistency and the 16-bit mask bound.

Only `verify_and_map` returns the adapter-level handshake values:
- `policy_decision_valid`: asserted only after all verification succeeds.
- `policy_flags`: zero for allow; bit 15 for block/review, using the shared governance hold/interlock.

G1P-013–018 do not receive six invented semantic RTL bits. The shared hold bit is deliberately conservative: the RTL can enforce a stop/hold decision but cannot determine religious identity fairness, beneficiary understanding, or whether consent was voluntary. The signed envelope retains control IDs, reason code, trace ID, policy version, timestamp, and sequence for the trusted software bridge and audit trail.

**Physical integration gate:** the hardware repository's current RTL and bridge files must be fetched and checked before binding these adapter keys to actual Verilog port names or claiming hardware simulation/formal coverage. The current hardware repository lookup is redirecting to a repository ID that the available GitHub connector cannot resolve by its old name. Therefore this branch does not claim the physical RTL has been changed or that the new policy path has passed RTL simulation. The existing fixed-Verilog design remains the enforcement target; no dashboard, React app, or runtime Verilog generator is introduced.

## Verification

Run:

```sh
make lint
make test
make eval
make release-check
```

The runtime regression suite covers identity-blind eligibility and scoring, forbidden ranking features, beneficiary opt-out invariance, direct-funding separation, notice-version and service-time matching, provider-expression preservation, complaint/appeal persistence, reviewer conflicts, outcome provenance, protected write routes, HMAC tamper rejection, sequence replay rejection, and RTL adapter handshake values.
