"""Deterministic conformance evidence bundle builder and SHA-256 verifier."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Mapping

from ..evaluation import run_eval_suite
from ..normalization import sha256_hex
from ..regulatory import build_compliance_report
from ..version import PROTOCOL_NAME, __version__


def _canonical_json(obj: Mapping[str, Any]) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def build_bundle(manifest: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Generate a deterministic, SHA-256-sealed conformance evidence bundle."""
    eval_result = run_eval_suite()
    compliance = build_compliance_report(manifest)
    payload: dict[str, Any] = {
        "protocol": PROTOCOL_NAME,
        "package_version": __version__,
        "adapter_version": __version__,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "eval_summary": {
            "suite_version": eval_result["suite_version"],
            "total": eval_result["total"],
            "passed": eval_result["passed"],
            "all_passed": eval_result["all_passed"],
        },
        "regulatory_summary": {
            "all_checks_passing": compliance["all_checks_passing"],
            "frameworks_count": compliance["frameworks_count"],
        },
        "certification_eligible": (
            "G1P-Strong"
            if (eval_result["all_passed"] and compliance["all_checks_passing"])
            else "G1P-Basic"
        ),
    }
    bundle_hash = sha256_hex(_canonical_json(payload))
    return {"payload": payload, "bundle_sha256": bundle_hash}


def verify_bundle(bundle: Mapping[str, Any]) -> dict[str, Any]:
    """Verify the SHA-256 integrity seal of a conformance evidence bundle."""
    if not isinstance(bundle, Mapping):
        return {"valid": False, "reason": "bundle_not_object"}
    payload = bundle.get("payload")
    claimed = bundle.get("bundle_sha256")
    if not isinstance(payload, Mapping) or not isinstance(claimed, str):
        return {"valid": False, "reason": "missing_payload_or_hash"}
    recomputed = sha256_hex(_canonical_json(payload))
    if claimed != recomputed:
        return {
            "valid": False,
            "reason": "hash_mismatch",
            "claimed_sha256": claimed,
            "recomputed_sha256": recomputed,
        }
    return {"valid": True, "bundle_sha256": recomputed}
