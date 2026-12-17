#!/usr/bin/env python3
"""Colorado Revised AI Act (SB26-189, effective Jan 1, 2027) ADMT governance demo."""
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
    missing = guard.assess_admt("lending", consumer_notice_provided=False, human_review_available=True, opt_out_offered=True)
    escalate = guard.assess_admt("lending", consumer_notice_provided=True, human_review_available=True, human_reviewer_approved=False, opt_out_offered=True)
    approved = guard.assess_admt("lending", consumer_notice_provided=True, human_review_available=True, human_reviewer_approved=True, opt_out_offered=True)
    print(json.dumps({"missing_notice": missing.decision, "pending_review": escalate.decision, "human_approved": approved.decision}, indent=2))
    assert missing.decision == "block"
    assert escalate.decision == "require_human_review"
    assert approved.decision == "allow"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
