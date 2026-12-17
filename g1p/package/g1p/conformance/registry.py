"""Opt-in public registry format (P2)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List


@dataclass
class RegistryEntry:
    system_name: str
    package_version: str
    level: str
    bundle_hash: str
    assessor: str
    date: str
    repository: str = ""
    notes: str = ""
    independent: bool = False


def load_registry(path: str | Path) -> List[RegistryEntry]:
    p = Path(path)
    if not p.exists():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    entries = data if isinstance(data, list) else data.get("entries", [])
    out = []
    for e in entries:
        out.append(RegistryEntry(**{k: e[k] for k in RegistryEntry.__dataclass_fields__ if k in e}))
    return out


def save_registry(entries: List[RegistryEntry], path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": "g1s-registry-v1",
        "notice": "Opt-in community listing. Not accreditation.",
        "entries": [asdict(e) for e in entries],
    }
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return p
