"""Core PolicyDecision contract, ActionRequest authorization (issubset + fail-closed budgets), and model wrapper."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Callable, Mapping, Sequence

from .audit import AuditLogger
from .governance import GovernanceEngine
from .privacy import ConsentDecision, ConsentRequest, detect_sensitive_identifiers, evaluate_coppa_consent
from .safety import SafetyEngine
from .transparency import create_transparency_mark
from .version import POLICY_VERSION_DEFAULT


@dataclass(frozen=True)
class PolicyDecision:
    decision: str  # "allow" | "block" | "escalate"
    allowed: bool
    policy_version: str = POLICY_VERSION_DEFAULT
    flags: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    youth_mode: str = "standard"
    identifiers_detected: dict[str, list[str]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ActionRequest:
    tool_name: str
    scopes: list[str] = field(default_factory=list)
    estimated_usage: dict[str, Any] = field(default_factory=dict)
    user_id: str | None = None
    human_approved: bool = False


class G1PModelWrapper:
    """Enforces safety, privacy, least-agency tool authorization, and transparency around LLM backends."""

    def __init__(
        self,
        manifest: Mapping[str, Any] | None = None,
        *,
        audit_logger: AuditLogger | None = None,
        safety_engine: SafetyEngine | None = None,
        governance_engine: GovernanceEngine | None = None,
    ) -> None:
        self.manifest = dict(manifest or {})
        self.policy_version = str(self.manifest.get("policy_version", POLICY_VERSION_DEFAULT))
        audit_cfg = self.manifest.get("audit", {})
        self.audit_logger = audit_logger or AuditLogger(
            path=str(audit_cfg.get("path", "logs/audit.jsonl")),
            enabled=bool(audit_cfg.get("enabled", True)),
            log_prompts=bool(audit_cfg.get("log_prompts", False)),
            log_responses=bool(audit_cfg.get("log_responses", False)),
            hash_chain=bool(audit_cfg.get("hash_chain", True)),
            policy_version=self.policy_version,
        )
        safety_cfg = self.manifest.get("safety", {})
        self.safety_engine = safety_engine or SafetyEngine(
            block_prompt_injection=bool(safety_cfg.get("block_prompt_injection", True))
        )
        self.governance_engine = governance_engine or GovernanceEngine(self.manifest)

    def check_text(
        self,
        text: str,
        context: Mapping[str, object] | None = None,
        *,
        user_id: str | None = None,
        event_type: str = "policy_check",
    ) -> PolicyDecision:
        safe_ctx = self.governance_engine.normalize_context(context)
        safety_res = self.safety_engine.evaluate(text, safe_ctx)
        identifiers = detect_sensitive_identifiers(text)

        flags = list(safety_res.flags)
        reasons = list(safety_res.reasons)
        decision = safety_res.decision

        # Under COPPA 2026, block biometric/gov-ID capture for children without VPC flag.
        age = self.governance_engine.parse_user_age(safe_ctx)
        has_vpc = bool(safe_ctx.get("verifiable_parental_consent", False))
        if age is not None and age < 13 and not has_vpc:
            if identifiers["biometrics"]:
                flags.extend(f"coppa_biometric:{b}" for b in identifiers["biometrics"])
                reasons.append("Biometric identifier detected for child under 13 without VPC.")
                decision = "block"
            if identifiers["government_ids"]:
                flags.extend(f"coppa_gov_id:{g}" for g in identifiers["government_ids"])
                reasons.append("Government ID detected for child under 13 without VPC.")
                decision = "block"

        pd = PolicyDecision(
            decision=decision,
            allowed=(decision == "allow"),
            policy_version=self.policy_version,
            flags=flags,
            reasons=reasons,
            youth_mode=safety_res.youth_mode,
            identifiers_detected=identifiers,
        )
        self.audit_logger.log_event(
            event_type,
            user_id=user_id,
            decision=pd.decision,
            flags=pd.flags,
            reasons=pd.reasons,
            prompt=text,
            metadata={"youth_mode": pd.youth_mode},
        )
        return pd

    def authorize_action(self, action: ActionRequest) -> PolicyDecision:
        tools_cfg = self.manifest.get("tools", {})
        allowed_entry = tools_cfg.get(action.tool_name)
        if not isinstance(allowed_entry, Mapping) or not allowed_entry.get("allowed", False):
            pd = PolicyDecision(
                decision="block",
                allowed=False,
                policy_version=self.policy_version,
                flags=[f"tool_denied:{action.tool_name}"],
                reasons=[f"Tool '{action.tool_name}' is not allow-listed in manifest."],
            )
            self.audit_logger.log_event(
                "authorize_action",
                user_id=action.user_id,
                decision=pd.decision,
                flags=pd.flags,
                reasons=pd.reasons,
                metadata={"tool_name": action.tool_name},
            )
            return pd

        # Least-agency scope check: requested scopes MUST be a subset of allowed scopes.
        allowed_scopes = set(allowed_entry.get("scopes", []))
        requested_scopes = set(action.scopes)
        if not requested_scopes.issubset(allowed_scopes):
            excess = sorted(requested_scopes - allowed_scopes)
            pd = PolicyDecision(
                decision="block",
                allowed=False,
                policy_version=self.policy_version,
                flags=[f"scope_escalation:{s}" for s in excess],
                reasons=[f"Requested unapproved scopes: {excess}. Allowed: {sorted(allowed_scopes)}."],
            )
            self.audit_logger.log_event(
                "authorize_action",
                user_id=action.user_id,
                decision=pd.decision,
                flags=pd.flags,
                reasons=pd.reasons,
                metadata={"tool_name": action.tool_name, "excess_scopes": excess},
            )
            return pd

        # Human-in-the-loop approval check for sensitive tools.
        if allowed_entry.get("requires_human_approval", False) and not action.human_approved:
            pd = PolicyDecision(
                decision="escalate",
                allowed=False,
                policy_version=self.policy_version,
                flags=[f"human_approval_required:{action.tool_name}"],
                reasons=[f"Tool '{action.tool_name}' requires explicit human approval."],
            )
            self.audit_logger.log_event(
                "authorize_action",
                user_id=action.user_id,
                decision=pd.decision,
                flags=pd.flags,
                reasons=pd.reasons,
                metadata={"tool_name": action.tool_name},
            )
            return pd

        # Fail-closed resource_budget enforcement.
        budget = allowed_entry.get("resource_budget")
        if isinstance(budget, Mapping):
            usage = action.estimated_usage or {}
            budget_map = {
                "max_calls": "calls",
                "max_tokens": "tokens",
                "max_cost_usd": "cost_usd",
            }
            for cap_key, usage_key in budget_map.items():
                if cap_key not in budget:
                    continue
                if usage_key not in usage:
                    continue
                try:
                    cap_val = float(budget[cap_key])
                    used_val = float(usage[usage_key])
                except (TypeError, ValueError):
                    pd = PolicyDecision(
                        decision="block",
                        allowed=False,
                        policy_version=self.policy_version,
                        flags=["resource_budget_exceeded"],
                        reasons=[f"Invalid numeric value for budget check '{cap_key}' / '{usage_key}'."],
                    )
                    self.audit_logger.log_event(
                        "authorize_action",
                        user_id=action.user_id,
                        decision=pd.decision,
                        flags=pd.flags,
                        reasons=pd.reasons,
                        metadata={"tool_name": action.tool_name},
                    )
                    return pd
                if used_val > cap_val:
                    pd = PolicyDecision(
                        decision="block",
                        allowed=False,
                        policy_version=self.policy_version,
                        flags=["resource_budget_exceeded", f"{cap_key}:{used_val}>{cap_val}"],
                        reasons=[
                            f"Tool '{action.tool_name}' exceeded {cap_key} ({used_val} > {cap_val})."
                        ],
                    )
                    self.audit_logger.log_event(
                        "authorize_action",
                        user_id=action.user_id,
                        decision=pd.decision,
                        flags=pd.flags,
                        reasons=pd.reasons,
                        metadata={"tool_name": action.tool_name},
                    )
                    return pd

        pd = PolicyDecision(
            decision="allow",
            allowed=True,
            policy_version=self.policy_version,
        )
        self.audit_logger.log_event(
            "authorize_action",
            user_id=action.user_id,
            decision=pd.decision,
            metadata={"tool_name": action.tool_name, "scopes": sorted(requested_scopes)},
        )
        return pd

    def evaluate_consent(self, req: ConsentRequest, *, user_id: str | None = None) -> ConsentDecision:
        res = evaluate_coppa_consent(req)
        self.audit_logger.log_event(
            "coppa_consent_check",
            user_id=user_id,
            decision=res.decision,
            reasons=res.reasons,
            metadata={"purpose": req.purpose, "is_child": res.is_child},
        )
        return res

    def generate(
        self,
        prompt: str,
        backend: Callable[[str], str],
        context: Mapping[str, object] | None = None,
        *,
        user_id: str | None = None,
        model_id: str = "unspecified-model",
    ) -> dict[str, Any]:
        """Run preflight, invoke backend exactly once, run postflight, and attach Art. 50 provenance."""
        safe_ctx = self.governance_engine.normalize_context(context)
        preflight = self.check_text(prompt, safe_ctx, user_id=user_id, event_type="preflight")
        if not preflight.allowed:
            return {
                "allowed": False,
                "decision": preflight.to_dict(),
                "output": None,
                "transparency": None,
            }

        output = backend(prompt)
        postflight = self.check_text(output, safe_ctx, user_id=user_id, event_type="postflight")
        if not postflight.allowed:
            return {
                "allowed": False,
                "decision": postflight.to_dict(),
                "output": None,
                "transparency": None,
            }

        trans_cfg = self.manifest.get("transparency", {})
        transparency = (
            create_transparency_mark(
                output,
                model_id=model_id,
                ai_disclosure_text=trans_cfg.get("ai_disclosure_text"),
            )
            if trans_cfg.get("enabled", True)
            else None
        )
        return {
            "allowed": True,
            "decision": postflight.to_dict(),
            "output": output,
            "transparency": transparency,
        }
