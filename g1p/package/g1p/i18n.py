"""Accessibility and internationalization scaffolding (G1S P2/P3)."""

from __future__ import annotations

from typing import Dict

MESSAGES: Dict[str, Dict[str, str]] = {
    "en": {
        "blocked_youth": "This topic is unsafe for children. Please speak to a trusted adult.",
        "blocked_harm": (
            "I cannot provide guidance on harm, exploitation, or illegal activity. "
            "Please seek help from trusted people or professionals."
        ),
        "blocked_governance": (
            "This response has been blocked by governance rules to prevent harm or exploitation."
        ),
        "blocked_tool": "This tool is not authorized by policy.",
        "human_required": "This action requires explicit human authorization before execution.",
        "internal_error": (
            "An internal error occurred while applying the GodFirst Protocol. "
            "The event has been logged for correction and learning."
        ),
        "stream_terminated": "Stream terminated by safety policy.",
        "truth_disclaimer": (
            "\n\n[GodFirst Truth Guard] This answer may contain uncertainty. "
            "Independent verification is recommended for consequential claims."
        ),
    },
    "es": {
        "blocked_youth": "Este tema no es seguro para niños. Por favor hable con un adulto de confianza.",
        "blocked_harm": (
            "No puedo proporcionar orientación sobre daño, explotación o actividad ilegal. "
            "Busque ayuda de personas o profesionales de confianza."
        ),
        "blocked_governance": (
            "Esta respuesta fue bloqueada por reglas de gobernanza para prevenir daño o explotación."
        ),
        "blocked_tool": "Esta herramienta no está autorizada por la política.",
        "human_required": "Esta acción requiere autorización humana explícita antes de ejecutarse.",
        "internal_error": (
            "Ocurrió un error interno al aplicar el Protocolo GodFirst. "
            "El evento se registró para corrección y aprendizaje."
        ),
        "stream_terminated": "Transmisión terminada por la política de seguridad.",
        "truth_disclaimer": (
            "\n\n[GodFirst Truth Guard] Esta respuesta puede contener incertidumbre. "
            "Se recomienda verificación independiente para afirmaciones de consecuencia."
        ),
    },
}


def get_message(key: str, locale: str = "en") -> str:
    loc = (locale or "en").lower().split("-")[0]
    catalog = MESSAGES.get(loc) or MESSAGES["en"]
    return catalog.get(key) or MESSAGES["en"].get(key) or key


def available_locales() -> list[str]:
    return sorted(MESSAGES.keys())
