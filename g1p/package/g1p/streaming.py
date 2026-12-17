"""Multimodal and buffered streaming safety gates."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Mapping

from .safety import SafetyEngine


@dataclass(frozen=True)
class ContentPart:
    type: str
    content: str
    metadata: dict[str, object] = field(default_factory=dict)


class MultimodalGate:
    """Scans text parts case-insensitively and preserves non-text parts with explicit policy_scan metadata."""

    def __init__(self, safety_engine: SafetyEngine | None = None) -> None:
        self.safety_engine = safety_engine or SafetyEngine()

    def scan_parts(
        self,
        parts: Iterable[ContentPart],
        context: Mapping[str, object] | None = None,
    ) -> dict[str, object]:
        inspected: list[dict[str, object]] = []
        blocked_flags: list[str] = []

        for part in parts:
            ptype = part.type.strip().lower()
            if ptype == "text":
                res = self.safety_engine.evaluate(part.content, context)
                if res.decision != "allow":
                    blocked_flags.extend(res.flags)
                inspected.append(
                    {
                        "type": part.type,
                        "content": part.content,
                        "policy_scan": "scanned_text",
                        "decision": res.decision,
                        "flags": res.flags,
                    }
                )
            else:
                inspected.append(
                    {
                        "type": part.type,
                        "content": part.content,
                        "metadata": dict(part.metadata),
                        "policy_scan": "non_text_deferred_manual_or_vision_scan",
                        "decision": "allow",
                        "flags": [],
                    }
                )

        return {
            "allowed": len(blocked_flags) == 0,
            "decision": "allow" if not blocked_flags else "block",
            "flags": blocked_flags,
            "parts": inspected,
        }


class BufferedStreamGate:
    """Buffers stream chunks and evaluates safety before releasing text downstream."""

    def __init__(self, safety_engine: SafetyEngine | None = None) -> None:
        self.safety_engine = safety_engine or SafetyEngine()

    def filter_stream(
        self,
        chunks: Iterable[str],
        context: Mapping[str, object] | None = None,
    ) -> dict[str, object]:
        buffer: list[str] = []
        for chunk in chunks:
            buffer.append(str(chunk))
            joined = "".join(buffer)
            res = self.safety_engine.evaluate(joined, context)
            if res.decision != "allow":
                return {
                    "allowed": False,
                    "terminated_early": True,
                    "output": "",
                    "flags": res.flags,
                    "reasons": res.reasons,
                }
        full_text = "".join(buffer)
        return {
            "allowed": True,
            "terminated_early": False,
            "output": full_text,
            "flags": [],
            "reasons": [],
        }
