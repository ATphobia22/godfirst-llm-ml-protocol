"""Unicode normalization, obfuscation stripping, and secret redaction."""
from __future__ import annotations

import hashlib
import re
import unicodedata

# Zero-width, soft-hyphen, BOM, and bidi override characters commonly used to evade filters.
_ZERO_WIDTH_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\u00ad\u034f\u061c]"
)
_MULTISPACE_RE = re.compile(r"\s+")

_SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("api_key", re.compile(r"\b(?:sk|pk|ghp|gho|github_pat|AKIA)[A-Za-z0-9_\-]{12,}\b")),
    ("bearer_token", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9\-._~+/]+=*")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")),
    ("ssn", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("phone", re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")),
)


def normalize_text(text: str) -> str:
    """Normalize text using NFKC, remove zero-width/bidi obfuscation, and collapse whitespace."""
    if not isinstance(text, str):
        text = str(text)
    normalized = unicodedata.normalize("NFKC", text)
    cleaned = _ZERO_WIDTH_RE.sub("", normalized)
    return _MULTISPACE_RE.sub(" ", cleaned).strip()


def normalize_for_match(text: str) -> str:
    """Return lowercase normalized text suitable for word-boundary matching."""
    return normalize_text(text).lower()


def sha256_hex(value: str) -> str:
    """Return lowercase SHA-256 hex digest of UTF-8 encoded string."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def hash_user_id(user_id: str | None) -> str:
    """Return privacy-preserving SHA-256 hash of a user identifier."""
    if not user_id:
        return sha256_hex("anonymous")
    return sha256_hex(str(user_id).strip())


def redact_secrets(text: str, max_length: int = 512) -> str:
    """Redact credentials and sensitive PII before truncation."""
    redacted = text
    for label, pattern in _SECRET_PATTERNS:
        redacted = pattern.sub(f"[REDACTED_{label.upper()}]", redacted)
    if len(redacted) > max_length:
        return redacted[:max_length] + "...[truncated]"
    return redacted
