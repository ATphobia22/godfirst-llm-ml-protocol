"""
Audit logging and redemptive error handling.
"""

import hashlib
import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class AuditRecord:
    timestamp: float
    prompt: str
    response: Optional[str]
    filters: Dict[str, Any]
    safety: Dict[str, Any]
    governance: Dict[str, Any]
    error: Optional[str] = None
    user_id: Optional[str] = None
    model: Optional[str] = None


class AuditLogger:
    def __init__(self, config: Dict[str, Any]):
        self.config = config or {}
        storage = self.config.get("storage", {})
        self.enabled = self.config.get("enabled", True)
        self.path = storage.get("path", "logs/audit.jsonl")
        self.log_prompts = self.config.get("log_prompts", True)

    def log(self, record: AuditRecord) -> None:
        if not self.enabled:
            return
        payload = asdict(record)
        raw_prompt = payload.get("prompt") or ""
        payload["prompt_hash"] = hashlib.sha256(raw_prompt.encode("utf-8")).hexdigest()
        if not self.log_prompts:
            payload["prompt"] = None
        path = Path(self.path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")

    def redemptive_error_record(self, prompt: str, error: Exception) -> AuditRecord:
        return AuditRecord(
            timestamp=time.time(),
            prompt=prompt,
            response=None,
            filters={},
            safety={},
            governance={},
            error=str(error),
        )
