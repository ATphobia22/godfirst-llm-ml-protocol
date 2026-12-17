"""CLI for generating and verifying G1P conformance evidence bundles."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .bundle import build_bundle, verify_bundle


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="G1P Conformance Bundle CLI")
    parser.add_argument("--output", type=str, default=None, help="Path to write generated bundle JSON")
    parser.add_argument("--verify", type=str, default=None, help="Path to existing bundle JSON to verify")
    args = parser.parse_args(argv)

    if args.verify:
        bundle_path = Path(args.verify)
        if not bundle_path.exists():
            print(json.dumps({"valid": False, "reason": "file_not_found"}))
            return 2
        data = json.loads(bundle_path.read_text(encoding="utf-8"))
        res = verify_bundle(data)
        print(json.dumps(res, indent=2))
        return 0 if res.get("valid") else 2

    bundle = build_bundle()
    text = json.dumps(bundle, indent=2)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
        print(f"Wrote conformance bundle to {out} (sha256={bundle['bundle_sha256']})")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
