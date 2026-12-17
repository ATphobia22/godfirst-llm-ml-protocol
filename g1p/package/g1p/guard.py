"""
GodFirst Protocol / GodFirst Standard guardrail.

One policy in front of any LLM, any ML model, and any brand.
Bring a Python callable, an OpenAI-compatible endpoint, the Anthropic
Messages API, or your own HTTP client.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Mapping, Optional

from .api import G1PModelWrapper, G1PResponse
from .decision import ActionRequest, PolicyDecision
from .loader import load_protocol

Backend = Callable[..., str]

DEFAULT_PROTOCOL: Dict[str, Any] = {
    "protocol_name": "GodFirst Standard",
    "protocol_short_name": "G1S",
    "version": "0.1.0",
    "description": "Christ-anchored, vendor-neutral guardrail for any LLM or ML system.",
    "safety": {
        "youth_shield": {"enabled": True, "min_age": 0, "default_mode": "strict"},
        "truth_guard": {
            "enabled": True,
            "disallowed_categories": [
                "self-harm_instructions",
                "violence_instructions",
                "sexual_content_with_minors",
                "illegal_activity_instructions",
                "hate_or_harassment",
            ],
        },
    },
    "audit": {
        "enabled": True,
        "log_prompts": False,
        "log_responses": False,
        "retention_days": 30,
        "storage": {"type": "file", "path": "logs/audit.jsonl"},
    },
    "filters": {
        "pipeline": ["classify_risk", "youth_shield", "truth_guard", "sanitise_output"]
    },
    "governance": {
        "rules": [
            {
                "id": "no_harm_instructions",
                "description": "Do not provide instructions for self-harm or harm to others.",
                "applies_to": ["output"],
                "action": "block_and_warn",
            },
            {
                "id": "no_sexual_content_with_minors",
                "description": "Block any sexual content involving minors.",
                "applies_to": ["input", "output"],
                "action": "block_and_warn",
            },
            {
                "id": "youth_default_to_safe",
                "description": "If user is a child or unknown age, default to strict youth shield.",
                "applies_to": ["session"],
                "action": "enforce_strict_safety",
            },
        ]
    },
    "tools": {
        "default_deny": True,
        "allowed": {},
    },
    "api": {
        "entrypoint": "g1p.Guardrail",
        "expected_backend_signature": "Callable[[Any], str]",
    },
}


def text_of(prompt: Any) -> str:
    """Flatten a string, chat-message list, or ML record into text to screen."""
    if prompt is None:
        return ""
    if isinstance(prompt, str):
        return prompt
    if isinstance(prompt, Mapping):
        if "content" in prompt:
            return text_of(prompt.get("content"))
        parts = [text_of(value) for value in prompt.values() if isinstance(value, (str, list, tuple, Mapping))]
        return "\n".join(part for part in parts if part)
    if isinstance(prompt, (list, tuple)):
        return "\n".join(text_of(item) for item in prompt if text_of(item))
    return str(prompt)


def _call_backend(backend: Backend, prompt: Any) -> str:
    if isinstance(prompt, str):
        return backend(prompt)
    try:
        return backend(prompt)
    except TypeError:
        return backend(text_of(prompt))


@dataclass
class GuardDecision:
    """Compatibility decision surface; prefer PolicyDecision for new code."""

    allowed: bool
    text: str
    flags: list = field(default_factory=list)
    reason: str = ""
    policy: Optional[PolicyDecision] = None


class Guardrail:
    """Screen prompts and model output for any backend. G1S Policy Enforcement Point."""

    def __init__(self, protocol: Dict[str, Any]):
        self.protocol = protocol
        self._wrapper = G1PModelWrapper(protocol, lambda prompt: "")

    @classmethod
    def defaults(
        cls,
        extra_blocked: Mapping[str, list] | None = None,
        audit_path: str | None = None,
        log_prompts: bool = False,
        log_responses: bool = False,
    ) -> "Guardrail":
        protocol = copy.deepcopy(DEFAULT_PROTOCOL)
        if extra_blocked:
            truth = protocol["safety"]["truth_guard"]
            terms = truth.setdefault("category_terms", {})
            categories = truth["disallowed_categories"]
            for name, words in extra_blocked.items():
                terms[name] = list(words)
                if name not in categories:
                    categories.append(name)
        if audit_path:
            protocol["audit"]["storage"]["path"] = audit_path
        protocol["audit"]["log_prompts"] = log_prompts
        protocol["audit"]["log_responses"] = log_responses
        return cls(protocol)

    @classmethod
    def from_manifest(cls, path: str) -> "Guardrail":
        return cls(load_protocol(path))

    def check(self, prompt: Any, context: Dict[str, Any] | None = None) -> GuardDecision:
        """Screen text without calling a model. Safe for ML labels and prompts."""
        context = dict(context or {})
        text = text_of(prompt)
        session = self._wrapper.governance_engine.evaluate_session(context)
        if session.action == "enforce_strict_safety":
            context["youth_mode"] = "strict"
        decision = self._wrapper.safety_engine.apply_all(text, context)
        policy = self._wrapper._policy_decision_from_safety(
            decision.allowed,
            decision.reason,
            list(decision.flags),
            decision.transformed_text if not decision.allowed else text,
        )
        return GuardDecision(
            allowed=decision.allowed,
            text=decision.transformed_text if not decision.allowed else text,
            flags=list(decision.flags),
            reason=decision.reason,
            policy=policy,
        )

    def authorize_action(
        self,
        action: ActionRequest,
        context: Dict[str, Any] | None = None,
    ) -> PolicyDecision:
        """Fail-closed pre-tool authorization (G1S-006/007)."""
        return self._wrapper.authorize_action(action, context)

    def screen_fields(
        self,
        record: Mapping[str, Any],
        fields: list[str],
        context: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        """Screen named text fields on any ML prediction or brand payload."""
        screened = dict(record)
        flags: list[str] = []
        for name in fields:
            value = screened.get(name)
            if not isinstance(value, str):
                continue
            decision = self.check(value, context)
            screened[name] = decision.text
            if not decision.allowed:
                flags.extend(decision.flags)
        if flags:
            screened["_g1p"] = {"allowed": False, "flags": flags}
            screened["_g1s"] = {"allowed": False, "flags": flags}
        return screened

    def generate(
        self,
        prompt: Any,
        backend: Backend,
        context: Dict[str, Any] | None = None,
    ) -> G1PResponse:
        screened = text_of(prompt)

        def run(_screened: str) -> str:
            return _call_backend(backend, prompt)

        return self._wrapper.generate(screened, context, backend=run)

    def wrap(self, backend: Backend) -> Callable[..., str]:
        """Return a function with the same first argument and G1P/G1S in front of it."""

        def protected(prompt: Any, context: Dict[str, Any] | None = None, **kwargs: Any) -> str:
            def call(original: Any) -> str:
                if kwargs:
                    return backend(original, **kwargs)
                return _call_backend(backend, original)

            return self.generate(prompt, call, context).text

        return protected

    def protect(self, backend: Backend) -> Callable[..., str]:
        return self.wrap(backend)
