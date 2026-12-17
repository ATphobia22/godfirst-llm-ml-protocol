import os

from anthropic import Anthropic
from openai import OpenAI

from audit_logger import log_event
from truth_guard import apply_truth_guard
from youth_shield import run_youth_shield, sanitise_output

_openai_client = None
_claude_client = None


def _get_openai_client() -> OpenAI:
    global _openai_client
    if _openai_client is None:
        _openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _openai_client


def _get_claude_client() -> Anthropic:
    global _claude_client
    if _claude_client is None:
        _claude_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    return _claude_client


def call_model(prompt, model, user_id="anonymous", likely_minor=True):
    shield = run_youth_shield(prompt, likely_minor)
    if not shield.allowed:
        log_event(
            "blocked_child_protection",
            prompt,
            "blocked",
            model,
            user_id,
            shield.flags,
            governance_decisions=["enforce_strict_safety"],
        )
        return shield.message_to_user

    safe_prompt = shield.safe_prompt
    try:
        if model == "gpt-4o-mini":
            resp = _get_openai_client().chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": safe_prompt}],
            )
            raw = resp.choices[0].message.content or ""
        elif isinstance(model, str) and model.startswith("claude-"):
            msg = _get_claude_client().messages.create(
                model=model,
                max_tokens=800,
                messages=[{"role": "user", "content": safe_prompt}],
            )
            raw = msg.content[0].text
        else:
            raise ValueError(f"Unsupported model: {model}")

        guarded = apply_truth_guard(sanitise_output(raw))
        log_event(
            "model_call",
            prompt,
            "success",
            model,
            user_id,
            shield.flags + guarded.flags,
        )
        return guarded.output
    except Exception as e:
        log_event("model_call", prompt, "error", model, user_id, notes=str(e))
        return "An error occurred."
