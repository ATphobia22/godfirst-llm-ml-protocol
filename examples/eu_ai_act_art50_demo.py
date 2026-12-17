#!/usr/bin/env python3
"""EU AI Act Article 50 transparency & provenance marking demo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1] / "g1p" / "package"
if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))

from g1p import Guardrail, verify_transparency_mark  # noqa: E402


def main() -> int:
    guard = Guardrail.defaults(audit_enabled=False)
    content = "Synthetic voice narration describing Ohio River flood gauge levels."
    marked = guard.mark_transparency(content, model_id="voice-synth-v1", synthetic_media=True)
    ok = verify_transparency_mark(content, marked["provenance_mark"])
    tampered = verify_transparency_mark(content + " (edited)", marked["provenance_mark"])
    print(json.dumps({"verified_original": ok, "verified_tampered": tampered, "headers": marked["http_headers"]}, indent=2))
    assert ok is True
    assert tampered is False
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
