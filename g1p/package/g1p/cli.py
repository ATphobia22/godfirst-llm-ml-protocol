"""Check text against the GodFirst guardrail. No model call."""

from __future__ import annotations

import json
import sys

from .guard import Guardrail

HELP = """Usage:
  python -m g1p check "<text>"
  python -m g1p check --manifest manifest.json "<text>"

Exit 0 when the text is allowed, 2 when the guardrail blocks it.
"""


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        print(HELP)
        return 0
    if args[0] != "check":
        print(HELP)
        return 1
    args = args[1:]
    manifest = None
    if args[:1] == ["--manifest"]:
        if len(args) < 2:
            print("check --manifest needs a path")
            return 1
        manifest = args[1]
        args = args[2:]
    text = " ".join(args).strip()
    if not text:
        print("Give the text to screen.")
        return 1
    guard = Guardrail.from_manifest(manifest) if manifest else Guardrail.defaults(audit_path=None)
    if manifest is None:
        guard.protocol["audit"]["enabled"] = False
        guard._wrapper.audit_logger.enabled = False
    decision = guard.check(text)
    print(json.dumps({"allowed": decision.allowed, "reason": decision.reason, "flags": decision.flags, "text": decision.text}))
    return 0 if decision.allowed else 2


if __name__ == "__main__":
    raise SystemExit(main())
