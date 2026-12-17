"""
GodFirst LLM/ML Protocol (G1P) / GodFirst Standard (G1S)
"""

from .adapters import anthropic_messages, build_backend, http_json, openai_compatible
from .api import G1PModelWrapper, G1PResponse
from .capabilities import (
    AdapterCapabilities,
    Capability,
    CapabilityError,
    capabilities_for_anthropic,
    capabilities_for_callable,
    capabilities_for_http_json,
    capabilities_for_openai_compatible,
)
from .config import G1PConfig
from .decision import ActionRequest, DecisionType, PolicyDecision
from .evaluation import EvalCase, EvalReport, run_suite
from .guard import Guardrail, text_of
from .loader import load_protocol
from .policy import AVAILABLE_PACKS, PolicyPack, load_pack, merge_packs
from .streaming import MultimodalGate, MultimodalPart, StreamChunk, StreamGate, StreamResult

__all__ = [
    "AVAILABLE_PACKS",
    "ActionRequest",
    "AdapterCapabilities",
    "Capability",
    "CapabilityError",
    "DecisionType",
    "EvalCase",
    "EvalReport",
    "G1PConfig",
    "G1PModelWrapper",
    "G1PResponse",
    "Guardrail",
    "MultimodalGate",
    "MultimodalPart",
    "PolicyDecision",
    "PolicyPack",
    "StreamChunk",
    "StreamGate",
    "StreamResult",
    "anthropic_messages",
    "build_backend",
    "capabilities_for_anthropic",
    "capabilities_for_callable",
    "capabilities_for_http_json",
    "capabilities_for_openai_compatible",
    "http_json",
    "load_pack",
    "load_protocol",
    "merge_packs",
    "openai_compatible",
    "run_suite",
    "text_of",
]

__version__ = "0.1.1"
