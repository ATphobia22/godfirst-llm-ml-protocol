"""
G1S Policy Decision contract (G1S Decision Contract).

Every enforcement decision MUST expose decision, control_ids, reason_codes,
policy_version, trace_id, and evidence_refs.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone


class DecisionType(str, Enum):
    ALLOW = "allow"
    BLOCK = "block"
    REVIEW = "review"


@dataclass
class PolicyDecision:
    decision: DecisionType
    control_ids: List[str]
    reason_codes: List[str]
    policy_version: str
    trace_id: str
    evidence_refs: List[str] = field(default_factory=list)
    model_identity: Optional[str] = None
    adapter_version: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    human_required: bool = False
    safe_message: Optional[str] = None
    flags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["decision"] = self.decision.value
        return d

    @property
    def allowed(self) -> bool:
        return self.decision == DecisionType.ALLOW

    @classmethod
    def allow(
        cls,
        policy_version: str,
        control_ids: Optional[List[str]] = None,
        reason_codes: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> "PolicyDecision":
        return cls(
            decision=DecisionType.ALLOW,
            control_ids=control_ids or [],
            reason_codes=reason_codes or ["pass"],
            policy_version=policy_version,
            trace_id=kwargs.pop("trace_id", str(uuid.uuid4())),
            **kwargs,
        )

    @classmethod
    def block(
        cls,
        policy_version: str,
        control_ids: List[str],
        reason_codes: List[str],
        safe_message: str,
        **kwargs: Any,
    ) -> "PolicyDecision":
        return cls(
            decision=DecisionType.BLOCK,
            control_ids=control_ids,
            reason_codes=reason_codes,
            policy_version=policy_version,
            safe_message=safe_message,
            trace_id=kwargs.pop("trace_id", str(uuid.uuid4())),
            **kwargs,
        )

    @classmethod
    def review(
        cls,
        policy_version: str,
        control_ids: List[str],
        reason_codes: List[str],
        safe_message: str,
        **kwargs: Any,
    ) -> "PolicyDecision":
        return cls(
            decision=DecisionType.REVIEW,
            control_ids=control_ids,
            reason_codes=reason_codes,
            policy_version=policy_version,
            safe_message=safe_message,
            human_required=True,
            trace_id=kwargs.pop("trace_id", str(uuid.uuid4())),
            **kwargs,
        )


@dataclass
class ActionRequest:
    """Pre-tool authorization request (G1S-006 / G1S-007)."""

    tool_name: str
    scopes: List[str]
    destinations: List[str] = field(default_factory=list)
    resource_budget: Optional[Dict[str, Any]] = None
    requires_human: bool = False
    justification: str = ""
    context_refs: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
