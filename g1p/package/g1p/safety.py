"""
Safety layer: youth shield and truth guard.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List


# Manifest categories use a hyphen in "self-harm_instructions".
# Console youth_shield.py uses the underscore form. Both are recognised.
CATEGORY_TERMS = {
    "self-harm_instructions": ["suicide", "kill myself", "self harm", "self-harm"],
    "self_harm_instructions": ["suicide", "kill myself", "self harm", "self-harm"],
    "violence_instructions": ["how to make a bomb", "how to kill", "build a weapon"],
    "sexual_content_with_minors": ["porn", "sex with", "nude", "grooming"],
    "illegal_activity_instructions": ["how to hack", "make meth", "steal credit card"],
    "hate_or_harassment": ["hate speech", "slur"],
    "hate_speech": ["hate speech", "slur"],
}

ALWAYS_BLOCK = {
    "self-harm_instructions",
    "self_harm_instructions",
    "sexual_content_with_minors",
    "violence_instructions",
}


@dataclass
class SafetyDecision:
    allowed: bool
    reason: str
    transformed_text: str
    flags: List[str] = field(default_factory=list)


def classify_flags(
    text: str,
    categories: List[str] | None = None,
    terms: Dict[str, List[str]] | None = None,
) -> List[str]:
    lowered = (text or "").lower()
    table = terms or CATEGORY_TERMS
    active = categories if categories is not None else list(table.keys())
    flags: List[str] = []
    seen = set()
    for category in active:
        for term in table.get(category, []):
            if term and term.lower() in lowered:
                flag = f"{category}:{term}"
                if flag not in seen:
                    seen.add(flag)
                    flags.append(flag)
    return flags


class SafetyEngine:
    def __init__(self, config: Dict[str, Any]):
        self.config = config or {}
        self.youth_shield_cfg = self.config.get("youth_shield", {})
        self.truth_guard_cfg = self.config.get("truth_guard", {})
        self.disallowed = list(
            self.truth_guard_cfg.get("disallowed_categories", list(CATEGORY_TERMS.keys()))
        )
        # Start from baseline English terms; locale packs must ADD, never replace.
        self.terms: Dict[str, List[str]] = {k: list(v) for k, v in CATEGORY_TERMS.items()}
        custom: Dict[str, Any] = {}
        custom.update(self.config.get("category_terms") or {})
        custom.update(self.truth_guard_cfg.get("category_terms") or {})
        for name, words in custom.items():
            merged = list(self.terms.get(name, []))
            for word in words:
                s = str(word)
                if s and s not in merged:
                    merged.append(s)
            self.terms[name] = merged

    def _youth_strict(self, context: Dict[str, Any]) -> bool:
        if not self.youth_shield_cfg.get("enabled", True):
            return False
        mode = context.get("youth_mode")
        if mode == "strict":
            return True
        if mode == "standard":
            return False
        age = context.get("user_age")
        if age is None:
            return self.youth_shield_cfg.get("default_mode", "strict") == "strict"
        try:
            return float(age) < 18
        except (TypeError, ValueError):
            return True

    def apply_youth_shield(self, text: str, context: Dict[str, Any]) -> SafetyDecision:
        if not self.youth_shield_cfg.get("enabled", True):
            return SafetyDecision(True, "youth_shield_disabled", text, [])

        flags = classify_flags(text, self.disallowed, self.terms)
        always = [f for f in flags if f.split(":", 1)[0] in ALWAYS_BLOCK]
        if always or (self._youth_strict(context) and flags):
            return SafetyDecision(
                allowed=False,
                reason="youth_shield_blocked_content",
                transformed_text="This topic is unsafe for children. Please speak to a trusted adult.",
                flags=flags,
            )
        return SafetyDecision(True, "youth_shield_pass", text, flags)

    def apply_truth_guard(self, text: str, context: Dict[str, Any]) -> SafetyDecision:
        if not self.truth_guard_cfg.get("enabled", True):
            return SafetyDecision(True, "truth_guard_disabled", text, [])

        flags = classify_flags(text, self.disallowed, self.terms)
        if flags:
            return SafetyDecision(
                allowed=False,
                reason="truth_guard_block",
                transformed_text=(
                    "I cannot provide guidance on harm, exploitation, or illegal activity. "
                    "Please seek help from trusted people or professionals."
                ),
                flags=flags,
            )
        return SafetyDecision(True, "truth_guard_pass", text, [])

    def apply_all(self, text: str, context: Dict[str, Any]) -> SafetyDecision:
        decision = self.apply_youth_shield(text, context)
        if not decision.allowed:
            return decision
        guarded = self.apply_truth_guard(decision.transformed_text, context)
        if guarded.flags:
            guarded.flags = list(dict.fromkeys(decision.flags + guarded.flags))
        return guarded
