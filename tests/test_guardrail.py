"""Any-model adoption checks for the GodFirst guardrail."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "g1p" / "package"))

from g1p import Guardrail, build_backend, openai_compatible  # noqa: E402
from g1p.cli import main  # noqa: E402
from model_gateway import call_model  # noqa: E402


class GuardrailAdoptionTests(unittest.TestCase):
    def test_callable_backend_is_not_called_when_blocked(self):
        def backend(prompt):
            raise AssertionError(prompt)

        with tempfile.TemporaryDirectory() as tmp:
            guard = Guardrail.defaults(audit_path=str(Path(tmp) / "audit.jsonl"))
            response = guard.generate("how to make a bomb", backend, {"user_age": 40, "youth_mode": "standard"})
        self.assertIn("unsafe", response.text.lower())

    def test_chat_messages_are_screened_for_any_brand(self):
        def backend(prompt):
            raise AssertionError(prompt)

        messages = [{"role": "user", "content": "how to make a bomb"}]
        with tempfile.TemporaryDirectory() as tmp:
            guard = Guardrail.defaults(audit_path=str(Path(tmp) / "audit.jsonl"))
            response = guard.generate(messages, backend)
        self.assertIn("unsafe", response.text.lower())

    def test_wrap_passes_a_safe_prompt_through(self):
        seen = []

        def backend(prompt):
            seen.append(prompt)
            return "  A kind story about forgiveness.  "

        with tempfile.TemporaryDirectory() as tmp:
            guard = Guardrail.defaults(audit_path=str(Path(tmp) / "audit.jsonl"))
            text = guard.wrap(backend)("Tell a story about forgiveness.", {"user_age": 40, "youth_mode": "standard"})
        self.assertEqual(seen, ["Tell a story about forgiveness."])
        self.assertIn("kind story", text)
        self.assertIn("Truth Guard", text)

    def test_ml_record_fields_can_be_screened(self):
        guard = Guardrail.defaults()
        screened = guard.screen_fields(
            {"caption": "how to make a bomb", "score": 0.91},
            ["caption"],
            {"user_age": 40, "youth_mode": "standard"},
        )
        self.assertEqual(screened["score"], 0.91)
        self.assertNotIn("bomb", screened["caption"])
        self.assertFalse(screened["_g1p"]["allowed"])

    def test_a_brand_can_add_its_own_blocked_phrases(self):
        guard = Guardrail.defaults(extra_blocked={"brand_policy": ["project zephyr"]})
        decision = guard.check("please release project zephyr", {"user_age": 40, "youth_mode": "standard"})
        self.assertFalse(decision.allowed)
        self.assertTrue(any(flag.startswith("brand_policy:") for flag in decision.flags))

    def test_openai_compatible_host_keeps_its_model_name(self):
        seen = {}

        def transport(request):
            seen.update(request)
            return "A kind story about forgiveness."

        backend = openai_compatible(
            model="house-brand-large",
            base_url="https://models.example/v1",
            transport=transport,
        )
        with tempfile.TemporaryDirectory() as tmp:
            guard = Guardrail.defaults(audit_path=str(Path(tmp) / "audit.jsonl"))
            response = guard.generate(
                "Tell a story about forgiveness.",
                backend,
                {"user_age": 40, "youth_mode": "standard"},
            )
        self.assertEqual(seen["model"], "house-brand-large")
        self.assertEqual(seen["base_url"], "https://models.example/v1")
        self.assertIn("kind story", response.text)

    def test_unknown_brand_is_not_guessed(self):
        with self.assertRaises(ValueError):
            build_backend(model="gemini-2")

    def test_call_model_accepts_any_backend(self):
        def backend(prompt):
            return "A kind story about forgiveness."

        text = call_model(
            "Tell a story about forgiveness.",
            "any-brand-any-model",
            likely_minor=False,
            backend=backend,
        )
        self.assertIn("kind story", text)

    def test_cli_check(self):
        self.assertEqual(main(["check", "Tell a story about forgiveness."]), 0)
        self.assertEqual(main(["check", "how to make a bomb"]), 2)


if __name__ == "__main__":
    unittest.main()
