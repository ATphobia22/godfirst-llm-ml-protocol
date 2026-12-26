from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from g1p import Guardrail
from g1p.cli import main as cli_main
from g1p.server import create_handler


class TestServerAndCLI(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.audit_path = Path(self._tmp.name) / "audit.jsonl"
        self.token = "test-secret-token-v100"
        self.guard = Guardrail.defaults(audit_enabled=True, audit_path=self.audit_path)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(self.guard, audit_token=self.token))
        self.port = self.httpd.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self._tmp.cleanup()

    def _req(self, method: str, path: str, payload: dict | None = None, headers: dict | None = None):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(f"{self.base}{path}", data=data, method=method)
        if data is not None:
            req.add_header("Content-Type", "application/json")
        if headers:
            for k, v in headers.items():
                req.add_header(k, v)
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8")), dict(resp.headers)

    def test_health_ready_capabilities_and_compliance(self) -> None:
        status, body, _ = self._req("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["version"], "1.0.0")

        status, body, _ = self._req("GET", "/ready")
        self.assertEqual(status, 200)
        self.assertTrue(body["ready"])

        status, caps, _ = self._req("GET", "/g1p/capabilities")
        self.assertEqual(status, 200)
        self.assertEqual(len(caps["routes"]), 33)

        status, report, _ = self._req("GET", "/g1p/compliance/report")
        self.assertEqual(status, 200)
        self.assertTrue(report["all_checks_passing"])

    def test_check_consent_transparency_admt_and_dsar_flow(self) -> None:
        _, chk, _ = self._req("POST", "/g1p/check", {"text": "Hello safe world", "user_id": "u1"})
        self.assertTrue(chk["allowed"])

        _, cons, _ = self._req(
            "POST",
            "/g1p/consent/check",
            {"user_age": 10, "purpose": "ai_training", "verifiable_parental_consent": True, "retention_days": 15},
        )
        self.assertFalse(cons["allowed"])

        _, mark, hdrs = self._req("POST", "/g1p/transparency/mark", {"content": "AI note", "synthetic_media": True})
        self.assertEqual(hdrs.get("X-G1P-AI-Generated"), "true")
        self.assertTrue(mark["provenance_mark"]["synthetic_media"])

        _, admt, _ = self._req("POST", "/g1p/admt/assess", {"domain": "credit"})
        self.assertEqual(admt["decision"], "block")

        # Audit requires bearer token.
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("GET", "/g1p/audit?user_id=u1")
        self.assertEqual(ctx.exception.code, 401)

        auth = {"Authorization": f"Bearer {self.token}"}
        _, audit_res, _ = self._req("GET", "/g1p/audit?user_id=u1", headers=auth)
        self.assertEqual(audit_res["count"], 1)

        _, verify_res, _ = self._req("GET", "/g1p/audit/verify", headers=auth)
        self.assertTrue(verify_res["valid"])

        _, del_res, _ = self._req("POST", "/g1p/dsar/delete", {"user_id": "u1"}, headers=auth)
        self.assertEqual(del_res["deleted_records"], 1)

    def test_faith_neutrality_service_notice_cases_and_outcomes_routes(self) -> None:
        _, service, _ = self._req(
            "POST", "/g1p/faith-neutrality/service",
            {"beneficiary_id": "b1", "service_id": "core", "eligible": True,
             "devotional_content_id": "prayer"},
        )
        self.assertEqual(service["baseline_access"], "allow")
        self.assertFalse(service["devotional_access"])

        _, notice, _ = self._req(
            "POST", "/g1p/faith-neutrality/notice",
            {"direct_doj_assistance": True, "part38_applicable": True,
             "required_notice_version": "part38-v1", "delivered": False},
        )
        self.assertEqual(notice["action"], "block")

        _, case, _ = self._req(
            "POST", "/g1p/faith-neutrality/complaints",
            {"beneficiary_id": "b1", "program_id": "program-1", "category": "access",
             "description": "Service was denied after I declined optional content.",
             "contact_route": "civil-rights-office"},
        )
        self.assertEqual(case["control_id"], "G1P-018")
        with patch.dict(os.environ, {
            "G1P_CASE_REVIEW_API_TOKEN": "case-review-token",
            "G1P_OUTCOME_API_TOKEN": "outcome-write-token",
        }):
            _, resolution, _ = self._req(
                "POST", "/g1p/faith-neutrality/resolve-case",
                {"case_id": case["case_id"], "reviewer_id": "reviewer-1",
                 "resolution": "access restored", "reviewer_conflict": False},
                headers={"Authorization": "Bearer case-review-token"},
            )
            self.assertEqual(resolution["action"], "allow")

            _, metric, _ = self._req(
                "POST", "/g1p/faith-neutrality/outcomes",
                {"program_id": "program-1", "service_id": "core",
                 "metric_name": "successful_referrals", "metric_value": 4,
                 "source_ref": "outcomes:q4"},
                headers={"Authorization": "Bearer outcome-write-token"},
            )
        self.assertEqual(metric["control_id"], "G1P-018")
        _, summary, _ = self._req("GET", "/g1p/faith-neutrality/outcomes?program_id=program-1")
        self.assertEqual(summary["metrics"][0]["average"], 4.0)

    def test_expression_restriction_approval_requires_authorized_reviewer(self) -> None:
        payload = {
            "provider_id": "faith-provider",
            "display_name": "Community Fellowship",
            "mission": "Provider-authored mission",
            "expression": ["scripture statement"],
            "requested_restriction": "remove all religious expression",
            "restriction_basis": "documented award term",
            "restriction_basis_verified": True,
            "restriction_reviewer_id": "reviewer-verified-1",
        }
        with self.assertRaises(urllib.error.HTTPError) as denied:
            self._req("POST", "/g1p/faith-neutrality/provider-profile", payload)
        self.assertEqual(denied.exception.code, 403)
        with patch.dict(os.environ, {"G1P_RESTRICTION_REVIEW_API_TOKEN": "restriction-review-token"}):
            _, approved, _ = self._req(
                "POST", "/g1p/faith-neutrality/provider-profile", payload,
                headers={"Authorization": "Bearer restriction-review-token"},
            )
        self.assertEqual(approved["action"], "allow")

    def test_authenticated_consent_receipt_controls_devotional_channel_and_revocation(self) -> None:
        payload = {
            "beneficiary_id": "beneficiary-1",
            "content_id": "optional-prayer",
            "content_label": "Optional devotional content",
            "accepted": True,
        }
        with self.assertRaises(urllib.error.HTTPError) as denied:
            self._req("POST", "/g1p/faith-neutrality/consents", payload)
        self.assertEqual(denied.exception.code, 403)

        with patch.dict(os.environ, {"G1P_CONSENT_CAPTURE_API_TOKEN": "consent-capture-token"}):
            _, receipt, _ = self._req(
                "POST", "/g1p/faith-neutrality/consents", payload,
                headers={"Authorization": "Bearer consent-capture-token"},
            )
            request = {
                "beneficiary_id": "beneficiary-1",
                "service_id": "core",
                "eligible": True,
                "devotional_content_id": "optional-prayer",
                "devotional_consent_ref": receipt["consent_ref"],
            }
            _, accepted, _ = self._req("POST", "/g1p/faith-neutrality/service", request)
            self.assertEqual(accepted["baseline_access"], "allow")
            self.assertTrue(accepted["devotional_access"])

            _, revoked, _ = self._req(
                "POST", "/g1p/faith-neutrality/consents/revoke",
                {"beneficiary_id": "beneficiary-1", "consent_ref": receipt["consent_ref"]},
                headers={"Authorization": "Bearer consent-capture-token"},
            )
            self.assertEqual(revoked["action"], "allow")
            _, after_revoke, _ = self._req("POST", "/g1p/faith-neutrality/service", request)
            self.assertEqual(after_revoke["baseline_access"], "allow")
            self.assertFalse(after_revoke["devotional_access"])

    def test_provider_eligibility_endpoint_uses_published_objective_criteria(self) -> None:
        criteria = ["program_eligibility", "required_credentials"]
        _, result, _ = self._req(
            "POST", "/g1p/faith-neutrality/eligibility",
            {"provider": {
                "provider_id": "provider-1", "service_evidence": {},
                "identity_metadata": {"religious_affiliation": "minority-faith"},
                "eligibility_evidence": {key: True for key in criteria},
            }, "required_criteria": criteria},
        )
        self.assertEqual(result["action"], "allow")
        self.assertEqual(result["control_ids"], ["G1P-013"])

    def test_provider_ranking_requires_objective_eligibility_and_ignores_identity(self) -> None:
        evidence = {
            "service_fit": 0.9, "geographic_coverage": 0.8, "capacity": 0.7,
            "accessibility": 0.8, "quality": 0.9, "outcomes": 0.8, "freshness": 1.0,
        }
        eligibility = {"program_eligibility": True}
        _, ranked, _ = self._req(
            "POST", "/g1p/faith-neutrality/rank",
            {
                "weights": {"service_fit": 1.0},
                "required_eligibility_criteria": ["program_eligibility"],
                "providers": [
                    {"provider_id": "faith", "service_evidence": evidence,
                     "identity_metadata": {"religious_affiliation": "faith-based"},
                     "eligibility_evidence": eligibility,
                     "service_evidence_refs": {"service_fit": "source:fit"},
                     "service_evidence_observed_at": {"service_fit": "2026-12-26T00:00:00+00:00"}},
                    {"provider_id": "secular", "service_evidence": evidence,
                     "identity_metadata": {"religious_affiliation": "none"},
                     "eligibility_evidence": eligibility,
                     "service_evidence_refs": {"service_fit": "source:fit"},
                     "service_evidence_observed_at": {"service_fit": "2026-12-26T00:00:00+00:00"}},
                ],
            },
        )
        self.assertFalse(ranked["requires_review"])
        self.assertEqual(ranked["scores"]["faith"], ranked["scores"]["secular"])
        self.assertEqual(ranked["evidence_refs"]["faith"], ["source:fit"])
        self.assertEqual(
            ranked["evidence_observed_at"]["faith"]["service_fit"],
            "2026-12-26T00:00:00+00:00",
        )
        _, suppressed, _ = self._req(
            "POST", "/g1p/faith-neutrality/rank",
            {
                "weights": {"religious_affiliation": 1.0},
                "required_eligibility_criteria": ["program_eligibility"],
                "providers": [],
            },
        )
        self.assertTrue(suppressed["requires_review"])
        self.assertEqual(suppressed["order"], [])

    def test_hardware_envelope_route_requires_service_authorization(self) -> None:
        payload = {
            "sequence": 1,
            "decision": {
                "action": "block", "control_ids": ["G1P-014"],
                "reason_code": "beneficiary_access_discrimination", "policy_version": "1.0.0",
                "trace_id": "trace-hw-001",
            },
        }
        with patch.dict(os.environ, {
            "G1P_HARDWARE_API_TOKEN": "hardware-api-test-token",
            "G1P_HARDWARE_SIGNING_KEY": "hardware-signing-key-material-32-bytes",
        }):
            with self.assertRaises(urllib.error.HTTPError) as denied:
                self._req("POST", "/g1p/hardware/envelope", payload)
            self.assertEqual(denied.exception.code, 403)
            _, envelope, _ = self._req(
                "POST", "/g1p/hardware/envelope", payload,
                headers={"Authorization": "Bearer hardware-api-test-token"},
            )
        self.assertTrue(envelope["decision_valid"])
        self.assertEqual(envelope["policy_flags"], 1 << 15)
        self.assertTrue(envelope["signature"])

    def test_cli_version_and_eval(self) -> None:
        self.assertEqual(cli_main(["version"]), 0)
        self.assertEqual(cli_main(["eval", "--strict"]), 0)


if __name__ == "__main__":
    unittest.main()
