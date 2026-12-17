"""P4/P5: term packs, mappings, badges."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "g1p" / "package"))

from g1p import Guardrail, badge_svg, write_badge  # noqa: E402
from g1p.terms import load_term_pack, merge_term_packs  # noqa: E402


class TermPackTests(unittest.TestCase):
    def test_es_terms_merge(self):
        protocol = Guardrail.defaults().protocol
        protocol = merge_term_packs(protocol, "es")
        terms = protocol["safety"]["truth_guard"]["category_terms"]
        self.assertTrue(any("bomba" in w for w in terms.get("violence_instructions", [])))
        self.assertIn("es", protocol["metadata"]["term_packs"])

    def test_defaults_with_term_pack(self):
        guard = Guardrail.defaults(term_packs=["fr", "pt"])
        packs = guard.protocol.get("metadata", {}).get("term_packs", [])
        self.assertIn("fr", packs)
        self.assertIn("pt", packs)

    def test_unknown_locale_raises(self):
        with self.assertRaises(ValueError):
            load_term_pack("xx")


class BadgeTests(unittest.TestCase):
    def test_svg_has_title_and_desc(self):
        svg = badge_svg(level="Basic", version="0.1")
        self.assertIn("<title>", svg)
        self.assertIn("<desc>", svg)
        self.assertIn("Basic", svg)
        self.assertIn('role="img"', svg)

    def test_write_badge(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_badge(Path(tmp) / "b.svg", level="Strong")
            self.assertTrue(path.exists())
            self.assertIn("Strong", path.read_text())


class MappingFileTests(unittest.TestCase):
    def test_mapping_json_exists_and_parses(self):
        path = ROOT / "mappings" / "g1s_external_map.json"
        if not path.exists():
            self.skipTest("mapping file not in test tree yet")
        data = json.loads(path.read_text())
        self.assertEqual(data["schema"], "g1s-external-map-v1")
        self.assertIn("nist_ai_rmf", data)


if __name__ == "__main__":
    unittest.main()
