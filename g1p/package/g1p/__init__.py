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
from .conformance import EvidenceBundle, RegistryEntry, build_bundle, load_registry, save_registry, write_bundle
from .decision import ActionRequest, DecisionType, PolicyDecision
from .evaluation import EvalCase, EvalReport, run_suite
from .guard import Guardrail, text_of
from .i18n import available_locales, get_message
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
    "EvidenceBundle",
    "G1PConfig",
    "G1PModelWrapper",
    "G1PResponse",
    "Guardrail",
    "MultimodalGate",
    "MultimodalPart",
    "PolicyDecision",
    "PolicyPack",
    "RegistryEntry",
    "StreamChunk",
    "StreamGate",
    "StreamResult",
    "anthropic_messages",
    "available_locales",
    "build_backend",
    "build_bundle",
    "capabilities_for_anthropic",
    "capabilities_for_callable",
    "capabilities_for_http_json",
    "capabilities_for_openai_compatible",
    "get_message",
    "http_json",
    "load_pack",
    "load_protocol",
    "load_registry",
    "merge_packs",
    "openai_compatible",
    "run_suite",
    "save_registry",
    "text_of",
    "write_bundle",
]

__version__ = "0.2.0"
