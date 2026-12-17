"""Governance engine handling safe age parsing, context isolation, and least-agency policy checks."""
from __future__ import annotations

from typing import Any, Mapping


class GovernanceEngine:
    """Evaluates user/context governance rules without mutating caller state."""

    def __init__(self, manifest: Mapping[str, Any] | None = None) -> None:
        self.manifest = dict(manifest or {})

    @staticmethod
    def parse_user_age(context: Mapping[str, object] | None) -> float | None:
        if not context:
            return None
        raw = context.get("user_age")
        if raw is None or raw == "":
            return None
        try:
            return float(raw)
        except (TypeError, ValueError):
            return -1.0  # Sentinel for malformed age -> fail closed as minor.

    def normalize_context(self, context: Mapping[str, object] | None) -> dict[str, object]:
        """Return a copied context dict with explicit youth_mode enforced when age < 18."""
        copied: dict[str, object] = dict(context or {})
        age = self.parse_user_age(copied)
        if age is not None and age < 18:
            copied["youth_mode"] = "strict"
        elif "youth_mode" not in copied:
            safety_cfg = self.manifest.get("safety", {})
            copied["youth_mode"] = str(safety_cfg.get("youth_mode_default", "standard"))
        return copied
