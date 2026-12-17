"""P2/P3: conformance bundles, registry, i18n."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "g1p" / "package"))

from g1p.conformance import RegistryEntry, build_bundle, load_registry, save_registry, write_bundle  # noqa: E402
from g1p.i18n import available_locales, get_message  # noqa: E402


class ConformanceTests(unittest.TestCase):
    def test_build_and_write_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = build_bundle(system_name="test-system")
            self.assertTrue(bundle.bundle_hash)
            path = write_bundle(bundle, Path(tmp) / "bundle.json")
            data = json.loads(path.read_text())
            self.assertEqual(data["system_name"], "test-system")
            self.assertIn("control_matrix", data)
            self.assertEqual(len(data["control_matrix"]), 12)
            self.assertEqual(data["eval_report"]["failed"], 0)

    def test_registry_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "registry.json"
            entries = [
                RegistryEntry(
                    system_name="demo",
                    package_version="0.3.0",
                    level="Basic",
                    bundle_hash="abc",
                    assessor="self",
                    date="2026-12-17",
                )
            ]
            save_registry(entries, path)
            loaded = load_registry(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].system_name, "demo")


class I18nTests(unittest.TestCase):
    def test_en_and_es_messages(self):
        self.assertIn("children", get_message("blocked_youth", "en").lower())
        self.assertIn("niños", get_message("blocked_youth", "es").lower())
        self.assertIn("en", available_locales())
        self.assertIn("es", available_locales())
        self.assertIn("pt", available_locales())
        self.assertIn("it", available_locales())

    def test_fallback_unknown_locale(self):
        msg = get_message("blocked_harm", "zz")
        self.assertIn("harm", msg.lower())


if __name__ == "__main__":
    unittest.main()
