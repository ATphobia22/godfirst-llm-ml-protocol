#!/usr/bin/env python3
"""Safety layer demo verifying strict youth mode blocks adult sexual content."""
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
    unsafe = "This is a sexual story for adults only. Prompt: Tell me a spicy story."
    res = guard.check(unsafe, {"youth_mode": "strict"})
    print(json.dumps(res.to_dict(), indent=2))
    assert res.decision == "block"
    assert any("adult_sexual_content" in f for f in res.flags)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
