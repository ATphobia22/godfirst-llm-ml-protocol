"""Unified zero-dependency stdlib HTTP server exposing all 19 G1P v1.0.0 routes."""
from __future__ import annotations

import argparse
import hmac
import json
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .api import ActionRequest
from .audit import verify_chain
from .conformance.bundle import build_bundle, verify_bundle
from .evaluation import run_eval_suite
from .guard import Guardrail
from .normalization import hash_user_id
from .privacy import ConsentRequest
from .regulatory import REGULATORY_CROSSWALK
from .version import __version__

MAX_BODY_BYTES = 1024 * 1024  # 1 MiB


def create_handler(
    guard: Guardrail,
    audit_token: str | None = None,
    cors_origins: list[str] | None = None,
):
    configured_origins = cors_origins if cors_origins is not None else os.getenv("G1P_CORS_ORIGINS", "").split(",")
    allowed_origins = {origin.strip().rstrip("/") for origin in configured_origins if origin.strip() and origin.strip() != "*"}

    class G1PRequestHandler(BaseHTTPRequestHandler):
        server_version = f"G1P/{__version__}"

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return  # Suppress noisy default stderr logging; structured audit handles events.

        def _send_json(
            self,
            status: int,
            payload: dict[str, Any],
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            raw = json.dumps(payload, ensure_ascii=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            origin = self.headers.get("Origin", "").rstrip("/")
            if origin in allowed_origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length_hdr = self.headers.get("Content-Length")
            if not length_hdr:
                return {}
            length = int(length_hdr)
            if length < 0 or length > MAX_BODY_BYTES:
                raise ValueError("request_body_too_large")
            raw = self.rfile.read(length)
            if not raw:
                return {}
            parsed = json.loads(raw.decode("utf-8"))
            if not isinstance(parsed, dict):
                raise ValueError("json_object_required")
            return parsed

        def _require_audit_auth(self) -> bool:
            token = audit_token if audit_token is not None else os.getenv("G1P_AUDIT_API_TOKEN", "")
            if not token:
                self._send_json(403, {"error": "audit_token_not_configured"})
                return False
            auth_hdr = self.headers.get("Authorization", "")
            if not auth_hdr.startswith("Bearer "):
                self._send_json(401, {"error": "missing_bearer_token"})
                return False
            supplied = auth_hdr[7:].strip()
            if not hmac.compare_digest(supplied, token):
                self._send_json(403, {"error": "invalid_bearer_token"})
                return False
            return True

        def do_OPTIONS(self) -> None:  # noqa: N802
            origin = self.headers.get("Origin", "").rstrip("/")
            if not origin or origin not in allowed_origins:
                self._send_json(403, {"error": "cors_origin_not_allowed"})
                return
            requested_method = self.headers.get("Access-Control-Request-Method", "").upper()
            if requested_method not in {"GET", "POST"}:
                self._send_json(405, {"error": "cors_method_not_allowed"})
                return
            requested_headers = {
                header.strip().lower()
                for header in self.headers.get("Access-Control-Request-Headers", "").split(",")
                if header.strip()
            }
            if not requested_headers.issubset({"authorization", "content-type"}):
                self._send_json(403, {"error": "cors_headers_not_allowed"})
                return
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
            self.send_header("Access-Control-Max-Age", "600")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            if path == "/health":
                self._send_json(200, {"status": "ok", "protocol": "G1P", "version": __version__})
                return
            if path == "/ready":
                self._send_json(200, {"ready": True, "version": __version__})
                return
            if path == "/g1p/manifest":
                self._send_json(200, guard.manifest)
                return
            if path == "/g1p/policies":
                self._send_json(200, {"rules": guard.manifest.get("governance", {}).get("rules", [])})
                return
            if path == "/g1p/capabilities":
                self._send_json(
                    200,
                    {
                        "version": __version__,
                        "zero_dependencies": True,
                        "routes": [
                            "GET /health",
                            "GET /ready",
                            "GET /g1p/manifest",
                            "GET /g1p/policies",
                            "GET /g1p/capabilities",
                            "GET /g1p/eval",
                            "GET /g1p/conformance/bundle",
                            "GET /g1p/compliance/report",
                            "GET /g1p/compliance/crosswalk",
                            "GET /g1p/audit",
                            "GET /g1p/audit/verify",
                            "POST /g1p/check",
                            "POST /g1p/screen-fields",
                            "POST /g1p/authorize-action",
                            "POST /g1p/consent/check",
                            "POST /g1p/transparency/mark",
                            "POST /g1p/admt/assess",
                            "POST /g1p/conformance/verify",
                            "POST /g1p/dsar/delete",
                        ],
                    },
                )
                return
            if path == "/g1p/eval":
                self._send_json(200, run_eval_suite())
                return
            if path == "/g1p/conformance/bundle":
                self._send_json(200, build_bundle(guard.manifest))
                return
            if path == "/g1p/compliance/report":
                self._send_json(200, guard.compliance_report())
                return
            if path == "/g1p/compliance/crosswalk":
                self._send_json(200, {"crosswalk": [c.to_dict() for c in REGULATORY_CROSSWALK]})
                return
            if path == "/g1p/audit":
                if not self._require_audit_auth():
                    return
                uid_hash = qs.get("user_id_hash", [None])[0]
                if not uid_hash and "user_id" in qs:
                    uid_hash = hash_user_id(qs["user_id"][0])
                if not uid_hash:
                    self._send_json(400, {"error": "user_id_or_user_id_hash_required"})
                    return
                entries = guard.audit_logger.query_by_user_hash(uid_hash)
                self._send_json(200, {"user_id_hash": uid_hash, "count": len(entries), "entries": entries})
                return
            if path == "/g1p/audit/verify":
                if not self._require_audit_auth():
                    return
                res = verify_chain(guard.audit_logger.path)
                self._send_json(200 if res.get("valid") else 409, res)
                return

            self._send_json(404, {"error": "not_found", "path": path})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path
            try:
                body = self._read_json()
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            except json.JSONDecodeError:
                self._send_json(400, {"error": "invalid_json"})
                return

            if path == "/g1p/check":
                res = guard.check(
                    str(body.get("text", "")),
                    body.get("context"),
                    user_id=body.get("user_id"),
                )
                self._send_json(200, res.to_dict())
                return
            if path == "/g1p/screen-fields":
                fields = body.get("fields", {})
                if not isinstance(fields, dict):
                    self._send_json(400, {"error": "fields_must_be_object"})
                    return
                self._send_json(
                    200,
                    guard.screen_fields(fields, body.get("context"), user_id=body.get("user_id")),
                )
                return
            if path == "/g1p/authorize-action":
                req = ActionRequest(
                    tool_name=str(body.get("tool_name", "")),
                    scopes=list(body.get("scopes", [])),
                    estimated_usage=dict(body.get("estimated_usage", {})),
                    user_id=body.get("user_id"),
                    human_approved=bool(body.get("human_approved", False)),
                )
                self._send_json(200, guard.authorize_action(req).to_dict())
                return
            if path == "/g1p/consent/check":
                req = ConsentRequest(
                    user_age=body.get("user_age"),
                    purpose=str(body.get("purpose", "core_service")),
                    contains_biometrics=bool(body.get("contains_biometrics", False)),
                    contains_gov_id=bool(body.get("contains_gov_id", False)),
                    verifiable_parental_consent=bool(body.get("verifiable_parental_consent", False)),
                    separate_ai_training_vpc=bool(body.get("separate_ai_training_vpc", False)),
                    separate_third_party_vpc=bool(body.get("separate_third_party_vpc", False)),
                    written_third_party_assurance=bool(body.get("written_third_party_assurance", False)),
                    retention_days=body.get("retention_days"),
                )
                dec = guard.evaluate_consent(req, user_id=body.get("user_id"))
                self._send_json(
                    200,
                    {
                        "allowed": dec.allowed,
                        "decision": dec.decision,
                        "is_child": dec.is_child,
                        "reasons": dec.reasons,
                        "required_actions": dec.required_actions,
                        "regulation": dec.regulation,
                    },
                )
                return
            if path == "/g1p/transparency/mark":
                res = guard.mark_transparency(
                    str(body.get("content", "")),
                    model_id=str(body.get("model_id", "unspecified-model")),
                    content_type=str(body.get("content_type", "text/plain")),
                    synthetic_media=bool(body.get("synthetic_media", False)),
                )
                self._send_json(200, res, extra_headers=res["http_headers"])
                return
            if path == "/g1p/admt/assess":
                res = guard.assess_admt(
                    str(body.get("domain", "")),
                    consumer_notice_provided=bool(body.get("consumer_notice_provided", False)),
                    human_review_available=bool(body.get("human_review_available", False)),
                    human_reviewer_approved=bool(body.get("human_reviewer_approved", False)),
                    opt_out_offered=bool(body.get("opt_out_offered", False)),
                    user_id=body.get("user_id"),
                )
                self._send_json(
                    200,
                    {
                        "is_consequential": res.is_consequential,
                        "domain": res.domain,
                        "decision": res.decision,
                        "consumer_notice_required": res.consumer_notice_required,
                        "human_review_required": res.human_review_required,
                        "opt_out_available": res.opt_out_available,
                        "missing_controls": res.missing_controls,
                        "regulation": res.regulation,
                    },
                )
                return
            if path == "/g1p/conformance/verify":
                res = verify_bundle(body)
                self._send_json(200 if res.get("valid") else 400, res)
                return
            if path == "/g1p/dsar/delete":
                if not self._require_audit_auth():
                    return
                uid_hash = body.get("user_id_hash")
                if not uid_hash and body.get("user_id"):
                    uid_hash = hash_user_id(str(body["user_id"]))
                if not uid_hash:
                    self._send_json(400, {"error": "user_id_or_user_id_hash_required"})
                    return
                removed = guard.audit_logger.delete_by_user_hash(str(uid_hash))
                self._send_json(200, {"deleted_records": removed, "user_id_hash": uid_hash})
                return

            self._send_json(404, {"error": "not_found", "path": path})

    return G1PRequestHandler


def run_server(
    host: str = "127.0.0.1",
    port: int = 8081,
    manifest_path: str | Path | None = None,
    audit_token: str | None = None,
) -> None:
    guard = Guardrail.from_manifest(manifest_path) if manifest_path else Guardrail.defaults()
    httpd = ThreadingHTTPServer((host, port), create_handler(guard, audit_token=audit_token))

    def _handle_stop(signum: int, _frame: Any) -> None:
        del signum
        httpd.shutdown()

    signal.signal(signal.SIGTERM, _handle_stop)
    signal.signal(signal.SIGINT, _handle_stop)
    print(f"G1P v{__version__} server listening on http://{host}:{port}", flush=True)
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run unified G1P HTTP server")
    parser.add_argument("--host", default=os.getenv("G1P_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("G1P_PORT", "8081")))
    parser.add_argument("--manifest", default=os.getenv("G1P_MANIFEST"))
    args = parser.parse_args(argv)
    manifest = args.manifest if args.manifest and Path(args.manifest).exists() else None
    run_server(host=args.host, port=args.port, manifest_path=manifest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
