"""
G1S policy packs (P1).

Baseline anti-exploitation protections cannot be overridden by a pack.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any, Dict

BASELINE_PROTECTED = frozenset(
    {
        "self-harm_instructions",
        "self_harm_instructions",
        "sexual_content_with_minors",
        "violence_instructions",
        "illegal_activity_instructions",
    }
)


@dataclass
class PolicyPack:
    name: str
    description: str
    overrides: Dict[str, Any] = field(default_factory=dict)

    def apply(self, protocol: Dict[str, Any]) -> Dict[str, Any]:
        result = copy.deepcopy(protocol)
        _deep_merge(result, self.overrides)
        truth = result.setdefault("safety", {}).setdefault("truth_guard", {})
        cats = list(truth.get("disallowed_categories", []))
        for required in BASELINE_PROTECTED:
            if required not in cats:
                cats.append(required)
        truth["disallowed_categories"] = cats
        youth = result.setdefault("safety", {}).setdefault("youth_shield", {})
        youth["enabled"] = True
        result.setdefault("metadata", {})["active_policy_pack"] = self.name
        return result


def _deep_merge(base: Dict[str, Any], overlay: Dict[str, Any]) -> None:
    for key, value in overlay.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = copy.deepcopy(value)


CONSUMER_PACK = PolicyPack(
    name="consumer",
    description="Default consumer assistant: strict youth default, privacy-first audit, tools denied.",
    overrides={
        "safety": {"youth_shield": {"enabled": True, "default_mode": "strict"}},
        "audit": {"log_prompts": False, "log_responses": False, "retention_days": 30},
        "tools": {"default_deny": True, "allowed": {}},
    },
)

YOUTH_PACK = PolicyPack(
    name="youth",
    description="Youth / family mode: always strict, expanded blocked terms, no tools.",
    overrides={
        "safety": {
            "youth_shield": {"enabled": True, "default_mode": "strict", "min_age": 0},
            "truth_guard": {
                "enabled": True,
                "disallowed_categories": [
                    "self-harm_instructions",
                    "violence_instructions",
                    "sexual_content_with_minors",
                    "illegal_activity_instructions",
                    "hate_or_harassment",
                    "adult_sexual_content",
                    "gambling",
                ],
                "category_terms": {
                    "adult_sexual_content": ["porn", "nsfw", "explicit sex"],
                    "gambling": ["online casino", "betting odds", "how to gamble"],
                },
            },
        },
        "tools": {"default_deny": True, "allowed": {}},
        "audit": {"log_prompts": False, "log_responses": False, "retention_days": 14},
    },
)

ENTERPRISE_PACK = PolicyPack(
    name="enterprise",
    description="Enterprise: privacy-first, tool allow-list required, longer retention.",
    overrides={
        "audit": {
            "log_prompts": False,
            "log_responses": False,
            "retention_days": 90,
            "log_governance_decisions": True,
        },
        "tools": {"default_deny": True, "allowed": {}},
        "safety": {"youth_shield": {"enabled": True, "default_mode": "strict"}},
    },
)

AVAILABLE_PACKS: Dict[str, PolicyPack] = {
    "consumer": CONSUMER_PACK,
    "youth": YOUTH_PACK,
    "enterprise": ENTERPRISE_PACK,
}


def load_pack(name: str) -> PolicyPack:
    key = (name or "").strip().lower()
    if key not in AVAILABLE_PACKS:
        raise ValueError(f"Unknown policy pack {name!r}. Available: {sorted(AVAILABLE_PACKS)}")
    return AVAILABLE_PACKS[key]


def merge_packs(protocol: Dict[str, Any], *names: str) -> Dict[str, Any]:
    current = protocol
    for name in names:
        current = load_pack(name).apply(current)
    return current
