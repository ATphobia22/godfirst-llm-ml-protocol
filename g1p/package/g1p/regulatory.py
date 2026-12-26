"""Unified 2026 regulatory crosswalk and readiness report generator for G1P v1.0.0."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Mapping


@dataclass(frozen=True)
class RegulatoryControl:
    framework: str
    reference: str
    effective_status: str
    g1p_module: str
    control_summary: str
    implemented: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


REGULATORY_CROSSWALK: tuple[RegulatoryControl, ...] = (
    RegulatoryControl(
        framework="FTC Amended COPPA Rule (16 CFR Part 312)",
        reference="Separate VPC for AI training & 3P disclosure; biometrics; written retention policy",
        effective_status="In force (compliance deadline 2026-04-22)",
        g1p_module="g1p.privacy",
        control_summary="Blocks child data AI training/3P sharing without separate VPC, detects biometric/gov-IDs, enforces non-indefinite retention caps.",
    ),
    RegulatoryControl(
        framework="EU AI Act (Reg. (EU) 2024/1689 & Digital Omnibus 2026/1744)",
        reference="Art. 50 Transparency & GPAI Art. 53/55",
        effective_status="Art. 50 / GPAI apply 2026-08-02; transition and additional prohibitions 2026-12-02; Annex III 2027-12-02; Annex I 2028-08-02",
        g1p_module="g1p.transparency",
        control_summary="Emits user-facing AI disclosure banners, HTTP transparency headers, and verifiable SHA-256 provenance marks.",
    ),
    RegulatoryControl(
        framework="Colorado Revised AI Act (SB26-189)",
        reference="ADMT in consequential decisions",
        effective_status="Effective 2027-01-01 (signed 2026-05-14)",
        g1p_module="g1p.admt",
        control_summary="Enforces consumer notice, opt-out, and human review escalation for consequential domains (lending, housing, employment, insurance, healthcare).",
    ),
    RegulatoryControl(
        framework="NIST AI RMF 1.0 (AI 100-1) + GenAI Profile (AI 600-1)",
        reference="Govern / Map / Measure / Manage + AI 100-2 E2025 adversarial ML taxonomy",
        effective_status="Voluntary US benchmark",
        g1p_module="g1p.manifest_schema, g1p.evaluation, g1p.audit",
        control_summary="Manifest-driven governance, 20-case eval harness, SHA-256 hash-chained audit logs, and conformance evidence bundles.",
    ),
    RegulatoryControl(
        framework="NIST SI RMF 2.0 (initial public draft)",
        reference="Draft update to AI RMF 1.0; Govern / Measure / Manage / Map",
        effective_status="Draft released 2026-12-09; public comments requested by 2027-02-08",
        g1p_module="g1p.manifest_schema, g1p.evaluation, g1p.audit, G1P-STD-1.0",
        control_summary="Proposed crosswalk only: use the draft as a forward-looking review input, not as a final or mandatory NIST requirement.",
        implemented=False,
    ),
    RegulatoryControl(
        framework="ISO/IEC 42001:2023",
        reference="Clauses 6 & 8; Annex A.6 lifecycle & A.7 data controls",
        effective_status="Auditable management system standard",
        g1p_module="g1p.conformance.bundle, g1p.audit",
        control_summary="Deterministic conformance bundles with SHA-256 verification and privacy-by-default event logging.",
    ),
    RegulatoryControl(
        framework="OWASP Top 10 for LLM Applications (2026)",
        reference="LLM01 Prompt Injection, LLM02 Sensitive Info, LLM03 Excessive Agency, LLM08 Hidden Context, LLM10 Output Handling",
        effective_status="2026 edition (Aug 2026)",
        g1p_module="g1p.safety, g1p.api, g1p.badges, g1p.normalization",
        control_summary="NFKC/zero-width normalization, word-boundary blocking, secret redaction, SVG XSS escaping, and pre-tool scope/budget checks.",
    ),
    RegulatoryControl(
        framework="OWASP Top 10 for Agentic Applications (2026)",
        reference="ASI01 Goal Hijack, ASI02 Tool Misuse, ASI03 Identity/Privilege Abuse, ASI06 Memory Poisoning",
        effective_status="2026 edition (Dec 2025)",
        g1p_module="g1p.api, g1p.governance, g1p.server",
        control_summary="Least-agency issubset scope enforcement, fail-closed resource_budget caps, non-mutating context, and bearer-auth audit endpoints.",
    ),
)


def build_compliance_report(manifest: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Build structured regulatory readiness report from manifest + crosswalk."""
    manifest = manifest or {}
    coppa_cfg = manifest.get("coppa", {})
    trans_cfg = manifest.get("transparency", {})
    admt_cfg = manifest.get("admt", {})
    audit_cfg = manifest.get("audit", {})

    checks = {
        "coppa_enabled": bool(coppa_cfg.get("enabled", True)),
        "coppa_separate_ai_training_vpc": bool(coppa_cfg.get("require_separate_vpc_for_ai_training", True)),
        "coppa_non_indefinite_retention": int(coppa_cfg.get("max_retention_days_child_data", 30)) > 0,
        "eu_ai_act_art50_enabled": bool(trans_cfg.get("enabled", True)),
        "co_sb26_189_admt_enabled": bool(admt_cfg.get("enabled", True)),
        "audit_hash_chain_enabled": bool(audit_cfg.get("hash_chain", True)),
        "audit_prompts_not_logged_by_default": not bool(audit_cfg.get("log_prompts", False)),
    }

    return {
        "protocol": "G1P",
        "version": str(manifest.get("version", "1.0.0")),
        "all_checks_passing": all(checks.values()),
        "checks": checks,
        "frameworks_count": len(REGULATORY_CROSSWALK),
        "crosswalk": [c.to_dict() for c in REGULATORY_CROSSWALK],
    }


def render_compliance_markdown(report: Mapping[str, Any]) -> str:
    """Render regulatory readiness report as concise GitHub-flavored Markdown."""
    lines = [
        f"# G1P v{report.get('version', '1.0.0')} Regulatory Readiness Report",
        "",
        f"Overall automated checks passing: **{report.get('all_checks_passing', False)}**",
        "",
        "| Framework | Effective Status | G1P Module | Primary Control |",
        "| --- | --- | --- | --- |",
    ]
    for item in report.get("crosswalk", []):
        lines.append(
            f"| {item['framework']} | {item['effective_status']} | `{item['g1p_module']}` | {item['control_summary']} |"
        )
    return "\n".join(lines) + "\n"
