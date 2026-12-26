from __future__ import annotations

import json
import unittest
from pathlib import Path


class FaithNeutralityCriteriaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        criteria_path = Path(__file__).resolve().parents[1] / "criteria" / "G1P-FAITH-NEUTRALITY.json"
        with criteria_path.open("r", encoding="utf-8") as handle:
            cls.criteria = json.load(handle)

    def test_schema_and_standard_identity_are_versioned(self) -> None:
        self.assertEqual(self.criteria["schema_version"], "1.0.0")
        self.assertEqual(self.criteria["standard"], "G1P-STD-1.0")
        self.assertEqual(self.criteria["status"], "proposed_normative_controls_for_community_review")

    def test_all_six_faith_neutrality_controls_exist_once(self) -> None:
        controls = self.criteria["controls"]
        ids = [control["id"] for control in controls]
        self.assertEqual(ids, [
            "G1P-013",
            "G1P-014",
            "G1P-015",
            "G1P-016",
            "G1P-017",
            "G1P-018",
        ])
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_control_has_requirement_tests_evidence_and_failure_behavior(self) -> None:
        for control in self.criteria["controls"]:
            with self.subTest(control=control["id"]):
                self.assertTrue(control["name"].strip())
                self.assertTrue(control["requirement"].strip())
                self.assertGreaterEqual(len(control["testable_criteria"]), 3)
                self.assertGreaterEqual(len(control["evidence"]), 2)
                self.assertTrue(control["failure_behavior"].strip())

    def test_assessment_requires_scope_and_representative_scenarios(self) -> None:
        assessment = self.criteria["assessment"]
        self.assertIn("system_and_version", assessment["scope_required"])
        self.assertIn("jurisdiction", assessment["scope_required"])
        self.assertIn("assessor_independence", assessment["scope_required"])
        for scenario in (
            "faith_based_provider",
            "nonreligious_provider",
            "minority_faith_provider",
            "provider_without_religious_affiliation",
            "beneficiary_declines_optional_religious_content",
            "beneficiary_reports_a_concern",
        ):
            self.assertIn(scenario, assessment["minimum_test_groups"])

    def test_claim_limit_rejects_unscoped_or_certification_claims(self) -> None:
        claim_limit = self.criteria["assessment"]["claim_limit"].lower()
        self.assertIn("self-assessment", claim_limit)
        self.assertIn("not legal advice", claim_limit)
        self.assertIn("not", claim_limit)
        self.assertIn("certification", claim_limit)


if __name__ == "__main__":
    unittest.main()
