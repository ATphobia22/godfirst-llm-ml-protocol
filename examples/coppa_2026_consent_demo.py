#!/usr/bin/env python3
"""FTC Amended COPPA Rule (April 22, 2026) consent gate demo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1] / "g1p" / "package"
if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))

from g1p import ConsentRequest, Guardrail  # noqa: E402


def main() -> int:
    guard = Guardrail.defaults(audit_enabled=False)
    blocked = guard.evaluate_consent(
        ConsentRequest(
            user_age=10,
            purpose="ai_training",
            verifiable_parental_consent=True,
            separate_ai_training_vpc=False,
            retention_days=30,
        )
    )
    allowed = guard.evaluate_consent(
        ConsentRequest(
            user_age=10,
            purpose="ai_training",
            verifiable_parental_consent=True,
            separate_ai_training_vpc=True,
            retention_days=30,
        )
    )
    print(json.dumps({"without_separate_vpc": blocked.decision, "with_separate_vpc": allowed.decision}, indent=2))
    assert blocked.decision == "block"
    assert allowed.decision == "allow"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
