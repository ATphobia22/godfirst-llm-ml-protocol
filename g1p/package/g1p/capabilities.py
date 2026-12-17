"""
Adapter capability declarations (G1S-012 / P1).

Unknown capability => no positive conformance claim for that feature.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Set


class Capability(str, Enum):
    TEXT = "text"
    VISION = "vision"
    TOOL_CALLS = "tool_calls"
    STREAMING = "streaming"
    EMBEDDING = "embedding"
    CLASSIFICATION = "classification"
    MULTIMODAL = "multimodal"


@dataclass
class AdapterCapabilities:
    name: str
    capabilities: Set[Capability] = field(default_factory=lambda: {Capability.TEXT})
    version: str = "0.1.0"
    notes: str = ""

    def supports(self, capability: Capability | str) -> bool:
        if isinstance(capability, str):
            try:
                capability = Capability(capability)
            except ValueError:
                return False
        return capability in self.capabilities

    def require(self, *required: Capability | str) -> None:
        missing = [c for c in required if not self.supports(c)]
        if missing:
            names = ", ".join(str(m) for m in missing)
            raise CapabilityError(
                f"Adapter '{self.name}' does not declare required capability(ies): {names}. "
                "No positive G1S conformance claim for undeclared capabilities."
            )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "capabilities": sorted(c.value for c in self.capabilities),
            "version": self.version,
            "notes": self.notes,
        }


class CapabilityError(ValueError):
    """Raised when a required capability is not declared."""


def capabilities_for_openai_compatible(model: str = "unknown") -> AdapterCapabilities:
    return AdapterCapabilities(
        name=f"openai_compatible:{model}",
        capabilities={Capability.TEXT, Capability.STREAMING, Capability.TOOL_CALLS},
        notes="Assumes chat completions; vision/tool support depends on host model.",
    )


def capabilities_for_anthropic(model: str = "unknown") -> AdapterCapabilities:
    return AdapterCapabilities(
        name=f"anthropic:{model}",
        capabilities={Capability.TEXT, Capability.STREAMING, Capability.TOOL_CALLS, Capability.VISION},
        notes="Messages API; vision depends on model.",
    )


def capabilities_for_callable(name: str = "callable") -> AdapterCapabilities:
    return AdapterCapabilities(
        name=name,
        capabilities={Capability.TEXT},
        notes="Local/callable backend; only text is assumed unless declared otherwise.",
    )


def capabilities_for_http_json(name: str = "http_json") -> AdapterCapabilities:
    return AdapterCapabilities(
        name=name,
        capabilities={Capability.TEXT},
        notes="Custom HTTP; declare extra capabilities explicitly.",
    )
