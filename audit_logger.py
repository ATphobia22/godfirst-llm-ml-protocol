import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_PATH = Path(os.getenv("G1P_LOG_PATH", BASE_DIR / "logs" / "audit.jsonl"))


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def log_event(
    intent,
    prompt,
    status,
    model,
    user_id="anonymous",
    safety_flags=None,
    notes="",
    governance_decisions=None,
):
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "user_id": user_id,
        "intent": intent,
        "prompt_hash": _hash(prompt),
        "status": status,
        "model": model,
        "safety_flags": safety_flags or [],
        "governance_decisions": governance_decisions or [],
        "notes": notes,
    }
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
