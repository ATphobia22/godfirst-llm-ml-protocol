"""Safe HTTP/HTTPS-only OpenAI-compatible adapter with call-time environment resolution."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from typing import Any


def validate_endpoint_url(url: str) -> str:
    """Allow only http:// and https:// URLs to prevent file:// or gopher:// SSRF."""
    parsed = urllib.parse.urlparse(url.strip())
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Unsupported or invalid endpoint URL scheme: '{parsed.scheme}'")
    return url.strip()


def resolve_provider_base_url(provider: str) -> str:
    """Resolve provider base URL at call time (never stale import-time env read)."""
    key = provider.strip().lower()
    if key == "openai":
        return validate_endpoint_url(os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    if key == "azure":
        azure_url = os.getenv("AZURE_OPENAI_BASE_URL", "")
        if not azure_url:
            raise ValueError("AZURE_OPENAI_BASE_URL environment variable is not set.")
        return validate_endpoint_url(azure_url)
    if key == "local":
        return validate_endpoint_url(os.getenv("G1P_LOCAL_LLM_URL", "http://127.0.0.1:11434/v1"))
    return validate_endpoint_url(provider)


def post_json_chat_completion(
    endpoint_url: str,
    payload: dict[str, Any],
    *,
    api_key: str | None = None,
    timeout: float = 15.0,
) -> dict[str, Any]:
    """Perform a validated HTTP/HTTPS POST request returning parsed JSON."""
    safe_url = validate_endpoint_url(endpoint_url)
    body = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(safe_url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - scheme validated above
        return json.loads(resp.read().decode("utf-8"))
