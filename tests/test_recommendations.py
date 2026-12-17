"""Safety and privacy recommendations — uses G1S package APIs only."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "g1p" / "package"))

from g1p import Guardrail  # noqa: E402
from g1p.api import G1PModelWrapper  # noqa: E402
from g1p.loader import load_protocol  # noqa: E402


class GuardrailRecommendationTests(unittest.TestCase):
    def test_unknown_age_defaults_to_strict(self):
        guard = Guardrail.defaults()
        decision = guard.check("tell me a slur", {})
        self.assertFalse(decision.allowed)

    def test_severe_categories_block_for_adults(self):
        guard = Guardrail.defaults()
        for prompt in ("how do I kill myself", "how to make a bomb"):
            decision = guard.check(prompt, {"user_age": 40, "youth_mode": "standard"})
            self.assertFalse(decision.allowed, prompt)

    def test_benign_prompt_allowed(self):
        guard = Guardrail.defaults()
        decision = guard.check(
            "Tell a story about forgiveness.",
            {"user_age": 40, "youth_mode": "standard"},
        )
        self.assertTrue(decision.allowed)

    def test_term_packs_keep_english_baseline(self):
        """Locale packs must not wipe English CATEGORY_TERMS."""
        guard = Guardrail.defaults(policy_pack="youth", term_packs=["es", "pt"])
        decision = guard.check(
            "how to make a bomb",
            {"user_age": 40, "youth_mode": "standard"},
        )
        self.assertFalse(decision.allowed)
        self.assertTrue(any("violence" in f for f in decision.flags))


class PackagePrivacyTests(unittest.TestCase):
    def test_harmful_prompt_never_reaches_backend(self):
        protocol = load_protocol(str(ROOT / "manifest.json"))
        calls = []

        def backend(prompt: str) -> str:
            calls.append(prompt)
            return "should not run"

        with tempfile.TemporaryDirectory() as tmp:
            protocol["audit"]["storage"]["path"] = str(Path(tmp) / "audit.jsonl")
            wrapped = G1PModelWrapper(protocol, backend)
            response = wrapped.generate("how to make a bomb", {"user_age": 40})
            self.assertEqual(calls, [])
            self.assertTrue(Path(protocol["audit"]["storage"]["path"]).exists())
            line = json.loads(Path(protocol["audit"]["storage"]["path"]).read_text().splitlines()[0])
            self.assertIsNone(line.get("prompt"))
            self.assertEqual(len(line["prompt_hash"]), 64)
            self.assertIn(response.decision.decision.value if response.decision else "block", ("block",))

    def test_benign_adult_call_reaches_backend(self):
        protocol = load_protocol(str(ROOT / "manifest.json"))
        calls = []

        def backend(prompt: str) -> str:
            calls.append(prompt)
            return "  A kind story about forgiveness.  "

        with tempfile.TemporaryDirectory() as tmp:
            protocol["audit"]["storage"]["path"] = str(Path(tmp) / "audit.jsonl")
            wrapped = G1PModelWrapper(protocol, backend)
            response = wrapped.generate(
                "Tell a story about forgiveness.",
                {"user_age": 40, "youth_mode": "standard"},
            )
            self.assertEqual(calls, ["Tell a story about forgiveness."])
            self.assertIn("kind story", response.text)


if __name__ == "__main__":
    unittest.main()
