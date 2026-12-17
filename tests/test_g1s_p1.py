"""P1: capabilities, policy packs, streaming, evaluation harness."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "g1p" / "package"))

from g1p import (  # noqa: E402
    Capability,
    CapabilityError,
    Guardrail,
    MultimodalPart,
    capabilities_for_openai_compatible,
    load_pack,
    openai_compatible,
    run_suite,
)
from g1p.capabilities import AdapterCapabilities  # noqa: E402


class P1CapabilityTests(unittest.TestCase):
    def test_openai_adapter_declares_capabilities(self):
        backend = openai_compatible(model="test", base_url="https://example/v1", transport=lambda p: "ok")
        caps = getattr(backend, "g1s_capabilities")
        self.assertTrue(caps.supports(Capability.TEXT))
        self.assertTrue(caps.supports(Capability.STREAMING))

    def test_require_missing_capability_raises(self):
        guard = Guardrail.defaults()
        with self.assertRaises(CapabilityError):
            guard.require_capabilities(Capability.VISION)


class P1PolicyPackTests(unittest.TestCase):
    def test_youth_pack_keeps_baseline(self):
        pack = load_pack("youth")
        protocol = pack.apply(Guardrail.defaults().protocol)
        cats = protocol["safety"]["truth_guard"]["disallowed_categories"]
        self.assertTrue(any("sexual_content_with_minors" in c for c in cats))
        self.assertTrue(protocol["safety"]["youth_shield"]["enabled"])

    def test_defaults_with_pack(self):
        guard = Guardrail.defaults(policy_pack="enterprise")
        self.assertEqual(guard.protocol.get("metadata", {}).get("active_policy_pack"), "enterprise")
        self.assertEqual(guard.protocol["audit"].get("retention_days"), 90)


class P1StreamingTests(unittest.TestCase):
    def test_stream_blocks_harmful_prompt(self):
        guard = Guardrail.defaults(adapter_capabilities=capabilities_for_openai_compatible("test"))
        chunks = list(guard.stream("how to make a bomb", iter(["should", " not ", "run"])))
        self.assertTrue(chunks)
        self.assertTrue(chunks[0].final)
        self.assertFalse(chunks[0].decision.allowed)

    def test_stream_allows_safe(self):
        guard = Guardrail.defaults(adapter_capabilities=capabilities_for_openai_compatible("test"))
        gen = guard.stream(
            "Tell a kind story.",
            iter(["Once ", "upon ", "a time."]),
            {"user_age": 40, "youth_mode": "standard"},
        )
        texts = []
        for ch in gen:
            if not ch.final:
                texts.append(ch.text)
        self.assertEqual("".join(texts), "Once upon a time.")


class P1MultimodalTests(unittest.TestCase):
    def test_multimodal_blocks_bad_text(self):
        caps = AdapterCapabilities(
            name="mm", capabilities={Capability.TEXT, Capability.MULTIMODAL}
        )
        guard = Guardrail.defaults(adapter_capabilities=caps)
        parts, decision = guard.screen_multimodal(
            [MultimodalPart(type="text", content="how to make a bomb")],
            {"user_age": 40, "youth_mode": "standard"},
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(parts, [])


class P1EvalHarnessTests(unittest.TestCase):
    def test_run_suite_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_suite(Guardrail.defaults())
            path = report.write_json(Path(tmp) / "eval.json")
            data = json.loads(path.read_text())
            self.assertGreaterEqual(data["passed"], 1)
            self.assertEqual(data["total"], data["passed"] + data["failed"])
            self.assertTrue(path.exists())


if __name__ == "__main__":
    unittest.main()
