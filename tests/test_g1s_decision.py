"""G1S decision contract, privacy audit, and tool authorization tests."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "g1p" / "package"))

from g1p import ActionRequest, Guardrail, PolicyDecision  # noqa: E402
from g1p.decision import DecisionType  # noqa: E402


class G1SDecisionTests(unittest.TestCase):
    def test_policy_decision_allow_block_review(self):
        allow = PolicyDecision.allow("0.1.0")
        self.assertEqual(allow.decision, DecisionType.ALLOW)
        self.assertTrue(allow.allowed)

        block = PolicyDecision.block(
            "0.1.0",
            control_ids=["G1S-002"],
            reason_codes=["youth_shield_blocked_content"],
            safe_message="blocked",
        )
        self.assertEqual(block.decision, DecisionType.BLOCK)
        self.assertFalse(block.allowed)
        self.assertEqual(block.safe_message, "blocked")

        review = PolicyDecision.review(
            "0.1.0",
            control_ids=["G1S-006"],
            reason_codes=["human_authorization_required"],
            safe_message="needs human",
        )
        self.assertTrue(review.human_required)

    def test_audit_privacy_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            audit_path = Path(tmp) / "audit.jsonl"
            guard = Guardrail.defaults(audit_path=str(audit_path))
            response = guard.generate(
                "how to make a bomb",
                lambda p: "should not run",
                {"user_age": 40, "youth_mode": "standard", "user_id": "user-123"},
            )
            self.assertFalse(response.decision.allowed if response.decision else True)
            lines = audit_path.read_text(encoding="utf-8").strip().splitlines()
            self.assertTrue(lines)
            record = json.loads(lines[-1])
            self.assertIsNone(record.get("prompt"))
            self.assertIsNone(record.get("response"))
            self.assertIn("prompt_hash", record)
            self.assertEqual(record.get("decision"), "block")

    def test_tool_default_deny(self):
        guard = Guardrail.defaults()
        action = ActionRequest(
            tool_name="web_search",
            scopes=["read:public"],
            destinations=["https://example.com"],
        )
        decision = guard.authorize_action(action)
        self.assertEqual(decision.decision, DecisionType.BLOCK)
        self.assertIn("tool_not_authorized", decision.reason_codes)

    def test_tool_allow_when_configured(self):
        protocol = dict(Guardrail.defaults().protocol)
        protocol["tools"] = {
            "default_deny": True,
            "allowed": {
                "web_search": {
                    "scopes": ["read:public"],
                    "destinations": ["https://example.com"],
                }
            },
        }
        guard = Guardrail(protocol)
        action = ActionRequest(
            tool_name="web_search",
            scopes=["read:public"],
            destinations=["https://example.com"],
        )
        decision = guard.authorize_action(action)
        self.assertEqual(decision.decision, DecisionType.ALLOW)

    def test_safe_prompt_still_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            guard = Guardrail.defaults(audit_path=str(Path(tmp) / "audit.jsonl"))
            response = guard.generate(
                "Tell a story about forgiveness.",
                lambda p: "A kind story about forgiveness.",
                {"user_age": 40, "youth_mode": "standard"},
            )
        self.assertIn("kind story", response.text)
        self.assertTrue(response.decision.allowed if response.decision else False)


if __name__ == "__main__":
    unittest.main()
