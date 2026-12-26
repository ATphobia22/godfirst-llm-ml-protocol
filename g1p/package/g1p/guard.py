"""High-level Guardrail facade combining safety, COPPA 2026 privacy, EU AI Act Art. 50, CO SB26-189 ADMT, and auditing."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Mapping

from .admt import ADMTAssessment, assess_admt_decision
from .api import ActionRequest, G1PModelWrapper, PolicyDecision
from .audit import AuditLogger
from .loader import load_protocol
from .privacy import ConsentDecision, ConsentRequest
from .faith_neutrality import DevotionalActivity, FaithNeutralityEngine, FundingContext, NoticeDelivery, ProviderProfile, ProviderRecord, RankingRubric, ServiceRequest
from .regulatory import build_compliance_report
from .transparency import create_transparency_mark
from .version import __version__

DEFAULT_MANIFEST: dict[str, Any] = {
    "protocol": "G1P",
    "version": __version__,
    "policy_version": __version__,
    "safety": {"enabled": True, "youth_mode_default": "strict", "block_prompt_injection": True},
    "audit": {
        "enabled": True,
        "path": "logs/audit.jsonl",
        "log_prompts": False,
        "log_responses": False,
        "hash_chain": True,
        "retention_days": 30,
    },
    "coppa": {
        "enabled": True,
        "child_age_threshold": 13,
        "max_retention_days_child_data": 30,
        "require_separate_vpc_for_ai_training": True,
        "require_separate_vpc_for_third_party_disclosure": True,
    },
    "transparency": {
        "enabled": True,
        "ai_disclosure_text": f"You are interacting with an AI system governed by G1P v{__version__}.",
        "label_synthetic_content": True,
    },
    "admt": {
        "enabled": True,
        "consequential_domains": [
            "credit",
            "lending",
            "employment",
            "housing",
            "insurance",
            "healthcare",
            "education_admissions",
            "legal_services",
        ],
        "require_human_review": True,
        "require_consumer_notice": True,
    },
    "faith_neutrality": {"database_path": "logs/faith-neutrality.sqlite3"},
    "tools": {
        "search_docs": {
            "allowed": True,
            "scopes": ["read"],
            "resource_budget": {"max_calls": 20, "max_tokens": 16000, "max_cost_usd": 0.25},
        },
        "draft_summary": {
            "allowed": True,
            "scopes": ["read", "draft"],
            "resource_budget": {"max_calls": 10, "max_tokens": 8000, "max_cost_usd": 0.15},
        },
    },
}


class Guardrail:
    """Primary public API for integrating G1P v1.0.0 into Python applications."""

    def __init__(
        self,
        manifest: Mapping[str, Any],
        *,
        audit_enabled: bool | None = None,
        audit_path: str | Path | None = None,
    ) -> None:
        self.manifest = dict(manifest)
        audit_cfg = dict(self.manifest.get("audit", {}))
        if audit_enabled is not None:
            audit_cfg["enabled"] = bool(audit_enabled)
        if audit_path is not None:
            audit_cfg["path"] = str(audit_path)
        self.manifest["audit"] = audit_cfg

        self._audit = AuditLogger(
            path=str(audit_cfg.get("path", "logs/audit.jsonl")),
            enabled=bool(audit_cfg.get("enabled", True)),
            log_prompts=bool(audit_cfg.get("log_prompts", False)),
            log_responses=bool(audit_cfg.get("log_responses", False)),
            hash_chain=bool(audit_cfg.get("hash_chain", True)),
            policy_version=str(self.manifest.get("policy_version", __version__)),
        )
        self._wrapper = G1PModelWrapper(self.manifest, audit_logger=self._audit)
        faith_cfg = self.manifest.get("faith_neutrality", {})
        default_case_db = str(Path(audit_cfg.get("path", "logs/audit.jsonl")).with_name("faith-neutrality.sqlite3"))
        self.faith_neutrality = FaithNeutralityEngine(
            database_path=faith_cfg.get("database_path", default_case_db),
            policy_version=str(self.manifest.get("policy_version", __version__)),
            audit_logger=self._audit,
        )

    @classmethod
    def defaults(
        cls,
        *,
        audit_enabled: bool = True,
        audit_path: str | Path = "logs/audit.jsonl",
    ) -> "Guardrail":
        return cls(DEFAULT_MANIFEST, audit_enabled=audit_enabled, audit_path=audit_path)

    @classmethod
    def from_manifest(
        cls,
        path: str | Path,
        *,
        audit_enabled: bool | None = None,
        audit_path: str | Path | None = None,
    ) -> "Guardrail":
        manifest = load_protocol(path)
        return cls(manifest, audit_enabled=audit_enabled, audit_path=audit_path)

    @property
    def audit_logger(self) -> AuditLogger:
        return self._audit

    def check(
        self,
        text: str,
        context: Mapping[str, object] | None = None,
        *,
        user_id: str | None = None,
    ) -> PolicyDecision:
        return self._wrapper.check_text(text, context, user_id=user_id, event_type="check")

    def screen_fields(
        self,
        fields: Mapping[str, object],
        context: Mapping[str, object] | None = None,
        *,
        user_id: str | None = None,
    ) -> dict[str, Any]:
        results: dict[str, Any] = {}
        all_flags: list[str] = []
        blocked_fields: list[str] = []
        for name, value in fields.items():
            pd = self._wrapper.check_text(str(value), context, user_id=user_id, event_type="screen_field")
            results[name] = pd.to_dict()
            if not pd.allowed:
                blocked_fields.append(name)
                all_flags.extend(f"{name}:{f}" for f in pd.flags)
        return {
            "allowed": len(blocked_fields) == 0,
            "decision": "allow" if not blocked_fields else "block",
            "blocked_fields": blocked_fields,
            "flags": all_flags,
            "fields": results,
        }

    def authorize_action(self, action: ActionRequest) -> PolicyDecision:
        return self._wrapper.authorize_action(action)

    def evaluate_consent(self, req: ConsentRequest, *, user_id: str | None = None) -> ConsentDecision:
        return self._wrapper.evaluate_consent(req, user_id=user_id)

    def evaluate_provider_eligibility(self, provider: ProviderRecord, required_criteria: list[str]):
        return self.faith_neutrality.evaluate_provider_eligibility(provider, required_criteria)

    def rank_providers(
        self, providers: list[ProviderRecord], rubric: RankingRubric,
        required_eligibility_criteria: list[str],
    ):
        return self.faith_neutrality.rank_providers(
            providers, rubric, required_eligibility_criteria
        )

    def record_devotional_consent(self, **kwargs: Any):
        return self.faith_neutrality.record_devotional_consent(**kwargs)

    def revoke_devotional_consent(self, **kwargs: Any):
        return self.faith_neutrality.revoke_devotional_consent(**kwargs)

    def evaluate_beneficiary_service(self, request: ServiceRequest):
        return self.faith_neutrality.evaluate_service(request)

    def evaluate_funding_notice(self, funding: FundingContext, delivery: NoticeDelivery):
        return self.faith_neutrality.evaluate_notice(funding, delivery)

    def evaluate_devotional_activity(self, funding: FundingContext, activity: DevotionalActivity):
        return self.faith_neutrality.evaluate_devotional_activity(funding, activity)

    def validate_provider_profile(self, profile: ProviderProfile):
        return self.faith_neutrality.validate_provider_profile(profile)

    def submit_beneficiary_complaint(self, **kwargs: Any):
        return self.faith_neutrality.submit_complaint(**kwargs)

    def submit_provider_appeal(self, **kwargs: Any):
        return self.faith_neutrality.submit_appeal(**kwargs)

    def resolve_faith_neutrality_case(self, **kwargs: Any):
        return self.faith_neutrality.resolve_case(**kwargs)

    def record_faith_neutrality_outcome(self, **kwargs: Any):
        return self.faith_neutrality.record_outcome_metric(**kwargs)

    def faith_neutrality_outcome_summary(self, program_id: str):
        return self.faith_neutrality.outcome_summary(program_id)

    def mark_transparency(
        self,
        content: str,
        *,
        model_id: str = "unspecified-model",
        content_type: str = "text/plain",
        synthetic_media: bool = False,
    ) -> dict[str, Any]:
        trans_cfg = self.manifest.get("transparency", {})
        return create_transparency_mark(
            content,
            model_id=model_id,
            content_type=content_type,
            synthetic_media=synthetic_media,
            ai_disclosure_text=trans_cfg.get("ai_disclosure_text"),
        )

    def assess_admt(
        self,
        domain: str,
        *,
        consumer_notice_provided: bool = False,
        human_review_available: bool = False,
        human_reviewer_approved: bool = False,
        opt_out_offered: bool = False,
        user_id: str | None = None,
    ) -> ADMTAssessment:
        admt_cfg = self.manifest.get("admt", {})
        res = assess_admt_decision(
            domain,
            consumer_notice_provided=consumer_notice_provided,
            human_review_available=human_review_available,
            human_reviewer_approved=human_reviewer_approved,
            opt_out_offered=opt_out_offered,
            consequential_domains=admt_cfg.get("consequential_domains", ()),
        )
        self._audit.log_event(
            "admt_assessment",
            user_id=user_id,
            decision=res.decision,
            reasons=res.missing_controls,
            metadata={"domain": res.domain, "is_consequential": res.is_consequential},
        )
        return res

    def compliance_report(self) -> dict[str, Any]:
        return build_compliance_report(self.manifest)

    def generate(
        self,
        prompt: str,
        backend: Callable[[str], str],
        context: Mapping[str, object] | None = None,
        *,
        user_id: str | None = None,
        model_id: str = "unspecified-model",
    ) -> dict[str, Any]:
        return self._wrapper.generate(prompt, backend, context, user_id=user_id, model_id=model_id)
