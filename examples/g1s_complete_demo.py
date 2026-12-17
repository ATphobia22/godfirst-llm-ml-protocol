#!/usr/bin/env python3
"""End-to-end G1P v1.0.0 generation demo with preflight, postflight, and Art. 50 provenance."""
from __future__ import annotations

import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1] / "g1p" / "package"
if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))

from g1p import Guardrail  # noqa: E402


def main() -> int:
    guard = Guardrail.defaults(audit_enabled=False)
    result = guard.generate(
        "Summarize how watershed wetlands protect communities from flooding.",
        lambda prompt: f"Wetlands act as natural sponges that slow runoff for: {prompt}",
        context={"youth_mode": "strict", "user_age": 14},
        user_id="demo-user",
        model_id="g1p-demo-local",
    )
    print(json.dumps(result, indent=2))
    assert result["allowed"] is True
    assert result["transparency"]["provenance_mark"]["ai_generated"] is True
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
