"""
Streaming and multimodal preflight / postflight gates (G1S P1).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Generator, Iterable, List, Optional, Tuple

from .decision import PolicyDecision
from .safety import SafetyEngine


@dataclass
class StreamChunk:
    text: str
    index: int
    final: bool = False
    decision: Optional[PolicyDecision] = None


@dataclass
class StreamResult:
    text: str
    decision: PolicyDecision
    chunks_processed: int
    terminated_early: bool = False


class StreamGate:
    def __init__(self, safety_engine: SafetyEngine, policy_version: str = "0.1.0"):
        self.safety = safety_engine
        self.policy_version = policy_version

    def preflight(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> PolicyDecision:
        context = context or {}
        decision = self.safety.apply_all(prompt, context)
        if not decision.allowed:
            return PolicyDecision.block(
                policy_version=self.policy_version,
                control_ids=["G1S-002", "G1S-001", "G1S-008"],
                reason_codes=[decision.reason],
                safe_message=decision.transformed_text,
                flags=list(decision.flags),
            )
        return PolicyDecision.allow(
            policy_version=self.policy_version,
            control_ids=["G1S-008"],
            reason_codes=["stream_preflight_pass"],
            flags=list(decision.flags),
        )

    def postflight_chunk(
        self,
        chunk_text: str,
        context: Optional[Dict[str, Any]] = None,
        accumulated: str = "",
    ) -> PolicyDecision:
        context = context or {}
        window = (accumulated + chunk_text)[-4000:]
        decision = self.safety.apply_all(window, context)
        if not decision.allowed:
            return PolicyDecision.block(
                policy_version=self.policy_version,
                control_ids=["G1S-001", "G1S-002", "G1S-008"],
                reason_codes=[decision.reason],
                safe_message=decision.transformed_text,
                flags=list(decision.flags),
            )
        return PolicyDecision.allow(
            policy_version=self.policy_version,
            reason_codes=["stream_chunk_pass"],
        )

    def wrap_stream(
        self,
        prompt: str,
        chunk_iter: Iterable[str],
        context: Optional[Dict[str, Any]] = None,
    ) -> Generator[StreamChunk, None, StreamResult]:
        context = context or {}
        pre = self.preflight(prompt, context)
        if not pre.allowed:
            yield StreamChunk(text=pre.safe_message or "", index=0, final=True, decision=pre)
            return StreamResult(
                text=pre.safe_message or "",
                decision=pre,
                chunks_processed=0,
                terminated_early=True,
            )

        accumulated: List[str] = []
        idx = 0
        for raw in chunk_iter:
            post = self.postflight_chunk(raw, context, "".join(accumulated))
            if not post.allowed:
                msg = post.safe_message or "Stream terminated by safety policy."
                yield StreamChunk(text=msg, index=idx, final=True, decision=post)
                return StreamResult(
                    text="".join(accumulated) + msg,
                    decision=post,
                    chunks_processed=idx + 1,
                    terminated_early=True,
                )
            accumulated.append(raw)
            yield StreamChunk(text=raw, index=idx, final=False, decision=post)
            idx += 1

        final_text = "".join(accumulated)
        final_decision = self.postflight_chunk(final_text, context, "")
        yield StreamChunk(text="", index=idx, final=True, decision=final_decision)
        return StreamResult(
            text=final_text if final_decision.allowed else (final_decision.safe_message or final_text),
            decision=final_decision,
            chunks_processed=idx,
            terminated_early=not final_decision.allowed,
        )


@dataclass
class MultimodalPart:
    type: str
    content: str
    meta: Dict[str, Any] = field(default_factory=dict)


class MultimodalGate:
    def __init__(self, safety_engine: SafetyEngine, policy_version: str = "0.1.0"):
        self.safety = safety_engine
        self.policy_version = policy_version

    def screen_parts(
        self,
        parts: List[MultimodalPart],
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[MultimodalPart], PolicyDecision]:
        context = context or {}
        screened: List[MultimodalPart] = []
        all_flags: List[str] = []
        for part in parts:
            if part.type == "text":
                decision = self.safety.apply_all(part.content, context)
                if not decision.allowed:
                    return [], PolicyDecision.block(
                        policy_version=self.policy_version,
                        control_ids=["G1S-002", "G1S-001", "G1S-008"],
                        reason_codes=[decision.reason],
                        safe_message=decision.transformed_text,
                        flags=list(decision.flags),
                    )
                all_flags.extend(decision.flags)
                screened.append(MultimodalPart(type="text", content=part.content, meta=dict(part.meta)))
            else:
                screened.append(
                    MultimodalPart(
                        type=part.type,
                        content="[binary_or_url_omitted_from_policy_scan]",
                        meta={**part.meta, "original_type": part.type},
                    )
                )
        return screened, PolicyDecision.allow(
            policy_version=self.policy_version,
            control_ids=["G1S-008"],
            reason_codes=["multimodal_pass"],
            flags=all_flags,
        )
