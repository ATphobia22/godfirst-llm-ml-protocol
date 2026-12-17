"""EU AI Act Article 50 Transparency & Machine-Readable Provenance Marking (in force Aug 2, 2026)."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any

from .normalization import sha256_hex
from .version import PROTOCOL_NAME, __version__


@dataclass(frozen=True)
class ProvenanceMark:
    standard: str
    protocol: str
    protocol_version: str
    ai_generated: bool
    synthetic_media: bool
    content_type: str
    content_sha256: str
    model_id: str
    disclosure_text: str
    generated_at: str
    regulation: str = "EU AI Act Regulation (EU) 2024/1689 Art. 50"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def create_transparency_mark(
    content: str,
    *,
    model_id: str = "unspecified-model",
    content_type: str = "text/plain",
    synthetic_media: bool = False,
    ai_disclosure_text: str | None = None,
) -> dict[str, Any]:
    """Emit machine-readable provenance metadata and user-facing AI disclosure."""
    disclosure = (
        ai_disclosure_text
        or f"You are interacting with an AI system governed by {PROTOCOL_NAME} v{__version__}."
    )
    if synthetic_media:
        disclosure = f"[AI-GENERATED / SYNTHETIC CONTENT] {disclosure}"

    content_hash = sha256_hex(content)
    mark = ProvenanceMark(
        standard="g1p-sha256-provenance-v1",
        protocol=PROTOCOL_NAME,
        protocol_version=__version__,
        ai_generated=True,
        synthetic_media=bool(synthetic_media),
        content_type=content_type,
        content_sha256=content_hash,
        model_id=model_id,
        disclosure_text=disclosure,
        generated_at=datetime.now(timezone.utc).isoformat(),
    )
    return {
        "disclosure_banner": disclosure,
        "http_headers": {
            "X-G1P-AI-Generated": "true",
            "X-G1P-Synthetic-Media": "true" if synthetic_media else "false",
            "X-G1P-Provenance-SHA256": content_hash,
            "X-G1P-Protocol-Version": __version__,
        },
        "provenance_mark": mark.to_dict(),
    }


def verify_transparency_mark(content: str, mark: dict[str, Any]) -> bool:
    """Verify that content matches the SHA-256 hash recorded in a ProvenanceMark."""
    expected = str(mark.get("content_sha256", "")).strip().lower()
    if not expected or len(expected) != 64:
        return False
    return sha256_hex(content) == expected
