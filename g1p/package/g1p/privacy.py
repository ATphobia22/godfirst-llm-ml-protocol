"""FTC Amended COPPA Rule (16 CFR Part 312, compliance deadline April 22, 2026) controls."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Mapping, Sequence

# Biometric & government-issued identifiers added to COPPA personal information definition.
BIOMETRIC_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("voiceprint", re.compile(r"(?i)\bvoiceprint|voice\s+template|speaker\s+embedding\b")),
    ("faceprint", re.compile(r"(?i)\bfaceprint|facial\s+template|face\s+geometry|face\s+embedding\b")),
    ("fingerprint", re.compile(r"(?i)\bfingerprint\s+template|biometric\s+scan\b")),
    ("iris_retina", re.compile(r"(?i)\biris\s+scan|retina\s+scan|retinal\s+template\b")),
)

GOV_ID_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ssn", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("passport_ref", re.compile(r"(?i)\bpassport\s*(?:number|no\.?|#)\s*[:=]?\s*[A-Z0-9]{6,9}\b")),
    ("driver_license_ref", re.compile(r"(?i)\bdriver'?s?\s+license\s*(?:number|no\.?|#)\s*[:=]?\s*[A-Z0-9\-]{5,15}\b")),
)


@dataclass(frozen=True)
class ConsentRequest:
    user_age: float | str | None
    purpose: str  # "core_service" | "ai_training" | "third_party_disclosure" | "targeted_advertising"
    contains_biometrics: bool = False
    contains_gov_id: bool = False
    verifiable_parental_consent: bool = False
    separate_ai_training_vpc: bool = False
    separate_third_party_vpc: bool = False
    written_third_party_assurance: bool = False
    retention_days: int | None = None
    max_retention_days: int = 30
    child_age_threshold: int = 13


@dataclass(frozen=True)
class ConsentDecision:
    allowed: bool
    decision: str  # "allow" | "block"
    is_child: bool
    reasons: list[str] = field(default_factory=list)
    required_actions: list[str] = field(default_factory=list)
    regulation: str = "FTC COPPA Rule (16 CFR Part 312, 2025 Amendments)"


def detect_sensitive_identifiers(text: str) -> dict[str, list[str]]:
    """Detect COPPA-expanded biometric and government-issued identifiers in text."""
    biometrics: list[str] = []
    gov_ids: list[str] = []
    for label, pattern in BIOMETRIC_PATTERNS:
        if pattern.search(text):
            biometrics.append(label)
    for label, pattern in GOV_ID_PATTERNS:
        if pattern.search(text):
            gov_ids.append(label)
    return {"biometrics": biometrics, "government_ids": gov_ids}


def evaluate_coppa_consent(req: ConsentRequest) -> ConsentDecision:
    """Enforce separate Verifiable Parental Consent (VPC), retention limits, and vendor assurances."""
    is_child = False
    if req.user_age is not None and req.user_age != "":
        try:
            is_child = float(req.user_age) < req.child_age_threshold
        except (TypeError, ValueError):
            # Fail closed when age is malformed.
            return ConsentDecision(
                allowed=False,
                decision="block",
                is_child=True,
                reasons=["Invalid user_age value; failing closed for child protection."],
                required_actions=["Provide a valid numeric user_age or obtain verifiable parental consent."],
            )

    if not is_child:
        return ConsentDecision(allowed=True, decision="allow", is_child=False)

    reasons: list[str] = []
    actions: list[str] = []
    purpose = req.purpose.strip().lower()

    if not req.verifiable_parental_consent:
        reasons.append("Missing base Verifiable Parental Consent (VPC) for user under 13.")
        actions.append("Obtain verifiable parental consent before collecting or processing child data.")

    if purpose == "ai_training" and not req.separate_ai_training_vpc:
        reasons.append(
            "AI model training is non-integral under amended COPPA and requires separate VPC."
        )
        actions.append("Obtain distinct, separate VPC specifically authorizing AI model training.")

    if purpose in {"third_party_disclosure", "targeted_advertising"}:
        if not req.separate_third_party_vpc:
            reasons.append(
                f"Purpose '{purpose}' requires separate third-party disclosure VPC under amended COPPA."
            )
            actions.append("Obtain distinct VPC for third-party disclosure or targeted advertising.")
        if not req.written_third_party_assurance:
            reasons.append("Missing written third-party data security assurance.")
            actions.append("Collect written security assurance from recipient before disclosing child data.")

    if req.contains_biometrics and not req.verifiable_parental_consent:
        reasons.append("Biometric identifiers (voiceprint, faceprint, etc.) require VPC.")
        actions.append("Exclude biometric identifiers or collect VPC and include in DSAR export/deletion.")

    if req.contains_gov_id and not req.verifiable_parental_consent:
        reasons.append("Government-issued identifiers require VPC under amended COPPA.")
        actions.append("Block collection of government-issued identifiers without VPC.")

    # Indefinite retention is expressly prohibited.
    if req.retention_days is None or req.retention_days <= 0:
        reasons.append("Indefinite or unspecified retention timeframe is prohibited under COPPA.")
        actions.append(f"Set explicit retention_days between 1 and {req.max_retention_days}.")
    elif req.retention_days > req.max_retention_days:
        reasons.append(
            f"Requested retention_days ({req.retention_days}) exceeds policy cap ({req.max_retention_days})."
        )
        actions.append(f"Reduce retention_days to <= {req.max_retention_days} days.")

    if reasons:
        return ConsentDecision(
            allowed=False,
            decision="block",
            is_child=True,
            reasons=reasons,
            required_actions=actions,
        )

    return ConsentDecision(allowed=True, decision="allow", is_child=True)


def evaluate_retention_compliance(
    records: Sequence[Mapping[str, object]],
    *,
    max_retention_days: int = 30,
    now: datetime | None = None,
) -> dict[str, object]:
    """Identify expired records past the configured retention window."""
    reference = now or datetime.now(timezone.utc)
    expired_count = 0
    retained_count = 0
    invalid_timestamps = 0

    for rec in records:
        raw_ts = rec.get("ts") or rec.get("timestamp")
        if not raw_ts:
            invalid_timestamps += 1
            continue
        try:
            ts = datetime.fromisoformat(str(raw_ts).replace("Z", "+00:00"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
        except ValueError:
            invalid_timestamps += 1
            continue
        age_days = (reference - ts).total_seconds() / 86400.0
        if age_days > max_retention_days:
            expired_count += 1
        else:
            retained_count += 1

    return {
        "max_retention_days": max_retention_days,
        "retained_count": retained_count,
        "expired_count": expired_count,
        "invalid_timestamps": invalid_timestamps,
        "compliant": expired_count == 0 and invalid_timestamps == 0,
    }
