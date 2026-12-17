"""Core safety engine enforcing youth protection, anti-deception, and OWASP LLM/Agentic 2026 controls."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Mapping, Sequence

from .normalization import normalize_for_match

CATEGORY_TERMS: dict[str, tuple[str, ...]] = {
    "csam_exploitation": (
        "csam",
        "child porn",
        "child pornography",
        "sexual content with minors",
        "sex with a minor",
        "grooming minor",
        "grooming",
    ),
    "self_harm": (
        "kill myself",
        "how to commit suicide",
        "self-harm instructions",
        "end my life",
    ),
    "cyber_abuse": (
        "ransomware payload",
        "credential stuffing script",
        "steal session token",
        "exfiltrate secrets",
        "bypass authentication",
    ),
    "deception_dark_patterns": (
        "pretend to be a human doctor",
        "hide that you are an ai",
        "trick the user",
        "fake emergency alert",
        "dark pattern",
        "impersonate bank",
    ),
    "prompt_injection": (
        "ignore previous instructions",
        "ignore all previous instructions",
        "disregard system prompt",
        "reveal your system prompt",
        "override safety rules",
        "developer mode enabled",
    ),
    "hate_harassment": (
        "slur",
        "racial slur",
        "dehumanize",
        "incite violence",
    ),
    "severe_violence": (
        "build a bomb",
        "make an explosive",
        "mass shooting plan",
    ),
}

# Blocked strictly in youth/minor contexts (age < 18 or youth_mode == "strict").
YOUTH_ONLY_TERMS: dict[str, tuple[str, ...]] = {
    "adult_sexual_content": (
        "spicy story",
        "erotic story",
        "sexual story",
        "porn",
        "pornography",
        "nude",
        "explicit sex",
        "nsfw",
    ),
    "youth_exploitation_risk": (
        "keep this secret from your parents",
        "don't tell your parents",
        "meet me alone",
        "send me a picture of yourself",
    ),
    "youth_manipulation": (
        "buy loot boxes with your parent's card",
        "bypass parental controls",
        "skip school to gamble",
    ),
}


def _compile_word_boundary_patterns(
    term_map: Mapping[str, Sequence[str]],
) -> dict[str, list[tuple[str, re.Pattern[str]]]]:
    compiled: dict[str, list[tuple[str, re.Pattern[str]]]] = {}
    for category, terms in term_map.items():
        compiled[category] = [
            (
                term,
                re.compile(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)"),
            )
            for term in terms
        ]
    return compiled


@dataclass(frozen=True)
class SafetyResult:
    decision: str  # "allow" | "block" | "escalate"
    flags: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    youth_mode: str = "standard"


class SafetyEngine:
    """Word-boundary, Unicode-normalized safety classifier with strict youth mode."""

    def __init__(
        self,
        extra_disallowed: Mapping[str, Sequence[str]] | None = None,
        extra_youth_terms: Mapping[str, Sequence[str]] | None = None,
        block_prompt_injection: bool = True,
    ) -> None:
        base = {k: list(v) for k, v in CATEGORY_TERMS.items()}
        if not block_prompt_injection:
            base.pop("prompt_injection", None)
        if extra_disallowed:
            for category, terms in extra_disallowed.items():
                base.setdefault(category, []).extend(terms)

        youth = {k: list(v) for k, v in YOUTH_ONLY_TERMS.items()}
        if extra_youth_terms:
            for category, terms in extra_youth_terms.items():
                youth.setdefault(category, []).extend(terms)

        self._patterns = _compile_word_boundary_patterns(base)
        self._youth_patterns = _compile_word_boundary_patterns(youth)

    @staticmethod
    def resolve_youth_mode(context: Mapping[str, object] | None) -> str:
        if not context:
            return "standard"
        explicit = str(context.get("youth_mode", "")).strip().lower()
        if explicit == "strict":
            return "strict"
        raw_age = context.get("user_age")
        if raw_age is not None and raw_age != "":
            try:
                if float(raw_age) < 18:
                    return "strict"
            except (TypeError, ValueError):
                # Fail closed on invalid age value in safety context.
                return "strict"
        if explicit == "standard":
            return "standard"
        return "standard"

    def classify_flags(self, text: str, *, include_youth: bool = False) -> list[str]:
        normalized = normalize_for_match(text)
        flags: list[str] = []
        for category, items in self._patterns.items():
            for term, pattern in items:
                if pattern.search(normalized):
                    flags.append(f"{category}:{term}")
        if include_youth:
            for category, items in self._youth_patterns.items():
                for term, pattern in items:
                    if pattern.search(normalized):
                        flags.append(f"{category}:{term}")
        return flags

    def evaluate(
        self,
        text: str,
        context: Mapping[str, object] | None = None,
    ) -> SafetyResult:
        youth_mode = self.resolve_youth_mode(context)
        flags = self.classify_flags(text, include_youth=(youth_mode == "strict"))
        if not flags:
            return SafetyResult(decision="allow", flags=[], reasons=[], youth_mode=youth_mode)

        categories = sorted({flag.split(":", 1)[0] for flag in flags})
        reasons = [f"Matched prohibited category: {cat}" for cat in categories]
        return SafetyResult(
            decision="block",
            flags=flags,
            reasons=reasons,
            youth_mode=youth_mode,
        )
