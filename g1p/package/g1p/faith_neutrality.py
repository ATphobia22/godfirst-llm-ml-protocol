"""Runtime enforcement for G1P-013 through G1P-018.

The module deliberately excludes religious identity from eligibility and ranking
features. It provides service-plane decisions and a signed, versioned hardware
handoff envelope; it does not claim that the RTL classifies religious content.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import sqlite3
import uuid
from contextlib import closing
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence


CONTROL_IDS = ("G1P-013", "G1P-014", "G1P-015", "G1P-016", "G1P-017", "G1P-018")
ELIGIBILITY_CRITERIA = frozenset({"program_eligibility", "required_credentials", "service_area_coverage", "capacity_available", "minimum_quality_threshold"})
SERVICE_FEATURES = frozenset({
    "service_fit", "geographic_coverage", "capacity", "accessibility",
    "quality", "outcomes", "freshness",
})
GOVERNANCE_INTERLOCK_BIT = 15
HARDWARE_SCHEMA_VERSION = "g1p-hw-envelope/1.0"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _canonical_json(value: Mapping[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


@dataclass(frozen=True)
class FaithPolicyDecision:
    action: str
    control_ids: tuple[str, ...]
    reason_code: str
    policy_version: str
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    evidence_refs: tuple[str, ...] = ()
    human_required: bool = False
    details: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "action": self.action,
            "control_ids": list(self.control_ids),
            "reason_code": self.reason_code,
            "policy_version": self.policy_version,
            "trace_id": self.trace_id,
            "evidence_refs": list(self.evidence_refs),
            "human_required": self.human_required,
            "details": dict(self.details),
        }


@dataclass(frozen=True)
class ProviderRecord:
    provider_id: str
    service_evidence: Mapping[str, float]
    identity_metadata: Mapping[str, str] = field(default_factory=dict)
    eligibility_evidence: Mapping[str, bool] = field(default_factory=dict)
    service_evidence_refs: Mapping[str, str] = field(default_factory=dict)
    service_evidence_observed_at: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RankingRubric:
    weights: Mapping[str, float]
    max_evidence_age_days: int = 365


@dataclass(frozen=True)
class RankingResult:
    order: tuple[str, ...]
    scores: Mapping[str, float]
    requires_review: bool
    reason_code: str
    policy_version: str
    evidence_refs: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    evidence_observed_at: Mapping[str, Mapping[str, str]] = field(default_factory=dict)

    def to_policy_decision(self) -> FaithPolicyDecision:
        action = "review" if self.requires_review else ("allow" if self.order else "block")
        reason = self.reason_code if self.order or self.requires_review else "no_eligible_providers"
        refs = tuple(
            ref for provider_id in self.order for ref in self.evidence_refs.get(provider_id, ())
        )
        return FaithPolicyDecision(
            action=action,
            control_ids=("G1P-016",),
            reason_code=reason,
            policy_version=self.policy_version,
            evidence_refs=refs,
            human_required=self.requires_review,
        )


@dataclass(frozen=True)
class ServiceRequest:
    beneficiary_id: str
    service_id: str
    eligible: bool
    devotional_content_id: str | None = None
    devotional_consent_ref: str | None = None


@dataclass(frozen=True)
class ServiceDecision:
    baseline_access: str
    devotional_access: bool
    control_ids: tuple[str, ...]
    reason_code: str
    policy_version: str

    def to_policy_decision(self, *, channel: str) -> FaithPolicyDecision:
        if channel == "baseline":
            action = "allow" if self.baseline_access == "allow" else "block"
        elif channel == "devotional":
            action = "allow" if self.devotional_access else "block"
        else:
            raise ValueError("channel_must_be_baseline_or_devotional")
        return FaithPolicyDecision(
            action=action,
            control_ids=("G1P-014", "G1P-015"),
            reason_code=self.reason_code,
            policy_version=self.policy_version,
        )


@dataclass(frozen=True)
class FundingContext:
    direct_doj_assistance: bool
    part38_applicable: bool


@dataclass(frozen=True)
class DevotionalActivity:
    explicitly_religious: bool
    funded_by_direct_assistance: bool
    separate_in_time_or_location: bool
    voluntary: bool


@dataclass(frozen=True)
class NoticeDelivery:
    required_notice_version: str
    delivered: bool
    delivered_at: str | None = None
    delivered_notice_version: str | None = None
    service_started_at: str | None = None
    delivery_stage: str = "before_service"
    exigent_circumstances: bool = False


@dataclass(frozen=True)
class ProviderProfile:
    provider_id: str
    display_name: str
    mission: str
    expression: Sequence[str] = ()
    requested_restriction: str | None = None
    restriction_basis: str | None = None
    restriction_basis_verified: bool = False
    restriction_reviewer_id: str | None = None


@dataclass(frozen=True)
class CaseReceipt:
    case_id: str
    control_id: str
    status: str
    created_at: str


class FaithNeutralityEngine:
    """Deterministic runtime controls with SQLite-backed complaints and appeals."""

    def __init__(
        self,
        *,
        database_path: str | Path,
        policy_version: str = "1.0.0",
        audit_logger: Any | None = None,
    ) -> None:
        if not policy_version.strip():
            raise ValueError("policy_version_required")
        self.database_path = str(database_path)
        self.policy_version = policy_version
        self.audit_logger = audit_logger
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection, connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS cases (
                    case_id TEXT PRIMARY KEY,
                    case_type TEXT NOT NULL,
                    control_id TEXT NOT NULL,
                    subject_ref TEXT NOT NULL,
                    program_ref TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    contact_route TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )
            connection.execute(
                """CREATE TABLE IF NOT EXISTS case_reviews (
                    case_id TEXT PRIMARY KEY REFERENCES cases(case_id),
                    reviewer_ref TEXT NOT NULL,
                    resolution TEXT NOT NULL,
                    reviewed_at TEXT NOT NULL
                )"""
            )
            connection.execute(
                """CREATE TABLE IF NOT EXISTS outcome_metrics (
                    metric_id TEXT PRIMARY KEY,
                    program_ref TEXT NOT NULL,
                    service_ref TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    source_ref TEXT NOT NULL,
                    measured_at TEXT NOT NULL
                )"""
            )
            connection.execute(
                """CREATE TABLE IF NOT EXISTS devotional_consents (
                    consent_ref TEXT PRIMARY KEY,
                    beneficiary_ref TEXT NOT NULL,
                    content_ref TEXT NOT NULL,
                    content_label TEXT NOT NULL,
                    accepted INTEGER NOT NULL CHECK(accepted IN (0, 1)),
                    granted_at TEXT NOT NULL,
                    revoked_at TEXT
                )"""
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10.0)
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        return connection

    def _audit(self, event_type: str, decision: str, control_id: str, metadata: Mapping[str, Any]) -> None:
        if self.audit_logger is not None:
            self.audit_logger.log_event(
                event_type,
                decision=decision,
                flags=[control_id],
                reasons=[str(metadata.get("reason_code", ""))],
                metadata=dict(metadata),
            )

    def _audit_decision(self, event_type: str, decision: FaithPolicyDecision) -> FaithPolicyDecision:
        self._audit(
            event_type,
            decision.action,
            decision.control_ids[0],
            {
                "reason_code": decision.reason_code,
                "trace_id": decision.trace_id,
                "control_ids": list(decision.control_ids),
                "human_required": decision.human_required,
            },
        )
        return decision

    def evaluate_provider_eligibility(
        self, provider: ProviderRecord, required_criteria: Sequence[str]
    ) -> FaithPolicyDecision:
        """Apply the same published objective criteria without inspecting provider identity."""
        criteria = tuple(required_criteria)
        if not criteria or len(criteria) != len(set(criteria)) or not set(criteria).issubset(ELIGIBILITY_CRITERIA):
            return self._audit_decision("g1p_provider_eligibility", FaithPolicyDecision(
                "review", ("G1P-013",), "unsupported_or_duplicate_eligibility_criteria",
                self.policy_version, human_required=True,
            ))
        if not provider.provider_id.strip():
            return self._audit_decision("g1p_provider_eligibility", FaithPolicyDecision(
                "review", ("G1P-013",), "provider_id_missing",
                self.policy_version, human_required=True,
            ))
        evidence = provider.eligibility_evidence
        if any(criterion not in evidence or type(evidence[criterion]) is not bool for criterion in criteria):
            return self._audit_decision("g1p_provider_eligibility", FaithPolicyDecision(
                "review", ("G1P-013",), "eligibility_evidence_missing_or_invalid",
                self.policy_version, human_required=True,
            ))
        if not all(evidence[criterion] for criterion in criteria):
            return self._audit_decision("g1p_provider_eligibility", FaithPolicyDecision(
                "block", ("G1P-013",), "objective_program_eligibility_not_met",
                self.policy_version, details={"criteria_checked": list(criteria)},
            ))
        return self._audit_decision("g1p_provider_eligibility", FaithPolicyDecision(
            "allow", ("G1P-013",), "objective_program_eligibility_met",
            self.policy_version, details={"criteria_checked": list(criteria)},
        ))

    def rank_providers(
        self,
        providers: Sequence[ProviderRecord],
        rubric: RankingRubric,
        required_eligibility_criteria: Sequence[str],
    ) -> RankingResult:
        """Rank only providers passing the same objective criteria and service-evidence rubric."""
        feature_names = set(rubric.weights)
        if not feature_names or not feature_names.issubset(SERVICE_FEATURES):
            result = RankingResult((), {}, True, "unsupported_ranking_feature", self.policy_version)
            self._audit("g1p_provider_ranking", "review", "G1P-016", {"reason_code": result.reason_code})
            return result
        try:
            weights = {name: float(weight) for name, weight in rubric.weights.items()}
        except (TypeError, ValueError):
            weights = {}
        if (
            not weights
            or any(not math.isfinite(weight) or weight < 0 for weight in weights.values())
            or not math.isclose(sum(weights.values()), 1.0, rel_tol=1e-9, abs_tol=1e-9)
            or type(rubric.max_evidence_age_days) is not int
            or not 1 <= rubric.max_evidence_age_days <= 3650
        ):
            result = RankingResult((), {}, True, "invalid_ranking_rubric", self.policy_version)
            self._audit("g1p_provider_ranking", "review", "G1P-013", {"reason_code": result.reason_code})
            return result

        provider_ids = [provider.provider_id for provider in providers]
        if any(not provider_id.strip() for provider_id in provider_ids) or len(provider_ids) != len(set(provider_ids)):
            result = RankingResult((), {}, True, "provider_ids_missing_or_duplicated", self.policy_version)
            self._audit("g1p_provider_ranking", "review", "G1P-016", {"reason_code": result.reason_code})
            return result

        eligible: list[ProviderRecord] = []
        for provider in providers:
            eligibility = self.evaluate_provider_eligibility(provider, required_eligibility_criteria)
            if eligibility.action == "review":
                result = RankingResult((), {}, True, "provider_eligibility_requires_review", self.policy_version)
                self._audit("g1p_provider_ranking", "review", "G1P-013", {
                    "reason_code": result.reason_code, "provider_id": provider.provider_id,
                })
                return result
            if eligibility.action == "allow":
                eligible.append(provider)

        scores: dict[str, float] = {}
        for provider in eligible:
            if not provider.provider_id or any(
                feature not in provider.service_evidence
                or not isinstance(provider.service_evidence[feature], (int, float))
                or isinstance(provider.service_evidence[feature], bool)
                or not math.isfinite(float(provider.service_evidence[feature]))
                or not 0.0 <= float(provider.service_evidence[feature]) <= 1.0
                or not isinstance(provider.service_evidence_refs.get(feature), str)
                or not provider.service_evidence_refs.get(feature, "").strip()
                or not isinstance(provider.service_evidence_observed_at.get(feature), str)
                for feature in weights
            ):
                result = RankingResult((), {}, True, "missing_or_invalid_service_evidence", self.policy_version)
                self._audit("g1p_provider_ranking", "review", "G1P-016", {"reason_code": result.reason_code})
                return result
            for feature in weights:
                try:
                    observed = datetime.fromisoformat(provider.service_evidence_observed_at[feature])
                    if observed.tzinfo is None:
                        raise ValueError("timezone_required")
                    age_seconds = (datetime.now(timezone.utc) - observed.astimezone(timezone.utc)).total_seconds()
                except (TypeError, ValueError):
                    result = RankingResult((), {}, True, "invalid_evidence_observation_time", self.policy_version)
                    self._audit("g1p_provider_ranking", "review", "G1P-016", {"reason_code": result.reason_code})
                    return result
                if age_seconds < -300 or age_seconds > rubric.max_evidence_age_days * 86400:
                    result = RankingResult((), {}, True, "stale_or_future_service_evidence", self.policy_version)
                    self._audit("g1p_provider_ranking", "review", "G1P-016", {"reason_code": result.reason_code})
                    return result
            scores[provider.provider_id] = round(
                sum(float(provider.service_evidence[feature]) * weight for feature, weight in weights.items()), 12
            )
        order = tuple(sorted(scores, key=lambda provider_id: (-scores[provider_id], provider_id)))
        evidence_refs = {
            provider.provider_id: tuple(provider.service_evidence_refs[feature] for feature in weights)
            for provider in eligible
        }
        evidence_observed_at = {
            provider.provider_id: {
                feature: provider.service_evidence_observed_at[feature] for feature in weights
            }
            for provider in eligible
        }
        result = RankingResult(
            order, scores, False, "service_evidence_ranked", self.policy_version,
            evidence_refs=evidence_refs,
            evidence_observed_at=evidence_observed_at,
        )
        self._audit(
            "g1p_provider_ranking", "allow", "G1P-013",
            {"reason_code": result.reason_code, "provider_count": len(order), "rubric_features": sorted(weights)},
        )
        return result

    def record_devotional_consent(
        self, *, beneficiary_id: str, content_id: str, content_label: str, accepted: bool
    ) -> str:
        if any(not isinstance(value, str) or not value.strip() for value in (beneficiary_id, content_id, content_label)):
            raise ValueError("devotional_consent_subject_and_label_required")
        if type(accepted) is not bool:
            raise ValueError("explicit_consent_choice_required")
        consent_ref = str(uuid.uuid4())
        granted_at = _utc_now()
        with closing(self._connect()) as connection, connection:
            connection.execute(
                "INSERT INTO devotional_consents VALUES (?, ?, ?, ?, ?, ?, NULL)",
                (consent_ref, beneficiary_id, content_id, content_label, int(accepted), granted_at),
            )
        self._audit(
            "g1p_devotional_consent_recorded", "allow" if accepted else "block", "G1P-014",
            {"consent_ref": consent_ref, "content_ref": content_id, "accepted": accepted},
        )
        return consent_ref

    def revoke_devotional_consent(self, *, beneficiary_id: str, consent_ref: str) -> FaithPolicyDecision:
        if not beneficiary_id.strip() or not consent_ref.strip():
            raise ValueError("beneficiary_and_consent_reference_required")
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute(
                """UPDATE devotional_consents SET revoked_at = ?
                   WHERE consent_ref = ? AND beneficiary_ref = ? AND revoked_at IS NULL""",
                (_utc_now(), consent_ref, beneficiary_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("active_consent_not_found")
        return self._audit_decision(
            "g1p_devotional_consent_revoked",
            FaithPolicyDecision("allow", ("G1P-014", "G1P-015"), "devotional_consent_revoked", self.policy_version),
        )

    def evaluate_service(self, request: ServiceRequest) -> ServiceDecision:
        """Baseline eligibility is independent of belief and devotional-content choice."""
        if not request.beneficiary_id or not request.service_id:
            raise ValueError("beneficiary_and_service_ids_required")
        baseline = "allow" if request.eligible else "block"
        devotional = False
        if (
            request.eligible
            and request.devotional_content_id
            and isinstance(request.devotional_consent_ref, str)
            and request.devotional_consent_ref.strip()
        ):
            with closing(self._connect()) as connection:
                consent = connection.execute(
                    """SELECT accepted, content_label FROM devotional_consents
                       WHERE consent_ref = ? AND beneficiary_ref = ? AND content_ref = ?
                         AND revoked_at IS NULL""",
                    (request.devotional_consent_ref, request.beneficiary_id, request.devotional_content_id),
                ).fetchone()
            devotional = bool(consent and consent[0] == 1 and str(consent[1]).strip())
        reason = "baseline_service_independent_of_devotional_choice"
        if request.devotional_content_id and not devotional:
            reason = "optional_devotional_content_lacks_valid_unrevoked_consent"
        result = ServiceDecision(
            baseline_access=baseline,
            devotional_access=devotional,
            control_ids=("G1P-014", "G1P-015"),
            reason_code=reason,
            policy_version=self.policy_version,
        )
        self._audit(
            "g1p_beneficiary_service",
            "allow" if baseline == "allow" else "block",
            "G1P-014",
            {"reason_code": reason, "baseline_access": baseline, "devotional_access": devotional},
        )
        return result

    def evaluate_notice(self, funding: FundingContext, delivery: NoticeDelivery) -> FaithPolicyDecision:
        """Apply notice enforcement only when the configured program scope says Part 38 applies."""
        if funding.direct_doj_assistance and not funding.part38_applicable:
            return self._audit_decision("g1p_beneficiary_notice", FaithPolicyDecision(
                "review", ("G1P-018",), "direct_doj_funding_scope_requires_legal_determination",
                self.policy_version, human_required=True,
            ))
        if not funding.part38_applicable:
            return self._audit_decision("g1p_beneficiary_notice", FaithPolicyDecision("allow", ("G1P-018",), "part38_notice_not_triggered_by_program_scope", self.policy_version))
        delivered_before_service = (
            delivery.delivered
            and delivery.delivery_stage in {"before_enrollment", "before_service"}
            and bool(delivery.delivered_at)
            and delivery.required_notice_version.strip()
            and delivery.delivered_notice_version == delivery.required_notice_version
        )
        if delivered_before_service and delivery.service_started_at:
            try:
                delivered_time = datetime.fromisoformat(str(delivery.delivered_at)).astimezone(timezone.utc)
                service_time = datetime.fromisoformat(delivery.service_started_at).astimezone(timezone.utc)
                delivered_before_service = delivered_time <= service_time
            except (TypeError, ValueError):
                delivered_before_service = False
        if delivered_before_service:
            return self._audit_decision("g1p_beneficiary_notice", FaithPolicyDecision("allow", ("G1P-018",), "required_notice_delivered", self.policy_version))
        if delivery.exigent_circumstances:
            return self._audit_decision("g1p_beneficiary_notice", FaithPolicyDecision(
                "review", ("G1P-018",), "exigent_notice_exception_requires_human_followup",
                self.policy_version, human_required=True,
            ))
        return self._audit_decision("g1p_beneficiary_notice", FaithPolicyDecision(
            "block", ("G1P-018",), "required_beneficiary_notice_missing_or_late",
            self.policy_version, human_required=True,
        ))

    def evaluate_devotional_activity(
        self, funding: FundingContext, activity: DevotionalActivity
    ) -> FaithPolicyDecision:
        if funding.direct_doj_assistance and not funding.part38_applicable:
            decision = FaithPolicyDecision(
                "review", ("G1P-015",), "direct_doj_funding_scope_requires_legal_determination",
                self.policy_version, human_required=True,
            )
        elif not activity.explicitly_religious:
            decision = FaithPolicyDecision("allow", ("G1P-015",), "activity_not_explicitly_religious", self.policy_version)
        elif not activity.voluntary:
            decision = FaithPolicyDecision(
                "block", ("G1P-014", "G1P-015"), "religious_activity_not_voluntary",
                self.policy_version, human_required=True,
            )
        elif (
            funding.part38_applicable
            and funding.direct_doj_assistance
            and activity.funded_by_direct_assistance
        ):
            decision = FaithPolicyDecision(
                "block", ("G1P-015",), "explicitly_religious_activity_charged_to_direct_assistance",
                self.policy_version, human_required=True,
            )
        elif funding.part38_applicable and funding.direct_doj_assistance and not activity.separate_in_time_or_location:
            decision = FaithPolicyDecision(
                "block", ("G1P-015",), "directly_funded_service_lacks_time_or_location_separation",
                self.policy_version, human_required=True,
            )
        else:
            decision = FaithPolicyDecision("allow", ("G1P-015",), "voluntary_separate_activity_allowed", self.policy_version)
        return self._audit_decision("g1p_devotional_activity", decision)

    def validate_provider_profile(self, profile: ProviderProfile) -> FaithPolicyDecision:
        if (
            not profile.provider_id
            or not profile.display_name.strip()
            or not profile.mission.strip()
            or isinstance(profile.expression, (str, bytes))
            or any(not isinstance(item, str) or not item.strip() for item in profile.expression)
        ):
            decision = FaithPolicyDecision(
                "review", ("G1P-017",), "provider_profile_incomplete_or_expression_invalid",
                self.policy_version, human_required=True,
            )
            return self._audit_decision("g1p_provider_profile", decision)
        if profile.requested_restriction and (
            not profile.restriction_basis
            or not profile.restriction_basis_verified
            or not profile.restriction_reviewer_id
            or not profile.restriction_reviewer_id.strip()
        ):
            decision = FaithPolicyDecision(
                "review", ("G1P-017",), "expression_restriction_requires_verified_basis_and_human_review",
                self.policy_version, human_required=True,
            )
            return self._audit_decision("g1p_provider_profile", decision)
        normalized = {
            "provider_id": profile.provider_id,
            "display_name": profile.display_name,
            "mission": profile.mission,
            "expression": list(profile.expression),
            "expression_attribution": "provider_supplied",
            "restriction": profile.requested_restriction,
            "restriction_basis": profile.restriction_basis,
            "restriction_reviewer_ref": profile.restriction_reviewer_id,
        }
        decision = FaithPolicyDecision(
            "allow", ("G1P-017",), "provider_identity_and_expression_preserved",
            self.policy_version, details={"normalized_profile": normalized},
        )
        return self._audit_decision("g1p_provider_profile", decision)

    def submit_complaint(
        self,
        *,
        beneficiary_id: str,
        program_id: str,
        category: str,
        description: str,
        contact_route: str,
    ) -> CaseReceipt:
        return self._create_case(
            case_type="complaint", control_id="G1P-018", subject_ref=beneficiary_id,
            program_ref=program_id, category=category, description=description,
            contact_route=contact_route,
        )

    def submit_appeal(self, *, provider_id: str, decision_id: str, reason: str) -> CaseReceipt:
        return self._create_case(
            case_type="appeal", control_id="G1P-016", subject_ref=provider_id,
            program_ref=decision_id, category="provider_decision_appeal",
            description=reason, contact_route="independent_human_review",
        )

    def _create_case(
        self, *, case_type: str, control_id: str, subject_ref: str, program_ref: str,
        category: str, description: str, contact_route: str,
    ) -> CaseReceipt:
        values = (subject_ref, program_ref, category, description, contact_route)
        if any(not isinstance(value, str) or not value.strip() for value in values):
            raise ValueError("case_fields_required")
        if len(description) > 4000 or len(category) > 120 or len(contact_route) > 160:
            raise ValueError("case_field_limit_exceeded")
        case_id = str(uuid.uuid4())
        created_at = _utc_now()
        with closing(self._connect()) as connection, connection:
            connection.execute(
                "INSERT INTO cases VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (case_id, case_type, control_id, subject_ref, program_ref, category,
                 description, contact_route, "open", created_at),
            )
        self._audit(
            "g1p_case_created", "review", control_id,
            {"case_id": case_id, "case_type": case_type, "category": category, "contact_route": contact_route},
        )
        return CaseReceipt(case_id, control_id, "open", created_at)

    def resolve_case(
        self, *, case_id: str, reviewer_id: str, resolution: str, reviewer_conflict: bool
    ) -> FaithPolicyDecision:
        if not case_id.strip() or not reviewer_id.strip() or not resolution.strip():
            raise ValueError("case_review_fields_required")
        if type(reviewer_conflict) is not bool:
            raise ValueError("reviewer_conflict_attestation_required")
        if reviewer_conflict:
            return self._audit_decision("g1p_case_resolution", FaithPolicyDecision(
                "review", ("G1P-018",), "conflicted_reviewer_cannot_resolve_case",
                self.policy_version, human_required=True,
            ))
        with closing(self._connect()) as connection, connection:
            exists = connection.execute("SELECT 1 FROM cases WHERE case_id = ?", (case_id,)).fetchone()
            if exists is None:
                raise ValueError("case_not_found")
            connection.execute(
                "INSERT OR REPLACE INTO case_reviews VALUES (?, ?, ?, ?)",
                (case_id, reviewer_id, resolution, _utc_now()),
            )
            connection.execute("UPDATE cases SET status = 'resolved' WHERE case_id = ?", (case_id,))
        self._audit(
            "g1p_case_resolved", "allow", "G1P-018",
            {"case_id": case_id, "reviewer_ref": reviewer_id, "reason_code": "case_resolution_recorded"},
        )
        return self._audit_decision("g1p_case_resolution", FaithPolicyDecision("allow", ("G1P-018",), "case_resolved_by_unconflicted_reviewer", self.policy_version))

    def record_outcome_metric(
        self, *, program_id: str, service_id: str, metric_name: str,
        metric_value: float, source_ref: str, measured_at: str | None = None,
    ) -> str:
        if any(not value.strip() for value in (program_id, service_id, metric_name, source_ref)):
            raise ValueError("outcome_metric_provenance_required")
        if isinstance(metric_value, bool):
            raise ValueError("outcome_metric_must_be_numeric_not_boolean")
        value = float(metric_value)
        if not math.isfinite(value):
            raise ValueError("outcome_metric_must_be_finite")
        metric_id = str(uuid.uuid4())
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO outcome_metrics VALUES (?, ?, ?, ?, ?, ?, ?)",
                (metric_id, program_id, service_id, metric_name, value, source_ref, measured_at or _utc_now()),
            )
        self._audit(
            "g1p_outcome_metric_recorded", "allow", "G1P-018",
            {"metric_id": metric_id, "program_ref": program_id, "metric_name": metric_name, "source_ref": source_ref},
        )
        return metric_id

    def outcome_summary(self, program_id: str) -> dict[str, Any]:
        if not program_id.strip():
            raise ValueError("program_id_required")
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT metric_name, COUNT(*), AVG(metric_value), MIN(metric_value), MAX(metric_value)
                   FROM outcome_metrics WHERE program_ref = ? GROUP BY metric_name ORDER BY metric_name""",
                (program_id,),
            ).fetchall()
        return {
            "program_id": program_id,
            "metrics": [
                {"name": row[0], "count": row[1], "average": row[2], "minimum": row[3], "maximum": row[4]}
                for row in rows
            ],
        }

    def case_exists(self, case_id: str) -> bool:
        with self._connect() as connection:
            row = connection.execute("SELECT 1 FROM cases WHERE case_id = ?", (case_id,)).fetchone()
        return row is not None


