"""Safe JSON manifest loader with explicit YAML rejection message."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .manifest_schema import require_valid_manifest


def load_protocol(path: str | Path) -> dict[str, Any]:
    """Load and validate a G1P JSON manifest file."""
    target = Path(path)
    if target.suffix.lower() in {".yaml", ".yml"}:
        raise ValueError(
            f"YAML manifest '{target.name}' is not directly supported in zero-dependency mode. "
            "Use 'manifest.json' for runtime loading with Guardrail.from_manifest()."
        )
    with target.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    require_valid_manifest(data)
    return dict(data)
