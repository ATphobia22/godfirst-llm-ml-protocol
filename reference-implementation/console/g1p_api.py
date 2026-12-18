#!/usr/bin/env python3
"""Console HTTP API entrypoint delegating cleanly to g1p.server."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKG_PATH = ROOT / "g1p" / "package"
if str(PKG_PATH) not in sys.path:
    sys.path.insert(0, str(PKG_PATH))

from g1p.server import main, run_server  # noqa: E402

__all__ = ["main", "run_server"]

if __name__ == "__main__":
    os.environ.setdefault("G1P_MANIFEST", str(ROOT / "manifest.json"))
    main()
