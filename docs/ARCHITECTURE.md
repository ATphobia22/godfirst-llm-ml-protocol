# G1P v1.0.0 Architecture Blueprint

## High-Level Flow

```mermaid
flowchart LR
  User["User / Client"] --> Server["g1p.server (19 Routes)"]
  Server --> Gov["g1p.governance (Safe Age + Context Copy)"]
  Gov --> Safety["g1p.safety (NFKC + Zero-Width + Word Boundary)"]
  Gov --> Privacy["g1p.privacy (COPPA 2026 VPC + Biometrics)"]
  Server --> Auth["g1p.api (issubset Scopes + Fail-Closed Budget)"]
  Server --> Trans["g1p.transparency (EU AI Act Art. 50 Mark)"]
  Server --> ADMT["g1p.admt (CO SB26-189 Human Review)"]
  Safety --> Audit["g1p.audit (SHA-256 Hash Chain + Atomic DSAR)"]
  Privacy --> Audit
  Auth --> Audit
  ADMT --> Audit
```

## Security & Design Invariants

- **Zero runtime dependencies:** Python 3.10+ standard library only (`offline-first` and air-gap friendly).
- **Fail-closed defaults:** Malformed `user_age` defaults to `strict` youth mode; malformed `resource_budget` values deny tool calls; missing `G1P_AUDIT_API_TOKEN` denies audit/DSAR endpoints (`403`).
- **Privacy by default:** `log_prompts=False`, `log_responses=False`, SHA-256 `user_id_hash`, secret redaction prior to truncation.
- **Least Agency (OWASP LLM03 / ASI02):** Tool authorizations strictly require `requested_scopes.issubset(allowed_scopes)` and numeric `resource_budget` enforcement.
- **Tamper Evidence:** Both JSONL audit logs (`prev_hash`/`record_hash`) and conformance evidence bundles (`bundle_sha256`) verify with SHA-256.
