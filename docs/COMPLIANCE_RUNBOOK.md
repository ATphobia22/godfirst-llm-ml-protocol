# G1P v1.0.0 Compliance & Operations Runbook

## 1. Pre-Deployment Verification
Run `make release-check` before every release or tag. Confirm:
- `compileall` clean across all modules, tests, and examples
- All unit and live HTTP integration tests pass
- 20/20 evaluation harness cases pass (`g1p eval --strict`)
- Conformance evidence bundle verifies cleanly (`g1p conformance --verify artifacts/conformance-bundle.json`)
- Regulatory readiness report reports `all_checks_passing: true`

## 2. Production Secrets & Server Hardening
- Set `G1P_AUDIT_API_TOKEN` to a strong random secret before exposing `/g1p/audit`, `/g1p/audit/verify`, or `/g1p/dsar/delete`.
- Run behind TLS termination when exposed outside `127.0.0.1`.
- Container runs as non-root user `g1p` with built-in `/health` probe.

## 3. Written Data Retention Policy (COPPA 2026)
- **Data collected:** hashed user identifiers (`user_id_hash`), event type, policy decision, matched rule flags, and redacted error summaries. Prompts and responses are **not logged by default** (`log_prompts: false`, `log_responses: false`).
- **Business purpose:** safety enforcement, security monitoring, and verifiable compliance auditing.
- **Deletion timeframe:** maximum **30 days** (`max_retention_days_child_data: 30` in `manifest.json`). Indefinite retention is prohibited.

## 4. DSAR Access & Deletion Procedure
1. Query records: `GET /g1p/audit?user_id=<id>` with `Authorization: Bearer $G1P_AUDIT_API_TOKEN`.
2. Delete records atomically and re-chain remaining log: `POST /g1p/dsar/delete` with JSON `{"user_id": "<id>"}`.
3. Confirm hash-chain integrity: `GET /g1p/audit/verify` or `g1p audit-verify logs/audit.jsonl`.

## 5. Incident Response & Rollback
1. Run `g1p audit-verify logs/audit.jsonl` to confirm audit integrity.
2. Quarantine offending tool permissions in `manifest.json` (`"allowed": false`).
3. Roll back to prior git tag (`git checkout <tag>`) and re-run `make release-check`.
