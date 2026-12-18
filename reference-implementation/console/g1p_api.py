"""Compatibility entrypoint delegating to g1p.server (single source of truth)."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PKG_DIR = BASE_DIR.parents[1] / "g1p" / "package"
if PKG_DIR.is_dir() and str(PKG_DIR) not in sys.path:
    sys.path.insert(0, str(PKG_DIR))

from g1p.server import SERVER_VERSION as PROTOCOL_VERSION  # noqa: E402
from g1p.server import create_server, run_server  # noqa: E402

__all__ = ["PROTOCOL_VERSION", "create_server", "run_server"]

if __name__ == "__main__":
    run_server()
