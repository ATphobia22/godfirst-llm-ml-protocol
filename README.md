# GodFirst LLM/ML Protocol (G1P) v1.0.0

A zero-dependency, offline-capable Python 3.10+ AI safety, least-agency governance, and 2026 regulatory compliance protocol created by Anthony J. Tucker (`ATphobia22`).

Built to protect children, reject deception and dark patterns, enforce radical transparency, and deliver verifiable auditability aligned with **FTC Amended COPPA (April 22, 2026)**, **EU AI Act Article 50 (August 2, 2026)**, **Colorado Revised AI Act SB26-189 (January 1, 2027)**, **NIST AI RMF 1.0 / AI 600-1 / AI 100-2 E2025**, **ISO/IEC 42001:2023**, and **OWASP LLM & Agentic Top 10 (2026)**.


- [G1P-013–018 runtime enforcement and hardware handoff](docs/G1P-FAITH-NEUTRALITY-RUNTIME.md)

## Quick Start

```bash
# Run full CI verification gate (lint, tests, 20-case eval, conformance, regulatory report, badge, 5 demos)
make release-check

# Start the unified zero-dependency HTTP server (19 routes)
G1P_AUDIT_API_TOKEN="change-me-to-a-strong-random-token" make serve
```

## CLI Commands (`g1p`)

- `g1p version` — print package version (`1.0.0`)
- `g1p check "text" --youth-mode strict --user-age 12` — evaluate safety & COPPA identifiers
- `g1p consent-check --age 10 --purpose ai_training --vpc --separate-ai-vpc --retention-days 30` — check COPPA 2026 consent
- `g1p transparency-mark "content" --model-id my-model --synthetic` — emit EU AI Act Art. 50 provenance mark
- `g1p admt-assess lending --notice --human-review --opt-out` — assess Colorado SB26-189 consequential ADMT
- `g1p compliance --manifest manifest.json --format markdown` — generate regulatory readiness report
- `g1p eval --strict` — run 20-case safety & regulatory evaluation harness
- `g1p conformance --output artifacts/conformance-bundle.json` / `--verify <path>` — build/verify SHA-256 evidence bundle
- `g1p audit-verify logs/audit.jsonl` — verify SHA-256 audit hash chain integrity
- `g1p badge --level G1P-Strong --output artifacts/g1p-badge.svg` — generate XSS-safe SVG badge
- `g1p serve --host 127.0.0.1 --port 8081 --manifest manifest.json` — run HTTP server

## Deploy to GitHub via Codespaces (Browser Workflow)

1. Upload and extract `godfirst-llm-ml-protocol-v1.0.0.zip` into your `ATphobia22/godfirst-llm-ml-protocol` GitHub Codespace.
2. Run `bash scripts/bootstrap_codespaces.sh` to execute `make release-check`.
3. Commit and tag:
   ```bash
   git add -A
   git commit -m "feat: G1P v1.0.0 complete regulatory & guardrails release"
   git tag -a v1.0.0 -m "GodFirst LLM/ML Protocol v1.0.0"
   git push origin main --tags
   ```

## Browser console integration

Set `G1P_CORS_ORIGINS` to the exact HTTPS origin serving the React console. The API does not enable wildcard CORS. See [DEPLOYMENT.md](DEPLOYMENT.md) for the complete API/console contract and container deployment instructions.

## Production deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for the API/console integration contract, exact-origin CORS configuration, container build commands, and release gates.

## License

MIT License — freely given to all people, all nations, and all developers.


## GODFirst Standard and faith-neutrality safeguards

The proposed [G1P-STD-1.0 safety blueprint](docs/G1P-STD-1.0.md) includes equal organizational treatment, beneficiary freedom of conscience, voluntary and functionally separate devotional content, evidence-based provider ranking, organizational expression, notice, redress, and human-reviewed outcomes.

- [DOJ FBCI legal and G1P design crosswalk](docs/DOJ-FBCI-AND-G1P-CROSSWALK.md) — distinguishes archived Task Force history from current DOJ Part 38 guidance and maps source principles to product controls.
- [Machine-readable faith-neutrality criteria](criteria/G1P-FAITH-NEUTRALITY.json) — testable criteria G1P-013 through G1P-018, evidence expectations, and fail behavior.\n- [Implementation roadmap](docs/G1P-FAITH-NEUTRALITY-IMPLEMENTATION.md) — P0/P1/P2 engineering work and acceptance gates.\n- [Conformance worksheet](docs/G1P-FAITH-NEUTRALITY-CONFORMANCE.md) — scoped evidence and test recording.

These controls are proposed engineering requirements, not legal advice or a claim that a platform UI alone satisfies federal funding rules. Assess applicability by program, award, funding source, actor, jurisdiction, and facts.
