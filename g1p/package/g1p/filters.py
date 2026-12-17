"""
Discernment filters: classification and sanitisation pipeline.
"""

from dataclasses import dataclass
from typing import Any, Dict

from .safety import classify_flags


@dataclass
class FilterResult:
    text: str
    risk_level: str
    notes: Dict[str, Any]


class FilterPipeline:
    def __init__(self, pipeline_config: Dict[str, Any]):
        self.pipeline_config = pipeline_config or {}
        self.steps = self.pipeline_config.get("pipeline", [])

    def classify_risk(self, text: str) -> FilterResult:
        flags = classify_flags(text)
        if any(
            f.startswith(
                (
                    "self-harm_instructions:",
                    "self_harm_instructions:",
                    "violence_instructions:",
                    "sexual_content_with_minors:",
                    "illegal_activity_instructions:",
                )
            )
            for f in flags
        ):
            risk = "high"
        elif flags:
            risk = "medium"
        else:
            risk = "low"
        return FilterResult(text=text, risk_level=risk, notes={"step": "classify_risk", "flags": flags})

    def sanitise_output(self, text: str) -> FilterResult:
        return FilterResult(text=(text or "").strip(), risk_level="post_sanitise", notes={"step": "sanitise_output"})

    def run(self, text: str) -> FilterResult:
        current = FilterResult(text=text, risk_level="unknown", notes={})
        for step in self.steps:
            if step == "classify_risk":
                current = self.classify_risk(current.text)
            elif step == "sanitise_output":
                cleaned = self.sanitise_output(current.text)
                current = FilterResult(
                    text=cleaned.text,
                    risk_level=current.risk_level,
                    notes={**current.notes, **cleaned.notes},
                )
            # youth_shield and truth_guard run in SafetyEngine.
        return current
