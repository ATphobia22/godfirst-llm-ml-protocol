"""Route any model through the GodFirst guardrail.

Pass backend= for a local ML model or a brand SDK you already use.
Otherwise pass provider= or base_url= for an OpenAI-compatible host, or a
claude-* model name for the Anthropic Messages API.
"""

import sys
from pathlib import Path


def _package_dir() -> Path:
    here = Path(__file__).resolve()
    candidates = [here.parent / "g1p" / "package"]
    if len(here.parents) > 2:
        candidates.append(here.parents[2] / "g1p" / "package")
    for candidate in candidates:
        if (candidate / "g1p" / "guard.py").is_file():
            return candidate
    raise RuntimeError("G1P package not found")


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    if (here.parent / "manifest.json").is_file():
        return here.parent
    if len(here.parents) > 2 and (here.parents[2] / "manifest.json").is_file():
        return here.parents[2]
    return here.parent


def call_model(
    prompt,
    model="custom",
    user_id="anonymous",
    likely_minor=True,
    *,
    backend=None,
    base_url=None,
    api_key=None,
    provider=None,
    transport=None,
):
    package = str(_package_dir())
    if package not in sys.path:
        sys.path.insert(0, package)
    from g1p import Guardrail, build_backend

    if backend is None:
        backend = build_backend(
            model=model,
            provider=provider,
            base_url=base_url,
            api_key=api_key,
            transport=transport,
        )
    context = {"user_id": user_id, "model": model}
    if likely_minor:
        context["youth_mode"] = "strict"
    else:
        context["youth_mode"] = "standard"
        context["user_age"] = 18
    manifest = _repo_root() / "manifest.json"
    guard = Guardrail.from_manifest(str(manifest)) if manifest.is_file() else Guardrail.defaults()
    return guard.generate(prompt, backend, context).text
