from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from g1p import AuditLogger, generate_badge_svg, verify_chain
from g1p.conformance import build_bundle, verify_bundle
from g1p.loader import load_protocol
from g1p.manifest_schema import validate_manifest
from g1p.normalization import hash_user_id


class TestAuditAndSchema(unittest.TestCase):
    def test_audit_hash_chain_and_tamper_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            logger = AuditLogger(path=path, hash_chain=True, policy_version="1.0.0")
            logger.log_event("check", user_id="alice", decision="allow")
            logger.log_event("check", user_id="bob", decision="block", flags=["test"])
            self.assertTrue(verify_chain(path)["valid"])

            # Tamper with line 1.
            lines = path.read_text(encoding="utf-8").splitlines()
            obj = json.loads(lines[0])
            obj["decision"] = "tampered"
            lines[0] = json.dumps(obj)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(verify_chain(path)["valid"])

    def test_atomic_dsar_delete_preserves_chain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            logger = AuditLogger(path=path, hash_chain=True, policy_version="1.0.0")
            logger.log_event("check", user_id="alice", decision="allow")
            logger.log_event("check", user_id="bob", decision="allow")
            removed = logger.delete_by_user_hash(hash_user_id("alice"))
            self.assertEqual(removed, 1)
            self.assertTrue(verify_chain(path)["valid"])
            self.assertEqual(len(logger.query_by_user_hash(hash_user_id("bob"))), 1)

    def test_manifest_schema_validation_and_yaml_rejection(self) -> None:
        root_manifest = Path(__file__).resolve().parents[1] / "manifest.json"
        data = load_protocol(root_manifest)
        self.assertEqual(validate_manifest(data), [])

        bad = {"version": "", "audit": {"retention_days": -5}}
        self.assertTrue(len(validate_manifest(bad)) >= 2)

        with self.assertRaises(ValueError):
            load_protocol("godfirst_manifest.yaml")

    def test_svg_badge_xss_escaping(self) -> None:
        svg = generate_badge_svg('<script>alert(1)</script>', label='A"B')
        self.assertNotIn("<script>", svg)
        self.assertIn("&lt;script&gt;", svg)
        self.assertIn("&quot;", svg)

    def test_conformance_bundle_roundtrip_and_tamper(self) -> None:
        bundle = build_bundle()
        self.assertTrue(verify_bundle(bundle)["valid"])
        bundle["payload"]["package_version"] = "9.9.9"
        self.assertFalse(verify_bundle(bundle)["valid"])


if __name__ == "__main__":
    unittest.main()
