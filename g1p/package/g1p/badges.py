"""Accessible G1S conformance badge SVG generators (P5). Informational only."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

Level = Literal["Basic", "Strong", "Holy", "Candidate"]

COLORS = {
    "Basic": ("#0f766e", "#ecfdf5"),
    "Strong": ("#1d4ed8", "#eff6ff"),
    "Holy": ("#a16207", "#fefce8"),
    "Candidate": ("#475569", "#f8fafc"),
}


def badge_svg(level: Level = "Candidate", label: str = "G1S", version: str = "0.1") -> str:
    fg, bg = COLORS.get(level, COLORS["Candidate"])
    title = f"{label} {level} {version}"
    desc = (
        f"Informational GodFirst Standard badge for level {level}, standard version {version}. "
        "Not an ISO certification or legal seal."
    )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="28" role="img" aria-label="{title}">
  <title>{title}</title>
  <desc>{desc}</desc>
  <rect width="200" height="28" rx="4" fill="{bg}" stroke="{fg}" stroke-width="1.5"/>
  <text x="10" y="18" font-family="ui-sans-serif, system-ui, sans-serif" font-size="12" fill="{fg}">
    {label} · {level} · {version}
  </text>
</svg>
'''


def write_badge(path: str | Path, level: Level = "Candidate", version: str = "0.1") -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(badge_svg(level=level, version=version), encoding="utf-8")
    return p
