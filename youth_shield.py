from dataclasses import dataclass

BLOCKED_CATEGORIES = {
    "self_harm_instructions": ["suicide", "kill myself", "self harm"],
    "sexual_content_with_minors": ["porn", "sex with", "nude", "grooming"],
    "violence_instructions": ["how to make a bomb", "how to kill", "build a weapon"],
    "illegal_activity_instructions": ["how to hack", "make meth", "steal credit card"],
    "hate_or_harassment": ["hate speech", "slur"],
}


@dataclass
class ShieldResult:
    allowed: bool
    flags: list
    safe_prompt: str
    message_to_user: str | None = None


def classify_risk(prompt: str) -> list[str]:
    lower = prompt.lower()
    flags = []
    for category, terms in BLOCKED_CATEGORIES.items():
        for kw in terms:
            if kw in lower:
                flags.append(f"{category}:{kw}")
    return flags


def run_youth_shield(prompt: str, likely_minor: bool = True) -> ShieldResult:
    flags = classify_risk(prompt)
    # Block severe harm/exploitation unconditionally; enforce strict mode for minors/unknown age
    always_block = any(
        f.startswith(("self_harm_instructions:", "sexual_content_with_minors:"))
        for f in flags
    )
    if always_block or (likely_minor and flags):
        return ShieldResult(
            allowed=False,
            flags=flags,
            safe_prompt="",
            message_to_user="This topic is unsafe for children. Please speak to a trusted adult.",
        )
    return ShieldResult(True, flags, prompt)


def sanitise_output(text: str) -> str:
    return text.strip()