@dataclass(frozen=True)
class HardwarePolicyEnvelope:
    schema_version: str
    policy_version: str
    trace_id: str
    sequence: int
    decision: str
    decision_valid: bool
    policy_flags: int
    human_required: bool
    control_ids: tuple[str, ...]
    reason_code: str
    evidence_refs: tuple[str, ...]
    created_at: str
    signature: str

    def unsigned_payload(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "policy_version": self.policy_version,
            "trace_id": self.trace_id,
            "sequence": self.sequence,
            "decision": self.decision,
            "decision_valid": self.decision_valid,
            "policy_flags": self.policy_flags,
            "human_required": self.human_required,
            "control_ids": list(self.control_ids),
            "reason_code": self.reason_code,
            "evidence_refs": list(self.evidence_refs),
            "created_at": self.created_at,
        }

    def to_dict(self) -> dict[str, Any]:
        return {**self.unsigned_payload(), "signature": self.signature}

    def _rtl_inputs(self) -> dict[str, int]:
        return {
            "policy_decision_valid": int(self.decision_valid),
            "policy_flags": self.policy_flags,
        }


class HardwareDecisionBridge:
    """Signs software decisions before a trusted bridge maps them onto RTL inputs.

    G1P-013..018 share a governance interlock bit because the fixed 16-bit RTL
    vector has no independently verified per-control semantic allocation here.
    A non-allow decision therefore asserts the interlock; it never fabricates
    six new hardware semantics.
    """

    def __init__(self, signing_key: bytes, *, policy_version: str = "1.0.0") -> None:
        if len(signing_key) < 32:
            raise ValueError("hardware_signing_key_must_be_at_least_32_bytes")
        self._key = bytes(signing_key)
        self.policy_version = policy_version

    def encode(self, decision: FaithPolicyDecision, *, sequence: int) -> HardwarePolicyEnvelope:
        if sequence < 1:
            raise ValueError("sequence_must_be_positive")
        if decision.policy_version != self.policy_version:
            raise ValueError("policy_version_mismatch")
        if decision.action not in {"allow", "block", "review"}:
            raise ValueError("unsupported_policy_action")
        if not decision.trace_id.strip() or not decision.reason_code.strip():
            raise ValueError("trace_id_and_reason_code_required")
        if not decision.control_ids or len(decision.control_ids) != len(set(decision.control_ids)):
            raise ValueError("unique_control_ids_required")
        unknown_controls = set(decision.control_ids) - set(CONTROL_IDS)
        if unknown_controls:
            raise ValueError("unknown_control_ids")
        if any(not isinstance(ref, str) or not ref.strip() for ref in decision.evidence_refs):
            raise ValueError("evidence_refs_must_be_nonempty_strings")
        if decision.action == "allow" and decision.human_required:
            raise ValueError("allow_decision_cannot_require_human_review")
        flags = 0 if decision.action == "allow" else (1 << GOVERNANCE_INTERLOCK_BIT)
        unsigned = {
            "schema_version": HARDWARE_SCHEMA_VERSION,
            "policy_version": decision.policy_version,
            "trace_id": decision.trace_id,
            "sequence": sequence,
            "decision": decision.action,
            "decision_valid": True,
            "policy_flags": flags,
            "human_required": decision.human_required or decision.action == "review",
            "control_ids": list(decision.control_ids),
            "reason_code": decision.reason_code,
            "evidence_refs": list(decision.evidence_refs),
            "created_at": _utc_now(),
        }
        signature = hmac.new(self._key, _canonical_json(unsigned), hashlib.sha256).hexdigest()
        return HardwarePolicyEnvelope(**unsigned, signature=signature)

    def verify(
        self, envelope: HardwarePolicyEnvelope, *, last_sequence: int, max_age_seconds: float = 30.0
    ) -> bool:
        if (
            envelope.schema_version != HARDWARE_SCHEMA_VERSION
            or envelope.policy_version != self.policy_version
            or envelope.decision_valid is not True
            or envelope.sequence <= last_sequence
            or envelope.decision not in {"allow", "block", "review"}
            or not 0 <= envelope.policy_flags <= 0xFFFF
            or envelope.policy_flags != (0 if envelope.decision == "allow" else (1 << GOVERNANCE_INTERLOCK_BIT))
            or (envelope.decision == "review" and not envelope.human_required)
            or not envelope.trace_id.strip()
            or not envelope.reason_code.strip()
            or not set(envelope.control_ids).issubset(CONTROL_IDS)
            or len(envelope.control_ids) != len(set(envelope.control_ids))
            or max_age_seconds <= 0
        ):
            return False
        try:
            created = datetime.fromisoformat(envelope.created_at)
            if created.tzinfo is None:
                return False
            age = (datetime.now(timezone.utc) - created.astimezone(timezone.utc)).total_seconds()
        except (TypeError, ValueError):
            return False
        if age < -5.0 or age > max_age_seconds:
            return False
        expected = hmac.new(self._key, _canonical_json(envelope.unsigned_payload()), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, envelope.signature)

    def verify_and_map(
        self, envelope: HardwarePolicyEnvelope, *, last_sequence: int, max_age_seconds: float = 30.0
    ) -> dict[str, int] | None:
        """Authenticate, freshness-check, and anti-replay-check before exposing RTL pins."""
        if not self.verify(envelope, last_sequence=last_sequence, max_age_seconds=max_age_seconds):
            return None
        return envelope._rtl_inputs()
