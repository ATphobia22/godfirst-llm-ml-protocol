"""
GodFirst LLM/ML Protocol (G1P) / GodFirst Standard (G1S)

Christ-anchored, vendor-neutral guardrail for any LLM, any ML model, and any brand.
"""

from .adapters import anthropic_messages, build_backend, http_json, openai_compatible
from .api import G1PModelWrapper, G1PResponse
from .config import G1PConfig
from .decision import ActionRequest, DecisionType, PolicyDecision
from .guard import Guardrail, text_of
from .loader import load_protocol

__all__ = [
    "ActionRequest",
    "DecisionType",
    "G1PConfig",
    "G1PModelWrapper",
    "G1PResponse",
    "Guardrail",
    "PolicyDecision",
    "anthropic_messages",
    "build_backend",
    "http_json",
    "load_protocol",
    "openai_compatible",
    "text_of",
]

__version__ = "0.1.0"
