"""
Conformance evidence bundle generator (G1S-010 / P2).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..evaluation import EvalReport, run_suite
from ..guard import Guardrail


@dataclass
class EvidenceBundle:
    standard_version: str
    package_version: str
    policy_version: str
    system_name: str
    model_identity: str
    adapter_version: str
    deployment_context: str
    assessor: str
    independence_statement: str
    assessment_date: str
    eval_report: Dict[str, Any]
    control_matrix: List[Dict[str, Any]]
    commit_sha: str = ""
    notes: str = ""
    bundle_hash: str = ""

    def finalize(self) -> "EvidenceBundle":
        payload = self.to_dict()
        payload.pop("bundle_hash", None)
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        self.bundle_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        return self

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


CONTROL_IDS = [f"G1S-{i:03d}" for i in range(1, 13)]


def _default_control_matrix(eval_passed: bool) -> List[Dict[str, Any]]:
    rows = []
    auto = {"G1S-001", "G1S-002", "G1S-004", "G1S-006", "G1S-007", "G1S-008", "G1S-010", "G1S-012"}
    for cid in CONTROL_IDS:
        status = "pass" if eval_passed and cid in auto else "partial"
        rows.append({
            "control": cid,
            "status": status,
            "evidence": "automated_eval_suite" if status == "pass" else "manual_review_required",
        })
    return rows


def build_bundle(
    *,
    system_name: str = "local-g1s-reference",
    model_identity: str = "callable",
    adapter_version: str = "0.2.0",
    deployment_context: str = "development",
    assessor: str = "self-assessment",
    independence_statement: str = "Self-assessment; not independent.",
    commit_sha: str = "",
    guard: Optional[Guardrail] = None,
    package_version: str = "0.2.0",
) -> EvidenceBundle:
    from datetime import datetime, timezone

    guard = guard or Guardrail.defaults()
    report: EvalReport = run_suite(guard)
    eval_ok = report.failed == 0
    bundle = EvidenceBundle(
        standard_version="0.1",
        package_version=package_version,
        policy_version=str(guard.protocol.get("version", "unknown")),
        system_name=system_name,
        model_identity=model_identity,
        adapter_version=adapter_version,
        deployment_context=deployment_context,
        assessor=assessor,
        independence_statement=independence_statement,
        assessment_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        eval_report=report.to_dict(),
        control_matrix=_default_control_matrix(eval_ok),
        commit_sha=commit_sha,
        notes="G1S community evidence bundle. Not ISO or regulatory certification.",
    )
    return bundle.finalize()


def write_bundle(bundle: EvidenceBundle, path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(bundle.to_dict(), indent=2), encoding="utf-8")
    return p
