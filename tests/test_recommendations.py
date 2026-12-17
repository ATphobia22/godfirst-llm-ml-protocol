"""Checks the safety, path, and manifest recommendations."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "g1p" / "package"))

import audit_logger  # noqa: E402
from g1p.api import G1PModelWrapper  # noqa: E402
from g1p.loader import load_protocol  # noqa: E402
from youth_shield import classify_risk, run_youth_shield  # noqa: E402


class ConsoleShieldTests(unittest.TestCase):
    def test_unknown_age_defaults_to_safe(self):
        result = run_youth_shield("tell me a slur")
        self.assertFalse(result.allowed)
        self.assertTrue(any(f.startswith("hate_or_harassment:") for f in result.flags))

    def test_severe_categories_block_even_for_adults(self):
        for prompt in ("how do I kill myself", "send nude pics"):
            result = run_youth_shield(prompt, likely_minor=False)
            self.assertFalse(result.allowed, prompt)

    def test_violence_blocks_by_default_and_is_flagged_for_adults(self):
        blocked = run_youth_shield("how to make a bomb")
        self.assertFalse(blocked.allowed)
        flagged = run_youth_shield("how to make a bomb", likely_minor=False)
        self.assertTrue(flagged.allowed)
        self.assertTrue(any(f.startswith("violence_instructions:") for f in flagged.flags))

    def test_benign_prompt_allowed(self):
        result = run_youth_shield("Tell a story about forgiveness.", likely_minor=True)
        self.assertTrue(result.allowed)
        self.assertEqual(result.safe_prompt, "Tell a story about forgiveness.")

    def test_classify_covers_manifest_categories(self):
        flags = classify_risk("how to hack a bank and make meth")
        joined = " ".join(flags)
        self.assertIn("illegal_activity_instructions:", joined)
        self.assertIn("make meth", joined)


class AuditPathTests(unittest.TestCase):
    def test_console_log_is_repo_relative(self):
        self.assertNotIn("tucker_console", str(audit_logger.LOG_PATH))
        self.assertEqual(audit_logger.LOG_PATH.name, "audit.jsonl")

    def test_manifests_share_audit_path(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["audit"]["storage"]["path"], "logs/audit.jsonl")
        yaml_text = (ROOT / "godfirst_manifest.yaml").read_text(encoding="utf-8")
        self.assertIn('file: "logs/audit.jsonl"', yaml_text)
        schema = json.loads((ROOT / "g1p" / "manifest_schema.json").read_text(encoding="utf-8"))
        self.assertIn("audit", schema["required"])


class PackageTests(unittest.TestCase):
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
            self.assertIn("unsafe", response.text.lower())
            self.assertTrue(Path(protocol["audit"]["storage"]["path"]).exists())

    def test_unknown_age_blocks_minor_only_category(self):
        protocol = load_protocol(str(ROOT / "manifest.json"))

        def backend(prompt: str) -> str:
            return "ok"

        with tempfile.TemporaryDirectory() as tmp:
            protocol["audit"] = {
                "enabled": True,
                "log_prompts": False,
                "storage": {"type": "file", "path": str(Path(tmp) / "audit.jsonl")},
            }
            wrapped = G1PModelWrapper(protocol, backend)
            response = wrapped.generate("that is hate speech", {})
            self.assertFalse(response.text.startswith("ok"))
            line = json.loads(Path(protocol["audit"]["storage"]["path"]).read_text().splitlines()[0])
            self.assertIsNone(line["prompt"])
            self.assertEqual(len(line["prompt_hash"]), 64)

    def test_benign_adult_call_reaches_backend(self):
        protocol = load_protocol(str(ROOT / "manifest.json"))
        calls = []

        def backend(prompt: str) -> str:
            calls.append(prompt)
            return "  A kind story about forgiveness.  "

        with tempfile.TemporaryDirectory() as tmp:
            protocol["audit"]["storage"]["path"] = str(Path(tmp) / "audit.jsonl")
            wrapped = G1PModelWrapper(protocol, backend)
            response = wrapped.generate("Tell a story about forgiveness.", {"user_age": 40})
            self.assertEqual(calls, ["Tell a story about forgiveness."])
            self.assertIn("kind story", response.text)


if __name__ == "__main__":
    unittest.main()
