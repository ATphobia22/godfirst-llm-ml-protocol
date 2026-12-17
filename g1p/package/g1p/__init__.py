"""
GodFirst LLM/ML Protocol (G1P)

Christ-anchored guardrail for any LLM, any ML model, and any brand.
"""

from .adapters import anthropic_messages, build_backend, http_json, openai_compatible
from .api import G1PModelWrapper
from .config import G1PConfig
from .guard import Guardrail, text_of
from .loader import load_protocol

__all__ = [
    "G1PConfig",
    "G1PModelWrapper",
    "Guardrail",
    "anthropic_messages",
    "build_backend",
    "http_json",
    "load_protocol",
    "openai_compatible",
    "text_of",
]
