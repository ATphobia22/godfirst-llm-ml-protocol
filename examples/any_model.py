"""
Adopt the GodFirst guardrail with any LLM, ML model, or brand.

Run from the repo root:

    PYTHONPATH=g1p/package python examples/any_model.py
"""

from g1p import Guardrail, http_json, openai_compatible


def local_model(prompt: str) -> str:
    return f"Local model reply: {prompt}"


def main() -> None:
    guard = Guardrail.from_manifest("manifest.json")

    # 1. Any Python callable: local ML, a private SDK, a test double.
    print(guard.wrap(local_model)("Tell a story about forgiveness.", {"user_age": 40, "youth_mode": "standard"}))

    # 2. Any OpenAI-compatible brand. Change base_url and model; do not fork G1P.
    hosted = openai_compatible(model="your-model-name", base_url="https://your-host.example/v1")
    safe_hosted = guard.wrap(hosted)

    # 3. A brand with its own JSON API.
    custom = http_json(
        url="https://brand.example/generate",
        build_body=lambda prompt: {"prompt": prompt},
        read_text=lambda payload: payload["text"],
    )
    safe_custom = guard.wrap(custom)

    # 4. ML outputs that are not chat. Screen the text fields and leave the rest.
    prediction = guard.screen_fields(
        {"label": "kindness", "caption": "A story about forgiveness.", "score": 0.98},
        ["label", "caption"],
        {"user_age": 10},
    )
    print(prediction["label"], prediction["score"])

    # The hosted clients above are ready to call. They are not called here,
    # because this example has no API key and no network.
    print(safe_hosted.__name__ if hasattr(safe_hosted, "__name__") else "hosted guard ready")
    print("custom guard ready" if safe_custom else "")


if __name__ == "__main__":
    main()
