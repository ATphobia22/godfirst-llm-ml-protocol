"""Privacy-by-default, tamper-evident SHA-256 hash-chained JSONL AuditLogger."""
from __future__ import annotations

import json
import os
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .normalization import hash_user_id, redact_secrets, sha256_hex
from .version import POLICY_VERSION_DEFAULT

GENESIS_HASH = "0" * 64


def _canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _compute_record_hash(record_without_hash: dict[str, Any]) -> str:
    return sha256_hex(_canonical_json(record_without_hash))


def verify_chain(path: str | Path) -> dict[str, Any]:
    """Verify SHA-256 hash chain integrity of a JSONL audit log."""
    log_path = Path(path)
    if not log_path.exists():
        return {"valid": False, "reason": "file_not_found", "records_checked": 0}

    expected_prev = GENESIS_HASH
    checked = 0
    with log_path.open("r", encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, start=1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                entry = json.loads(raw)
            except json.JSONDecodeError:
                return {
                    "valid": False,
                    "reason": "invalid_json",
                    "line": line_no,
                    "records_checked": checked,
                }
            prev_hash = entry.get("prev_hash")
            recorded_hash = entry.get("record_hash")
            if prev_hash != expected_prev:
                return {
                    "valid": False,
                    "reason": "prev_hash_mismatch",
                    "line": line_no,
                    "records_checked": checked,
                }
            body = {k: v for k, v in entry.items() if k != "record_hash"}
            recomputed = _compute_record_hash(body)
            if recorded_hash != recomputed:
                return {
                    "valid": False,
                    "reason": "record_hash_mismatch",
                    "line": line_no,
                    "records_checked": checked,
                }
            expected_prev = recorded_hash
            checked += 1

    return {"valid": True, "records_checked": checked, "head_hash": expected_prev}


class AuditLogger:
    """Thread-safe JSONL audit logger with SHA-256 hash chaining and atomic DSAR deletion."""

    def __init__(
        self,
        path: str | Path = "logs/audit.jsonl",
        *,
        enabled: bool = True,
        log_prompts: bool = False,
        log_responses: bool = False,
        hash_chain: bool = True,
        policy_version: str = POLICY_VERSION_DEFAULT,
    ) -> None:
        self.path = Path(path)
        self.enabled = bool(enabled)
        self.log_prompts = bool(log_prompts)
        self.log_responses = bool(log_responses)
        self.hash_chain = bool(hash_chain)
        self.policy_version = str(policy_version)
        self._lock = threading.Lock()

    def _last_hash(self) -> str:
        if not self.path.exists():
            return GENESIS_HASH
        last_line = ""
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                stripped = line.strip()
                if stripped:
                    last_line = stripped
        if not last_line:
            return GENESIS_HASH
        try:
            return str(json.loads(last_line).get("record_hash", GENESIS_HASH))
        except json.JSONDecodeError:
            return GENESIS_HASH

    def log_event(
        self,
        event_type: str,
        *,
        user_id: str | None = None,
        decision: str = "allow",
        flags: list[str] | None = None,
        reasons: list[str] | None = None,
        prompt: str | None = None,
        response: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        if not self.enabled:
            return None

        entry: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "policy_version": self.policy_version,
            "user_id_hash": hash_user_id(user_id),
            "decision": decision,
            "flags": list(flags or []),
            "reasons": [redact_secrets(str(r)) for r in (reasons or [])],
            "metadata": metadata or {},
        }
        if self.log_prompts and prompt is not None:
            entry["prompt_redacted"] = redact_secrets(prompt)
        if self.log_responses and response is not None:
            entry["response_redacted"] = redact_secrets(response)

        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.hash_chain:
                entry["prev_hash"] = self._last_hash()
                entry["record_hash"] = _compute_record_hash(entry)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(_canonical_json(entry) + "\n")
        return entry

    def redemptive_error_record(self, error: Exception | str, user_id: str | None = None) -> dict[str, Any] | None:
        """Record a redacted error event using the active policy_version."""
        return self.log_event(
            "error",
            user_id=user_id,
            decision="block",
            reasons=[redact_secrets(str(error))],
        )

    def query_by_user_hash(self, user_id_hash: str) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        matches: list[dict[str, Any]] = []
        with self._lock, self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    entry = json.loads(stripped)
                except json.JSONDecodeError:
                    continue
                if entry.get("user_id_hash") == user_id_hash:
                    matches.append(entry)
        return matches

    def delete_by_user_hash(self, user_id_hash: str) -> int:
        """Atomically delete all records matching user_id_hash and re-chain remaining entries."""
        if not self.path.exists():
            return 0
        removed = 0
        kept: list[dict[str, Any]] = []
        with self._lock:
            with self.path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    stripped = line.strip()
                    if not stripped:
                        continue
                    try:
                        entry = json.loads(stripped)
                    except json.JSONDecodeError:
                        continue
                    if entry.get("user_id_hash") == user_id_hash:
                        removed += 1
                    else:
                        kept.append(entry)

            # Re-chain remaining entries cleanly so verify_chain() remains valid post-DSAR deletion.
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp_name = tempfile.mkstemp(prefix=".g1p_audit_", dir=str(self.path.parent))
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                    prev_hash = GENESIS_HASH
                    for entry in kept:
                        if self.hash_chain:
                            body = {k: v for k, v in entry.items() if k not in {"prev_hash", "record_hash"}}
                            body["prev_hash"] = prev_hash
                            body["record_hash"] = _compute_record_hash(body)
                            prev_hash = body["record_hash"]
                            tmp_file.write(_canonical_json(body) + "\n")
                        else:
                            tmp_file.write(_canonical_json(entry) + "\n")
                os.replace(tmp_name, self.path)
            except Exception:
                if os.path.exists(tmp_name):
                    os.unlink(tmp_name)
                raise
        return removed
