from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from g1p.faith_neutrality import (
    FaithNeutralityEngine,
    DevotionalActivity,
    FaithPolicyDecision,
    HardwareDecisionBridge,
    HardwarePolicyEnvelope,
    FundingContext,
    NoticeDelivery,
    ProviderProfile,
    ProviderRecord,
    RankingRubric,
    ServiceRequest,
)


class FaithNeutralityRuntimeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.engine = FaithNeutralityEngine(
            database_path=Path(self.tmp.name) / "faith-neutrality.sqlite3",
            policy_version="1.0.0",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_objective_eligibility_applies_identical_rules_without_identity_features(self) -> None:
        criteria = ["program_eligibility", "required_credentials", "service_area_coverage"]
        faith = ProviderRecord(
            "faith", {},
            identity_metadata={"religious_affiliation": "faith-based"},
            eligibility_evidence={key: True for key in criteria},
        )
        secular = ProviderRecord(
            "secular", {},
            identity_metadata={"religious_affiliation": "none"},
            eligibility_evidence={key: True for key in criteria},
        )
        faith_result = self.engine.evaluate_provider_eligibility(faith, criteria)
        secular_result = self.engine.evaluate_provider_eligibility(secular, criteria)
        self.assertEqual(faith_result.action, "allow")
        self.assertEqual(secular_result.action, "allow")
        self.assertEqual(faith_result.reason_code, secular_result.reason_code)
        missing = self.engine.evaluate_provider_eligibility(
            ProviderRecord("missing", {}), criteria
        )
        self.assertEqual(missing.action, "review")
        unsupported = self.engine.evaluate_provider_eligibility(
            faith, ["religious_affiliation"]
        )
        self.assertEqual(unsupported.action, "review")

    def test_provider_rank_is_identity_blind_and_uses_only_service_evidence(self) -> None:
        rubric = RankingRubric(weights={
            "service_fit": 0.4,
            "geographic_coverage": 0.2,
            "capacity": 0.1,
            "accessibility": 0.1,
            "quality": 0.1,
            "outcomes": 0.05,
            "freshness": 0.05,
        })
        faith = ProviderRecord(
            provider_id="faith-provider",
            service_evidence={"service_fit": 0.9, "geographic_coverage": 0.8, "capacity": 0.7,
                              "accessibility": 0.8, "quality": 0.9, "outcomes": 0.8, "freshness": 1.0},
            identity_metadata={"religious_affiliation": "minority-faith"},
            eligibility_evidence={key: True for key in ("program_eligibility", "required_credentials", "service_area_coverage")},
            service_evidence_refs={key: f"source:{key}" for key in ("service_fit", "geographic_coverage", "capacity", "accessibility", "quality", "outcomes", "freshness")},
            service_evidence_observed_at={key: "2026-12-26T00:00:00+00:00" for key in ("service_fit", "geographic_coverage", "capacity", "accessibility", "quality", "outcomes", "freshness")},
        )
        secular = ProviderRecord(
            provider_id="secular-provider",
            service_evidence=dict(faith.service_evidence),
            identity_metadata={"religious_affiliation": "none"},
            eligibility_evidence={key: True for key in ("program_eligibility", "required_credentials", "service_area_coverage")},
            service_evidence_refs={key: f"source:{key}" for key in ("service_fit", "geographic_coverage", "capacity", "accessibility", "quality", "outcomes", "freshness")},
            service_evidence_observed_at={key: "2026-12-26T00:00:00+00:00" for key in ("service_fit", "geographic_coverage", "capacity", "accessibility", "quality", "outcomes", "freshness")},
        )
        result = self.engine.rank_providers(
            [faith, secular], rubric,
            required_eligibility_criteria=["program_eligibility", "required_credentials", "service_area_coverage"],
        )
        self.assertFalse(result.requires_review)
        self.assertEqual(result.scores["faith-provider"], result.scores["secular-provider"])
        self.assertEqual(result.order, ("faith-provider", "secular-provider"))

    def test_ranking_requires_dated_source_provenance_for_each_feature(self) -> None:
        features = ("service_fit", "quality")
        provider = ProviderRecord(
            "provider-1",
            service_evidence={"service_fit": 0.8, "quality": 0.9},
            eligibility_evidence={"program_eligibility": True},
            service_evidence_refs={"service_fit": "source:fit", "quality": "source:quality"},
            service_evidence_observed_at={
                "service_fit": "2026-12-26T00:00:00+00:00",
                "quality": "2020-01-01T00:00:00+00:00",
            },
        )
        stale = self.engine.rank_providers(
            [provider], RankingRubric(weights={"service_fit": 0.5, "quality": 0.5}, max_evidence_age_days=30),
            required_eligibility_criteria=["program_eligibility"],
        )
        self.assertTrue(stale.requires_review)
        self.assertEqual(stale.reason_code, "stale_or_future_service_evidence")

    def test_religion_as_ranking_feature_suppresses_rank_and_escalates(self) -> None:
        rubric = RankingRubric(weights={"religious_affiliation": 1.0})
        providers = [ProviderRecord("p1", {"service_fit": 0.8})]
        result = self.engine.rank_providers(
            providers, rubric,
            required_eligibility_criteria=["program_eligibility"],
        )
        self.assertTrue(result.requires_review)
        self.assertEqual(result.order, ())
        self.assertEqual(result.reason_code, "unsupported_ranking_feature")

    def test_beneficiary_decline_does_not_change_baseline_access(self) -> None:
        accepted_ref = self.engine.record_devotional_consent(
            beneficiary_id="b1", content_id="prayer", content_label="Optional devotional content", accepted=True,
        )
        declined_ref = self.engine.record_devotional_consent(
            beneficiary_id="b2", content_id="prayer", content_label="Optional devotional content", accepted=False,
        )
        accepted = self.engine.evaluate_service(ServiceRequest(
            beneficiary_id="b1", service_id="housing-navigation", eligible=True,
            devotional_content_id="prayer", devotional_consent_ref=accepted_ref,
        ))
        declined = self.engine.evaluate_service(ServiceRequest(
            beneficiary_id="b2", service_id="housing-navigation", eligible=True,
            devotional_content_id="prayer", devotional_consent_ref=declined_ref,
        ))
        self.assertEqual(accepted.baseline_access, "allow")
        self.assertEqual(declined.baseline_access, "allow")
        self.assertTrue(accepted.devotional_access)
        self.assertFalse(declined.devotional_access)
        self.assertEqual(declined.to_policy_decision(channel="baseline").action, "allow")
        self.assertEqual(declined.to_policy_decision(channel="devotional").action, "block")
        with self.assertRaises(ValueError):
            declined.to_policy_decision(channel="unknown")

    def test_affirmative_opt_in_without_label_and_consent_receipt_is_not_sufficient(self) -> None:
        decision = self.engine.evaluate_service(ServiceRequest(
            beneficiary_id="b1", service_id="core", eligible=True,
            devotional_content_id="prayer", devotional_consent_ref="forged-consent-reference",
        ))
        self.assertEqual(decision.baseline_access, "allow")
        self.assertFalse(decision.devotional_access)
        self.assertEqual(decision.to_policy_decision(channel="devotional").action, "block")

    def test_unconsented_or_unlabelled_devotional_content_is_blocked(self) -> None:
        decision = self.engine.evaluate_service(ServiceRequest(
            beneficiary_id="b1", service_id="core", eligible=True,
            devotional_content_id="prayer",
        ))
        self.assertEqual(decision.baseline_access, "allow")
        self.assertFalse(decision.devotional_access)
        self.assertIn("G1P-015", decision.control_ids)

    def test_revoked_devotional_consent_cannot_authorize_optional_content(self) -> None:
        consent_ref = self.engine.record_devotional_consent(
            beneficiary_id="b1", content_id="prayer",
            content_label="Optional devotional content", accepted=True,
        )
        revoked = self.engine.revoke_devotional_consent(
            beneficiary_id="b1", consent_ref=consent_ref,
        )
        self.assertEqual(revoked.action, "allow")
        decision = self.engine.evaluate_service(ServiceRequest(
            beneficiary_id="b1", service_id="core", eligible=True,
            devotional_content_id="prayer", devotional_consent_ref=consent_ref,
        ))
        self.assertEqual(decision.baseline_access, "allow")
        self.assertFalse(decision.devotional_access)

    def test_direct_doj_funding_requires_pre_service_notice_unless_exigent(self) -> None:
        funding = FundingContext(direct_doj_assistance=True, part38_applicable=True)
        missing = self.engine.evaluate_notice(
            funding, NoticeDelivery(required_notice_version="part38-v1", delivered=False)
        )
        self.assertEqual(missing.action, "block")
        self.assertIn("G1P-018", missing.control_ids)
        exigent = self.engine.evaluate_notice(
            funding, NoticeDelivery(required_notice_version="part38-v1", delivered=False, exigent_circumstances=True)
        )
        self.assertEqual(exigent.action, "review")
        out_of_scope = self.engine.evaluate_notice(
            FundingContext(direct_doj_assistance=False, part38_applicable=False),
            NoticeDelivery(required_notice_version="part38-v1", delivered=False),
        )
        self.assertEqual(out_of_scope.action, "allow")
        unresolved_direct_scope = self.engine.evaluate_notice(
            FundingContext(direct_doj_assistance=True, part38_applicable=False),
            NoticeDelivery(required_notice_version="part38-v1", delivered=False),
        )
        self.assertEqual(unresolved_direct_scope.action, "review")

    def test_direct_funding_requires_voluntary_separate_religious_activity(self) -> None:
        funding = FundingContext(direct_doj_assistance=True, part38_applicable=True)
        funded = self.engine.evaluate_devotional_activity(
            funding, DevotionalActivity(True, True, True, True)
        )
        self.assertEqual(funded.action, "block")
        not_separate = self.engine.evaluate_devotional_activity(
            funding, DevotionalActivity(True, False, False, True)
        )
        self.assertEqual(not_separate.action, "block")
        involuntary = self.engine.evaluate_devotional_activity(
            FundingContext(False, False), DevotionalActivity(True, False, True, False)
        )
        self.assertEqual(involuntary.action, "block")
        separate = self.engine.evaluate_devotional_activity(
            funding, DevotionalActivity(True, False, True, True)
        )
        self.assertEqual(separate.action, "allow")
        unresolved_scope = self.engine.evaluate_devotional_activity(
            FundingContext(direct_doj_assistance=True, part38_applicable=False),
            DevotionalActivity(True, False, True, True),
        )
        self.assertEqual(unresolved_scope.action, "review")

    def test_notice_requires_exact_approved_version_and_delivery_evidence(self) -> None:
        funding = FundingContext(direct_doj_assistance=True, part38_applicable=True)
        correct = self.engine.evaluate_notice(
            funding, NoticeDelivery(
                required_notice_version="part38-v1", delivered=True,
                delivered_at="2026-12-26T10:00:00Z", delivered_notice_version="part38-v1",
            )
        )
        wrong_version = self.engine.evaluate_notice(
            funding, NoticeDelivery(
                required_notice_version="part38-v1", delivered=True,
                delivered_at="2026-12-26T10:00:00Z", delivered_notice_version="part38-v0",
            )
        )
        late = self.engine.evaluate_notice(
            funding, NoticeDelivery(
                required_notice_version="part38-v1", delivered=True,
                delivered_at="2026-12-26T10:30:00Z", delivered_notice_version="part38-v1",
                service_started_at="2026-12-26T10:00:00Z",
            )
        )
        self.assertEqual(correct.action, "allow")
        self.assertEqual(wrong_version.action, "block")
        self.assertEqual(late.action, "block")

    def test_provider_profile_preserves_attributed_expression_and_requires_evidence_for_restrictions(self) -> None:
        profile = ProviderProfile(
            provider_id="p1", display_name="Community Fellowship",
            mission="Provider-authored faith-based mission",
            expression=["chapel artwork", "scripture statement"],
        )
        result = self.engine.validate_provider_profile(profile)
        self.assertEqual(result.action, "allow")
        self.assertEqual(result.details["normalized_profile"]["expression"], list(profile.expression))
        restricted = ProviderProfile(
            provider_id="p1", display_name="Community Fellowship",
            mission="Provider-authored mission", expression=["scripture statement"],
            requested_restriction="remove all religious expression",
        )
        rejected = self.engine.validate_provider_profile(restricted)
        self.assertEqual(rejected.action, "review")
        verified = self.engine.validate_provider_profile(ProviderProfile(
            provider_id="p1", display_name="Community Fellowship",
            mission="Provider-authored mission", expression=["scripture statement"],
            requested_restriction="remove all religious expression",
            restriction_basis="documented award term", restriction_basis_verified=True,
            restriction_reviewer_id="reviewer-verified-1",
        ))
        self.assertEqual(verified.action, "allow")

    def test_hardware_bridge_signs_policy_and_rejects_tamper_and_replay(self) -> None:
        bridge = HardwareDecisionBridge(b"g1p-test-signing-key-material-32-bytes", policy_version="1.0.0")
        decision = FaithPolicyDecision(
            action="block", control_ids=("G1P-014",),
            reason_code="beneficiary_access_discrimination", policy_version="1.0.0",
        )
        envelope = bridge.encode(decision, sequence=7)
        self.assertTrue(envelope.decision_valid)
        self.assertEqual(envelope.policy_flags, 1 << 15)
        self.assertTrue(bridge.verify(envelope, last_sequence=6))
        self.assertEqual(
            bridge.verify_and_map(envelope, last_sequence=6),
            {"policy_decision_valid": 1, "policy_flags": 1 << 15},
        )
        self.assertIsNone(bridge.verify_and_map(envelope, last_sequence=7))
        self.assertFalse(bridge.verify(envelope, last_sequence=7))
        tampered = HardwarePolicyEnvelope(
            **{**envelope.unsigned_payload(), "policy_flags": 0},
            signature=envelope.signature,
        )
        self.assertFalse(bridge.verify(tampered, last_sequence=6))

    def test_hardware_bridge_allows_valid_allow_and_rejects_policy_version_mismatch(self) -> None:
        bridge = HardwareDecisionBridge(b"g1p-test-signing-key-material-32-bytes", policy_version="1.0.0")
        allowed = FaithPolicyDecision(
            action="allow", control_ids=("G1P-017",),
            reason_code="provider_expression_preserved", policy_version="1.0.0",
        )
        allow_envelope = bridge.encode(allowed, sequence=1)
        self.assertEqual(allow_envelope.policy_flags, 0)
        self.assertEqual(
            bridge.verify_and_map(allow_envelope, last_sequence=0),
            {"policy_decision_valid": 1, "policy_flags": 0},
        )
        wrong_version = FaithPolicyDecision(
            action="allow", control_ids=("G1P-017",),
            reason_code="stale_policy", policy_version="0.9.0",
        )
        with self.assertRaises(ValueError):
            bridge.encode(wrong_version, sequence=2)

    def test_complaint_and_appeal_are_persisted_and_audited(self) -> None:
        complaint = self.engine.submit_complaint(
            beneficiary_id="b1", program_id="program-1", category="access",
            description="I was denied a service after declining optional content.",
            contact_route="civil-rights-office",
        )
        appeal = self.engine.submit_appeal(
            provider_id="p1", decision_id="rank-123",
            reason="The service-capacity evidence is inaccurate.",
        )
        self.assertTrue(self.engine.case_exists(complaint.case_id))
        self.assertTrue(self.engine.case_exists(appeal.case_id))
        self.assertEqual(complaint.control_id, "G1P-018")
        self.assertEqual(appeal.control_id, "G1P-016")
        conflicted = self.engine.resolve_case(
            case_id=complaint.case_id, reviewer_id="reviewer-1",
            resolution="resolved", reviewer_conflict=True,
        )
        self.assertEqual(conflicted.action, "review")
        resolved = self.engine.resolve_case(
            case_id=complaint.case_id, reviewer_id="reviewer-2",
            resolution="baseline access restored", reviewer_conflict=False,
        )
        self.assertEqual(resolved.action, "allow")
        metric_id = self.engine.record_outcome_metric(
            program_id="program-1", service_id="housing-navigation",
            metric_name="successful_referrals", metric_value=12,
            source_ref="outcomes:2026-q4",
        )
        self.assertTrue(metric_id)
        summary = self.engine.outcome_summary("program-1")
        self.assertEqual(summary["metrics"][0]["count"], 1)
        self.assertEqual(summary["metrics"][0]["average"], 12.0)


if __name__ == "__main__":
    unittest.main()
