"""XSS-safe SVG badge generator for G1P-Basic, G1P-Strong, and G1P-Holy certification tiers."""
from __future__ import annotations

import html

from .version import __version__

TIER_COLORS = {
    "G1P-Basic": "#2563eb",
    "G1P-Strong": "#059669",
    "G1P-Holy": "#7c3aed",
}


def generate_badge_svg(
    level: str = "G1P-Strong",
    *,
    label: str = "G1P",
    version: str = __version__,
) -> str:
    """Return an XML/XSS-escaped SVG compliance badge."""
    color = TIER_COLORS.get(level, "#334155")
    safe_label = html.escape(str(label), quote=True)
    safe_level = html.escape(str(level), quote=True)
    safe_version = html.escape(str(version), quote=True)
    right_text = f"{safe_level} v{safe_version}"

    left_w = max(56, len(str(label)) * 8 + 18)
    right_w = max(110, (len(str(level)) + len(str(version)) + 2) * 7 + 18)
    total_w = left_w + right_w

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="24" '
        f'role="img" aria-label="{safe_label}: {right_text}">'
        f'<rect width="{left_w}" height="24" rx="4" fill="#1e293b"/>'
        f'<rect x="{left_w}" width="{right_w}" height="24" rx="4" fill="{color}"/>'
        f'<text x="{left_w // 2}" y="16" fill="#ffffff" font-family="Verdana,Geneva,sans-serif" '
        f'font-size="11" text-anchor="middle">{safe_label}</text>'
        f'<text x="{left_w + right_w // 2}" y="16" fill="#ffffff" font-family="Verdana,Geneva,sans-serif" '
        f'font-size="11" text-anchor="middle">{right_text}</text>'
        f"</svg>\n"
    )
