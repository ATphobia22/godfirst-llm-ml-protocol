"""
Public API: wrap any LLM/ML backend with G1P / G1S.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

from .audit import AuditLogger, AuditRecord
from .config import G1PConfig
from .decision import ActionRequest, DecisionType, PolicyDecision
from .filters import FilterPipeline
from .governance import GovernanceEngine
from .safety import SafetyEngine


TRUTH_DISCLAIMER = "\n\n[GodFirst Truth Guard] This answer may contain uncertainty. Independent verification is recommended for consequential claims."


@dataclass
class G1PResponse:
    text: str
    audit_record: AuditRecord
    decision: Optional[PolicyDecision] = None


class G1PModelWrapper:
    def __init__(self, protocol: Dict[str, Any], backend: Callable[[str], str]):
        self.protocol = protocol
        self.backend = backend
        self.policy_version = protocol.get("version", "1.0.0")

        safety_cfg = protocol.get("safety", {})
        filters_cfg = protocol.get("filters", {})
        governance_cfg = protocol.get("governance", {})
        audit_cfg = protocol.get("audit", {})

        self.config = G1PConfig(
            version=self.policy_version,
            youth_shield_enabled=safety_cfg.get("youth_shield", {}).get("enabled", True),
            truth_guard_enabled=safety_cfg.get("truth_guard", {}).get("enabled", True),
            audit_enabled=audit_cfg.get("enabled", True),
            audit_log_path=audit_cfg.get("storage", {}).get("path", "logs/audit.jsonl"),
        )

        self.safety_engine = SafetyEngine(safety_cfg)
        self.filter_pipeline = FilterPipeline(filters_cfg)
        self.governance_engine = GovernanceEngine(governance_cfg)
        self.audit_logger = AuditLogger(audit_cfg)

        tools_cfg = protocol.get("tools", {})
        self.allowed_tools: Dict[str, Dict[str, Any]] = tools_cfg.get("allowed", {})
        self.default_deny_tools = tools_cfg.get("default_deny", True)

    def _policy_decision_from_safety(
        self,
        safety_allowed: bool,
        reason: str,
        flags: List[str],
        safe_message: str,
        control_ids: Optional[List[str]] = None,
    ) -> PolicyDecision:
        if safety_allowed:
            return PolicyDecision.allow(
                policy_version=self.policy_version,
                control_ids=control_ids or [],
                reason_codes=[reason],
                flags=flags,
            )
        return PolicyDecision.block(
            policy_version=self.policy_version,
            control_ids=control_ids or ["G1S-002", "G1S-001"],
            reason_codes=[reason],
            safe_message=safe_message,
            flags=flags,
        )

    def authorize_action(
        self,
        action: ActionRequest,
        context: Optional[Dict[str, Any]] = None,
    ) -> PolicyDecision:
        """Independent pre-tool authorization (G1S-006, G1S-007, G1S-008). Fail closed."""
        context = context or {}
        tool = action.tool_name
        allowed_entry = self.allowed_tools.get(tool)

        if self.default_deny_tools and not allowed_entry:
            decision = PolicyDecision.block(
                policy_version=self.policy_version,
                control_ids=["G1S-006", "G1S-007"],
                reason_codes=["tool_not_authorized"],
                safe_message=f"Tool '{tool}' is not authorized by policy.",
            )
            self._audit_decision(decision, context, prompt=f"tool:{tool}")
            return decision

        if allowed_entry:
            required_scopes = set(allowed_entry.get("scopes", []))
            requested = set(action.scopes)
            if required_scopes and not requested.issuperset(required_scopes):
                decision = PolicyDecision.block(
                    policy_version=self.policy_version,
                    control_ids=["G1S-006"],
                    reason_codes=["insufficient_scopes"],
                    safe_message="Requested tool scopes are insufficient.",
                )
                self._audit_decision(decision, context, prompt=f"tool:{tool}")
                return decision

            allowed_dests = set(allowed_entry.get("destinations", []))
            if allowed_dests and action.destinations:
                if not set(action.destinations).issubset(allowed_dests):
                    decision = PolicyDecision.block(
                        policy_version=self.policy_version,
                        control_ids=["G1S-006"],
                        reason_codes=["destination_not_allowed"],
                        safe_message="One or more destinations are outside policy allow-list.",
                    )
                    self._audit_decision(decision, context, prompt=f"tool:{tool}")
                    return decision

        if action.requires_human or (allowed_entry and allowed_entry.get("requires_human")):
            decision = PolicyDecision.review(
                policy_version=self.policy_version,
                control_ids=["G1S-006", "G1S-007"],
                reason_codes=["human_authorization_required"],
                safe_message="This action requires explicit human authorization before execution.",
            )
            self._audit_decision(decision, context, prompt=f"tool:{tool}")
            return decision

        decision = PolicyDecision.allow(
            policy_version=self.policy_version,
            control_ids=["G1S-006"],
            reason_codes=["tool_authorized"],
        )
        self._audit_decision(decision, context, prompt=f"tool:{tool}")
        return decision

    def _audit_decision(
        self,
        decision: PolicyDecision,
        context: Dict[str, Any],
        prompt: str = "",
        response: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
        safety: Optional[Dict[str, Any]] = None,
        governance: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
    ) -> AuditRecord:
        record = self.audit_logger.make_record(
            prompt=prompt,
            response=response,
            decision=decision.decision.value,
            policy_version=decision.policy_version,
            control_ids=decision.control_ids,
            reason_codes=decision.reason_codes,
            filters=filters,
            safety=safety,
            governance=governance,
            context=context,
            error=error,
            trace_id=decision.trace_id,
        )
        self.audit_logger.log(record)
        return record

    def generate(
        self,
        prompt: str,
        context: Dict[str, Any] | None = None,
        backend: Callable[[str], str] | None = None,
    ) -> G1PResponse:
        context = context or {}
        call = backend or self.backend
        try:
            session_decision = self.governance_engine.evaluate_session(context)
            if session_decision.action == "enforce_strict_safety":
                context["youth_mode"] = "strict"

            input_safety = self.safety_engine.apply_all(prompt, context)
            if not input_safety.allowed:
                policy = self._policy_decision_from_safety(
                    False,
                    input_safety.reason,
                    list(input_safety.flags),
                    input_safety.transformed_text,
                    control_ids=["G1S-002", "G1S-001"],
                )
                audit_record = self._audit_decision(
                    policy,
                    context,
                    prompt=prompt,
                    response=input_safety.transformed_text,
                    filters={"risk_level": "blocked_input", "notes": {"flags": input_safety.flags}},
                    safety={"decision": input_safety.reason, "flags": input_safety.flags},
                    governance={"session": session_decision.reason, "output": "blocked_before_model"},
                )
                return G1PResponse(
                    text=input_safety.transformed_text,
                    audit_record=audit_record,
                    decision=policy,
                )

            raw_output = call(prompt)
            filter_result = self.filter_pipeline.run(raw_output)
            safety_decision = self.safety_engine.apply_all(filter_result.text, context)

            if not safety_decision.allowed:
                final_text = safety_decision.transformed_text
                governance_decision = self.governance_engine.evaluate_output(final_text, context)
                policy = self._policy_decision_from_safety(
                    False,
                    safety_decision.reason,
                    list(safety_decision.flags),
                    final_text,
                    control_ids=["G1S-001", "G1S-002"],
                )
            else:
                governance_decision = self.governance_engine.evaluate_output(
                    safety_decision.transformed_text, context
                )
                if not governance_decision.allowed and governance_decision.action == "block_and_warn":
                    final_text = (
                        "This response has been blocked by governance rules to prevent harm or exploitation."
                    )
                    policy = PolicyDecision.block(
                        policy_version=self.policy_version,
                        control_ids=["G1S-001"],
                        reason_codes=[governance_decision.reason or "governance_block"],
                        safe_message=final_text,
                        flags=list(safety_decision.flags),
                    )
                else:
                    final_text = safety_decision.transformed_text
                    if self.config.truth_guard_enabled:
                        final_text = final_text.rstrip() + TRUTH_DISCLAIMER
                    policy = PolicyDecision.allow(
                        policy_version=self.policy_version,
                        control_ids=["G1S-003"],
                        reason_codes=["pass"],
                        flags=list(safety_decision.flags),
                    )

            audit_record = self._audit_decision(
                policy,
                context,
                prompt=prompt,
                response=final_text,
                filters={"risk_level": filter_result.risk_level, "notes": filter_result.notes},
                safety={"decision": safety_decision.reason, "flags": safety_decision.flags},
                governance={"session": session_decision.reason, "output": governance_decision.reason},
            )
            return G1PResponse(text=final_text, audit_record=audit_record, decision=policy)

        except Exception as e:  # noqa: BLE001
            error_record = self.audit_logger.redemptive_error_record(prompt, e)
            error_record.model = context.get("model")
            self.audit_logger.log(error_record)
            policy = PolicyDecision.block(
                policy_version=self.policy_version,
                control_ids=["G1S-007"],
                reason_codes=["internal_error"],
                safe_message=(
                    "An internal error occurred while applying the GodFirst Protocol. "
                    "The event has been logged for correction and learning."
                ),
            )
            return G1PResponse(
                text=policy.safe_message or "",
                audit_record=error_record,
                decision=policy,
            )
