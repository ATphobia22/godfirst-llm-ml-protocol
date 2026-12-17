"""
Backends for any model brand.

The guardrail never imports a vendor SDK. OpenAI-compatible hosts
(OpenAI, Azure, Groq, Together, Fireworks, OpenRouter, Ollama, vLLM,
LM Studio, xAI, DeepSeek, Mistral, and others) share one adapter.
Anything else is a Python callable or `http_json`.
"""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Callable, Mapping

OPENAI_COMPATIBLE_BASE_URLS = {
    "openai": "https://api.openai.com/v1",
    "azure": os.getenv("AZURE_OPENAI_BASE_URL", ""),
    "groq": "https://api.groq.com/openai/v1",
    "together": "https://api.together.xyz/v1",
    "fireworks": "https://api.fireworks.ai/inference/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "ollama": "http://127.0.0.1:11434/v1",
    "vllm": "http://127.0.0.1:8000/v1",
    "lmstudio": "http://127.0.0.1:1234/v1",
    "xai": "https://api.x.ai/v1",
    "deepseek": "https://api.deepseek.com/v1",
    "mistral": "https://api.mistral.ai/v1",
}


def _post_json(url: str, body: Mapping[str, Any], headers: Mapping[str, str], timeout: int) -> Any:
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", **dict(headers)},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def openai_compatible(
    *,
    model: str,
    base_url: str | None = None,
    api_key: str | None = None,
    api_key_env: str = "OPENAI_API_KEY",
    timeout: int = 60,
    transport: Callable[[Mapping[str, Any]], str] | None = None,
) -> Callable[[str], str]:
    """Chat-completions client. `model` is whatever that host calls the model."""
    root = (base_url or os.getenv("OPENAI_BASE_URL") or OPENAI_COMPATIBLE_BASE_URLS["openai"]).rstrip("/")

    def backend(prompt: str) -> str:
        payload = {
            "model": model,
            "base_url": root,
            "prompt": prompt,
            "api_key_env": api_key_env,
        }
        if transport is not None:
            return transport(payload)
        key = api_key if api_key is not None else os.getenv(api_key_env, "")
        data = _post_json(
            root + "/chat/completions",
            {"model": model, "messages": [{"role": "user", "content": prompt}]},
            {"Authorization": f"Bearer {key}"},
            timeout,
        )
        return data["choices"][0]["message"].get("content") or ""

    return backend


def anthropic_messages(
    *,
    model: str,
    api_key: str | None = None,
    base_url: str | None = None,
    max_tokens: int = 800,
    timeout: int = 60,
    transport: Callable[[Mapping[str, Any]], str] | None = None,
) -> Callable[[str], str]:
    root = (base_url or os.getenv("ANTHROPIC_BASE_URL") or "https://api.anthropic.com").rstrip("/")

    def backend(prompt: str) -> str:
        payload = {"model": model, "base_url": root, "prompt": prompt}
        if transport is not None:
            return transport(payload)
        key = api_key if api_key is not None else os.getenv("ANTHROPIC_API_KEY", "")
        data = _post_json(
            root + "/v1/messages",
            {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]},
            {"x-api-key": key, "anthropic-version": "2023-06-01"},
            timeout,
        )
        return data["content"][0]["text"]

    return backend


def http_json(
    *,
    url: str,
    build_body: Callable[[str], Mapping[str, Any]],
    read_text: Callable[[Any], str],
    headers: Mapping[str, str] | None = None,
    timeout: int = 60,
    transport: Callable[[str, Mapping[str, Any], Mapping[str, str]], Any] | None = None,
) -> Callable[[str], str]:
    """Any brand whose API is not OpenAI-compatible or Anthropic Messages."""

    def backend(prompt: str) -> str:
        body = build_body(prompt)
        sent_headers = dict(headers or {})
        if transport is not None:
            payload = transport(url, body, sent_headers)
        else:
            payload = _post_json(url, body, sent_headers, timeout)
        return read_text(payload)

    return backend


def build_backend(
    *,
    model: str | None = None,
    provider: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    transport: Callable[..., str] | None = None,
) -> Callable[[str], str]:
    """Pick an adapter. Unknown brands must pass `base_url` or their own callable."""
    name = (provider or "").strip().lower()
    if name in ("anthropic", "claude") or (name == "" and isinstance(model, str) and model.startswith("claude-")):
        if not model:
            raise ValueError("Anthropic adapters need a model name.")
        return anthropic_messages(model=model, api_key=api_key, base_url=base_url, transport=transport)
    if name in OPENAI_COMPATIBLE_BASE_URLS and not base_url:
        base_url = OPENAI_COMPATIBLE_BASE_URLS[name] or None
    if name in ("", "openai", "openai_compatible") or name in OPENAI_COMPATIBLE_BASE_URLS or base_url:
        if not model:
            raise ValueError("OpenAI-compatible adapters need a model name.")
        if base_url is None and not (isinstance(model, str) and model.startswith("gpt-")):
            raise ValueError(
                "Pass provider= or base_url= for this model, or pass backend= with your own client. "
                "G1P does not guess the vendor."
            )
        return openai_compatible(model=model, base_url=base_url, api_key=api_key, transport=transport)
    raise ValueError(
        f"Unknown provider {provider!r}. Use openai_compatible, anthropic, a known provider name, "
        "or pass backend= for any other LLM or ML model."
    )
