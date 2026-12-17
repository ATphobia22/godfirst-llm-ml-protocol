"""
Privacy-first audit logging (G1S-004, G1S-009).

Defaults: no raw prompt/response. Store reason codes, hashes, and redacted identifiers.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


def _hash(value: str) -> str:
    return hashlib.sha256((value or "").encode("utf-8")).hexdigest()


def _redact_error(error: Optional[str]) -> Optional[str]:
    if not error:
        return None
    text = str(error)
    if len(text) > 200:
        text = text[:200] + "..."
    for marker in ("api_key", "password", "token", "secret", "bearer "):
        if marker in text.lower():
            return "redacted_error"
    return text


@dataclass
class AuditRecord:
    timestamp: float
    prompt_hash: str
    response_hash: Optional[str]
    decision: str
    control_ids: List[str] = field(default_factory=list)
    reason_codes: List[str] = field(default_factory=list)
    policy_version: str = "unknown"
    trace_id: Optional[str] = None
    filters: Dict[str, Any] = field(default_factory=dict)
    safety: Dict[str, Any] = field(default_factory=dict)
    governance: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    user_id_hash: Optional[str] = None
    model: Optional[str] = None
    prompt: Optional[str] = None
    response: Optional[str] = None


class AuditLogger:
    def __init__(self, config: Dict[str, Any]):
        self.config = config or {}
        storage = self.config.get("storage", {})
        self.enabled = self.config.get("enabled", True)
        self.path = storage.get("path", "logs/audit.jsonl")
        self.log_prompts = self.config.get("log_prompts", False)
        self.log_responses = self.config.get("log_responses", False)
        self.retention_days = int(self.config.get("retention_days", 30))

    def log(self, record: AuditRecord) -> None:
        if not self.enabled:
            return
        payload = asdict(record)
        if not self.log_prompts:
            payload["prompt"] = None
        if not self.log_responses:
            payload["response"] = None
        payload["error"] = _redact_error(payload.get("error"))
        payload["retention_days"] = self.retention_days
        path = Path(self.path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(payload, ensure_ascii=False) + "\n")
        except OSError:
            # Never fail a safety decision because audit I/O failed.
            return

    def make_record(
        self,
        prompt: str,
        response: Optional[str],
        decision: str,
        policy_version: str,
        control_ids: Optional[List[str]] = None,
        reason_codes: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None,
        safety: Optional[Dict[str, Any]] = None,
        governance: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        trace_id: Optional[str] = None,
    ) -> AuditRecord:
        context = context or {}
        user_id = context.get("user_id")
        return AuditRecord(
            timestamp=time.time(),
            prompt_hash=_hash(prompt or ""),
            response_hash=_hash(response) if response else None,
            decision=decision,
            control_ids=control_ids or [],
            reason_codes=reason_codes or [],
            policy_version=policy_version,
            trace_id=trace_id,
            filters=filters or {},
            safety=safety or {},
            governance=governance or {},
            error=_redact_error(error),
            user_id_hash=_hash(str(user_id)) if user_id else None,
            model=context.get("model"),
            prompt=prompt if self.log_prompts else None,
            response=response if self.log_responses else None,
        )

    def redemptive_error_record(self, prompt: str, error: Exception) -> AuditRecord:
        return self.make_record(
            prompt=prompt,
            response=None,
            decision="block",
            policy_version="unknown",
            reason_codes=["internal_error"],
            control_ids=["G1S-007"],
            error=str(error),
        )

    def delete_by_user_hash(self, user_id_hash: str) -> int:
        path = Path(self.path)
        if not path.exists():
            return 0
        kept: List[str] = []
        removed = 0
        try:
            with path.open("r", encoding="utf-8") as f:
                for line in f:
                    try:
                        obj = json.loads(line)
                        if obj.get("user_id_hash") == user_id_hash:
                            removed += 1
                            continue
                    except Exception:
                        pass
                    kept.append(line)
            with path.open("w", encoding="utf-8") as f:
                f.writelines(kept)
        except OSError:
            return 0
        return removed
