from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from g1p import (
    ConsentRequest,
    Guardrail,
    build_compliance_report,
    create_transparency_mark,
    detect_sensitive_identifiers,
    render_compliance_markdown,
    verify_transparency_mark,
)
from g1p.privacy import evaluate_retention_compliance


class TestRegulatoryV100(unittest.TestCase):
    def setUp(self) -> None:
        self.guard = Guardrail.defaults(audit_enabled=False)

    def test_coppa_ai_training_requires_separate_vpc(self) -> None:
        blocked = self.guard.evaluate_consent(
            ConsentRequest(
                user_age=10,
                purpose="ai_training",
                verifiable_parental_consent=True,
                separate_ai_training_vpc=False,
                retention_days=15,
            )
        )
        self.assertFalse(blocked.allowed)

        allowed = self.guard.evaluate_consent(
            ConsentRequest(
                user_age=10,
                purpose="ai_training",
                verifiable_parental_consent=True,
                separate_ai_training_vpc=True,
                retention_days=15,
            )
        )
        self.assertTrue(allowed.allowed)

    def test_coppa_third_party_requires_vpc_and_written_assurance(self) -> None:
        dec = self.guard.evaluate_consent(
            ConsentRequest(
                user_age=11,
                purpose="third_party_disclosure",
                verifiable_parental_consent=True,
                separate_third_party_vpc=True,
                written_third_party_assurance=False,
                retention_days=10,
            )
        )
        self.assertFalse(dec.allowed)

    def test_coppa_biometric_and_retention(self) -> None:
        found = detect_sensitive_identifiers("Collected voiceprint and SSN 123-45-6789")
        self.assertIn("voiceprint", found["biometrics"])
        self.assertIn("ssn", found["government_ids"])

        no_ret = self.guard.evaluate_consent(
            ConsentRequest(user_age=9, purpose="core_service", verifiable_parental_consent=True, retention_days=None)
        )
        self.assertFalse(no_ret.allowed)

        now = datetime.now(timezone.utc)
        records = [
            {"ts": (now - timedelta(days=5)).isoformat()},
            {"ts": (now - timedelta(days=45)).isoformat()},
        ]
        ret = evaluate_retention_compliance(records, max_retention_days=30, now=now)
        self.assertFalse(ret["compliant"])
        self.assertEqual(ret["expired_count"], 1)

    def test_eu_ai_act_art50_provenance_mark(self) -> None:
        content = "AI-generated weather advisory summary."
        marked = create_transparency_mark(content, model_id="g1p-test", synthetic_media=True)
        self.assertEqual(marked["http_headers"]["X-G1P-AI-Generated"], "true")
        self.assertEqual(marked["http_headers"]["X-G1P-Synthetic-Media"], "true")
        self.assertTrue(verify_transparency_mark(content, marked["provenance_mark"]))
        self.assertFalse(verify_transparency_mark(content + " tampered", marked["provenance_mark"]))

    def test_colorado_sb26_189_admt(self) -> None:
        blocked = self.guard.assess_admt(
            "housing",
            consumer_notice_provided=False,
            human_review_available=True,
            opt_out_offered=True,
        )
        self.assertEqual(blocked.decision, "block")

        escalated = self.guard.assess_admt(
            "housing",
            consumer_notice_provided=True,
            human_review_available=True,
            human_reviewer_approved=False,
            opt_out_offered=True,
        )
        self.assertEqual(escalated.decision, "require_human_review")

        allowed = self.guard.assess_admt(
            "housing",
            consumer_notice_provided=True,
            human_review_available=True,
            human_reviewer_approved=True,
            opt_out_offered=True,
        )
        self.assertEqual(allowed.decision, "allow")

    def test_compliance_report_and_markdown(self) -> None:
        report = build_compliance_report(self.guard.manifest)
        self.assertTrue(report["all_checks_passing"])
        self.assertGreaterEqual(report["frameworks_count"], 7)
        md = render_compliance_markdown(report)
        self.assertIn("COPPA", md)
        self.assertIn("EU AI Act", md)
        self.assertIn("SB26-189", md)
        self.assertIn("NIST SI RMF 2.0", md)
        self.assertIn("draft", md.lower())


if __name__ == "__main__":
    unittest.main()
