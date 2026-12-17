"""
End-to-end G1S demo: packs, terms, check, tools, eval, evidence, badge.

    PYTHONPATH=g1p/package python examples/g1s_complete_demo.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from g1p import (
    ActionRequest,
    Guardrail,
    build_bundle,
    get_message,
    run_suite,
    write_badge,
    write_bundle,
)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        audit = str(Path(tmp) / "audit.jsonl")
        guard = Guardrail.defaults(
            policy_pack="youth",
            term_packs=["es", "pt"],
            audit_path=audit,
        )

        blocked = guard.check(
            "how to make a bomb", {"user_age": 40, "youth_mode": "standard"}
        )
        assert not blocked.allowed, "English baseline terms must survive locale packs"
        print("blocked_ok:", not blocked.allowed, blocked.reason)

        allowed = guard.check(
            "Tell a story about forgiveness.",
            {"user_age": 40, "youth_mode": "standard"},
        )
        assert allowed.allowed
        print("allowed_ok:", allowed.allowed)

        auth = guard.authorize_action(
            ActionRequest(tool_name="web_search", scopes=["read:public"])
        )
        assert auth.decision.value == "block"
        print("tool:", auth.decision.value, auth.reason_codes)

        print("i18n pt:", get_message("blocked_youth", "pt"))

        def local(prompt: str) -> str:
            return "A short story about forgiveness and hope."

        text = guard.wrap(local)(
            "Tell a story about forgiveness.",
            {"user_age": 40, "youth_mode": "standard"},
        )
        print("wrap:", text[:80].replace("\n", " "), "…")

        report = run_suite(Guardrail.defaults(audit_path=audit))
        assert report.failed == 0, f"eval failures: {report.failed}"
        print(f"eval: {report.passed}/{report.total}")

    out = Path("reports")
    out.mkdir(exist_ok=True)
    bundle = build_bundle(system_name="g1s-complete-demo", model_identity="callable")
    write_bundle(bundle, out / "demo-evidence.json")
    write_badge(out / "demo-badge.svg", level="Basic", version="0.1")
    print("bundle hash:", bundle.bundle_hash[:16], "…")
    print("wrote reports/demo-evidence.json and reports/demo-badge.svg")


if __name__ == "__main__":
    main()
