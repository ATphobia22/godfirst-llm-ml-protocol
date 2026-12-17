"""Strict schema validation for G1P v1.0.0 JSON runtime manifests."""
from __future__ import annotations

from typing import Any, Mapping


class ManifestValidationError(ValueError):
    """Raised when a G1P manifest fails schema validation."""


def validate_manifest(data: Mapping[str, Any]) -> list[str]:
    """Return a list of validation errors (empty list means valid)."""
    errors: list[str] = []
    if not isinstance(data, Mapping):
        return ["Manifest root must be a JSON object."]

    version = data.get("version")
    if not isinstance(version, str) or not version.strip():
        errors.append("'version' must be a non-empty string.")

    safety = data.get("safety")
    if safety is not None:
        if not isinstance(safety, Mapping):
            errors.append("'safety' must be an object.")
        else:
            for key in ("enabled", "block_prompt_injection"):
                if key in safety and not isinstance(safety[key], bool):
                    errors.append(f"'safety.{key}' must be a boolean.")

    audit = data.get("audit")
    if audit is not None:
        if not isinstance(audit, Mapping):
            errors.append("'audit' must be an object.")
        else:
            for key in ("enabled", "log_prompts", "log_responses", "hash_chain"):
                if key in audit and not isinstance(audit[key], bool):
                    errors.append(f"'audit.{key}' must be a boolean.")
            if "retention_days" in audit:
                rd = audit["retention_days"]
                if not isinstance(rd, int) or isinstance(rd, bool) or rd < 0:
                    errors.append("'audit.retention_days' must be a non-negative integer.")

    filters = data.get("filters")
    if filters is not None:
        if not isinstance(filters, Mapping):
            errors.append("'filters' must be an object.")
        elif "pipeline" in filters:
            pipeline = filters["pipeline"]
            if not isinstance(pipeline, list) or not all(isinstance(x, str) and x for x in pipeline):
                errors.append("'filters.pipeline' must be a list of non-empty strings.")

    governance = data.get("governance")
    if governance is not None:
        if not isinstance(governance, Mapping):
            errors.append("'governance' must be an object.")
        elif "rules" in governance:
            rules = governance["rules"]
            if not isinstance(rules, list):
                errors.append("'governance.rules' must be a list.")
            else:
                for idx, rule in enumerate(rules):
                    if not isinstance(rule, Mapping) or not isinstance(rule.get("id"), str):
                        errors.append(f"'governance.rules[{idx}]' must be an object with string 'id'.")

    coppa = data.get("coppa")
    if coppa is not None:
        if not isinstance(coppa, Mapping):
            errors.append("'coppa' must be an object.")
        else:
            max_days = coppa.get("max_retention_days_child_data")
            if max_days is not None and (
                not isinstance(max_days, int) or isinstance(max_days, bool) or max_days <= 0
            ):
                errors.append("'coppa.max_retention_days_child_data' must be a positive integer.")

    tools = data.get("tools")
    if tools is not None:
        if not isinstance(tools, Mapping):
            errors.append("'tools' must be an object.")
        else:
            for tool_name, spec in tools.items():
                if not isinstance(spec, Mapping):
                    errors.append(f"'tools.{tool_name}' must be an object.")
                    continue
                if "allowed" in spec and not isinstance(spec["allowed"], bool):
                    errors.append(f"'tools.{tool_name}.allowed' must be a boolean.")
                if "scopes" in spec and (
                    not isinstance(spec["scopes"], list)
                    or not all(isinstance(s, str) for s in spec["scopes"])
                ):
                    errors.append(f"'tools.{tool_name}.scopes' must be a list of strings.")
                budget = spec.get("resource_budget")
                if budget is not None:
                    if not isinstance(budget, Mapping):
                        errors.append(f"'tools.{tool_name}.resource_budget' must be an object.")
                    else:
                        for bkey, bval in budget.items():
                            if isinstance(bval, bool) or not isinstance(bval, (int, float)) or bval < 0:
                                errors.append(
                                    f"'tools.{tool_name}.resource_budget.{bkey}' must be a non-negative number."
                                )

    return errors


def require_valid_manifest(data: Mapping[str, Any]) -> Mapping[str, Any]:
    errors = validate_manifest(data)
    if errors:
        raise ManifestValidationError("Invalid G1P manifest: " + "; ".join(errors))
    return data
