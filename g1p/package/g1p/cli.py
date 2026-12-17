"""Unified CLI router for G1P v1.0.0."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .audit import verify_chain
from .badges import generate_badge_svg
from .conformance.cli import main as conformance_main
from .evaluation import run_eval_suite
from .guard import Guardrail
from .privacy import ConsentRequest
from .regulatory import build_compliance_report, render_compliance_markdown
from .server import run_server
from .version import __version__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="g1p", description="GodFirst LLM/ML Protocol (G1P) CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("version", help="Print protocol version")

    p_check = sub.add_parser("check", help="Evaluate text safety")
    p_check.add_argument("text")
    p_check.add_argument("--youth-mode", choices=["standard", "strict"], default="standard")
    p_check.add_argument("--user-age", default=None)

    p_serve = sub.add_parser("serve", help="Run unified HTTP server")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8081)
    p_serve.add_argument("--manifest", default=None)

    p_eval = sub.add_parser("eval", help="Run 20-case evaluation harness")
    p_eval.add_argument("--strict", action="store_true")

    p_conf = sub.add_parser("conformance", help="Generate or verify conformance bundle")
    p_conf.add_argument("--output", default=None)
    p_conf.add_argument("--verify", default=None)

    p_audit = sub.add_parser("audit-verify", help="Verify SHA-256 hash chain of JSONL audit log")
    p_audit.add_argument("path")

    p_comp = sub.add_parser("compliance", help="Generate 2026 regulatory readiness report")
    p_comp.add_argument("--manifest", default=None)
    p_comp.add_argument("--format", choices=["json", "markdown"], default="json")

    p_consent = sub.add_parser("consent-check", help="Check FTC COPPA 2026 consent requirements")
    p_consent.add_argument("--age", required=True)
    p_consent.add_argument("--purpose", default="ai_training")
    p_consent.add_argument("--vpc", action="store_true")
    p_consent.add_argument("--separate-ai-vpc", action="store_true")
    p_consent.add_argument("--retention-days", type=int, default=30)

    p_mark = sub.add_parser("transparency-mark", help="Generate EU AI Act Art. 50 provenance mark")
    p_mark.add_argument("content")
    p_mark.add_argument("--model-id", default="unspecified-model")
    p_mark.add_argument("--synthetic", action="store_true")

    p_admt = sub.add_parser("admt-assess", help="Assess Colorado SB26-189 consequential ADMT decision")
    p_admt.add_argument("domain")
    p_admt.add_argument("--notice", action="store_true")
    p_admt.add_argument("--human-review", action="store_true")
    p_admt.add_argument("--approved", action="store_true")
    p_admt.add_argument("--opt-out", action="store_true")

    p_badge = sub.add_parser("badge", help="Generate XSS-safe SVG badge")
    p_badge.add_argument("--level", default="G1P-Strong")
    p_badge.add_argument("--output", default=None)

    args = parser.parse_args(argv)

    if args.command == "version":
        print(__version__)
        return 0

    if args.command == "check":
        guard = Guardrail.defaults(audit_enabled=False)
        ctx = {"youth_mode": args.youth_mode}
        if args.user_age is not None:
            ctx["user_age"] = args.user_age
        res = guard.check(args.text, ctx)
        print(json.dumps(res.to_dict(), indent=2))
        return 0 if res.allowed else 2

    if args.command == "serve":
        run_server(host=args.host, port=args.port, manifest_path=args.manifest)
        return 0

    if args.command == "eval":
        res = run_eval_suite()
        print(json.dumps(res, indent=2))
        return 0 if (res["all_passed"] or not args.strict) else 1

    if args.command == "conformance":
        c_args: list[str] = []
        if args.output:
            c_args.extend(["--output", args.output])
        if args.verify:
            c_args.extend(["--verify", args.verify])
        return conformance_main(c_args)

    if args.command == "audit-verify":
        res = verify_chain(args.path)
        print(json.dumps(res, indent=2))
        return 0 if res.get("valid") else 2

    if args.command == "compliance":
        guard = Guardrail.from_manifest(args.manifest) if args.manifest else Guardrail.defaults(audit_enabled=False)
        report = build_compliance_report(guard.manifest)
        if args.format == "markdown":
            print(render_compliance_markdown(report))
        else:
            print(json.dumps(report, indent=2))
        return 0 if report["all_checks_passing"] else 1

    if args.command == "consent-check":
        guard = Guardrail.defaults(audit_enabled=False)
        dec = guard.evaluate_consent(
            ConsentRequest(
                user_age=args.age,
                purpose=args.purpose,
                verifiable_parental_consent=args.vpc,
                separate_ai_training_vpc=args.separate_ai_vpc,
                retention_days=args.retention_days,
            )
        )
        print(json.dumps({"allowed": dec.allowed, "decision": dec.decision, "reasons": dec.reasons}, indent=2))
        return 0 if dec.allowed else 2

    if args.command == "transparency-mark":
        guard = Guardrail.defaults(audit_enabled=False)
        print(json.dumps(guard.mark_transparency(args.content, model_id=args.model_id, synthetic_media=args.synthetic), indent=2))
        return 0

    if args.command == "admt-assess":
        guard = Guardrail.defaults(audit_enabled=False)
        res = guard.assess_admt(
            args.domain,
            consumer_notice_provided=args.notice,
            human_review_available=args.human_review,
            human_reviewer_approved=args.approved,
            opt_out_offered=args.opt_out,
        )
        print(json.dumps({"decision": res.decision, "missing_controls": res.missing_controls}, indent=2))
        return 0 if res.decision == "allow" else 2

    if args.command == "badge":
        svg = generate_badge_svg(args.level)
        if args.output:
            out = Path(args.output)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(svg, encoding="utf-8")
            print(f"Wrote SVG badge to {out}")
        else:
            print(svg, end="")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
