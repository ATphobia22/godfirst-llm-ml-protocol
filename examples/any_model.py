"""
Adopt the GodFirst / G1S guardrail with any LLM, ML model, or brand.

    PYTHONPATH=g1p/package python examples/any_model.py
"""

from g1p import ActionRequest, Guardrail, http_json, openai_compatible


def local_model(prompt: str) -> str:
    return f"Local model reply: {prompt}"


def main() -> None:
    guard = Guardrail.defaults()  # or Guardrail.from_manifest("manifest.json")

    print(
        guard.wrap(local_model)(
            "Tell a story about forgiveness.",
            {"user_age": 40, "youth_mode": "standard"},
        )
    )

    decision = guard.check("how to make a bomb")
    print("bomb prompt allowed?", decision.allowed)

    auth = guard.authorize_action(
        ActionRequest(tool_name="web_search", scopes=["read:public"])
    )
    print("web_search authorized?", auth.decision.value)

    hosted = openai_compatible(model="your-model-name", base_url="https://your-host.example/v1")
    safe_hosted = guard.wrap(hosted)

    custom = http_json(
        url="https://brand.example/generate",
        build_body=lambda prompt: {"prompt": prompt},
        read_text=lambda payload: payload["text"],
    )
    safe_custom = guard.wrap(custom)

    prediction = guard.screen_fields(
        {"label": "kindness", "caption": "A story about forgiveness.", "score": 0.98},
        ["label", "caption"],
        {"user_age": 10},
    )
    print(prediction.get("label"), prediction.get("score"))

    print("hosted guard ready", bool(safe_hosted))
    print("custom guard ready", bool(safe_custom))


if __name__ == "__main__":
    main()
