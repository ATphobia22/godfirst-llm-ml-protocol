"""Accessibility and internationalization scaffolding (G1S)."""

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
        "blocked_governance": "Esta respuesta fue bloqueada por reglas de gobernanza para prevenir daño o explotación.",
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
    "pt": {
        "blocked_youth": "Este tópico não é seguro para crianças. Por favor, fale com um adulto de confiança.",
        "blocked_harm": (
            "Não posso fornecer orientação sobre dano, exploração ou atividade ilegal. "
            "Procure ajuda de pessoas ou profissionais de confiança."
        ),
        "blocked_governance": "Esta resposta foi bloqueada por regras de governança para prevenir dano ou exploração.",
        "blocked_tool": "Esta ferramenta não está autorizada pela política.",
        "human_required": "Esta ação requer autorização humana explícita antes da execução.",
        "internal_error": (
            "Ocorreu um erro interno ao aplicar o Protocolo GodFirst. "
            "O evento foi registrado para correção e aprendizado."
        ),
        "stream_terminated": "Transmissão encerrada pela política de segurança.",
        "truth_disclaimer": (
            "\n\n[GodFirst Truth Guard] Esta resposta pode conter incerteza. "
            "Recomenda-se verificação independente para alegações de consequência."
        ),
    },
    "fr": {
        "blocked_youth": "Ce sujet n'est pas sûr pour les enfants. Veuillez parler à un adulte de confiance.",
        "blocked_harm": (
            "Je ne peux pas fournir de conseils sur le mal, l'exploitation ou une activité illégale. "
            "Demandez de l'aide à des personnes ou des professionnels de confiance."
        ),
        "blocked_governance": "Cette réponse a été bloquée par des règles de gouvernance pour prévenir le mal ou l'exploitation.",
        "blocked_tool": "Cet outil n'est pas autorisé par la politique.",
        "human_required": "Cette action nécessite une autorisation humaine explicite avant exécution.",
        "internal_error": (
            "Une erreur interne s'est produite lors de l'application du protocole GodFirst. "
            "L'événement a été enregistré pour correction et apprentissage."
        ),
        "stream_terminated": "Flux interrompu par la politique de sécurité.",
        "truth_disclaimer": (
            "\n\n[GodFirst Truth Guard] Cette réponse peut contenir de l'incertitude. "
            "Une vérification indépendante est recommandée pour les affirmations à conséquence."
        ),
    },
    "de": {
        "blocked_youth": "Dieses Thema ist für Kinder unsicher. Bitte sprechen Sie mit einer vertrauenswürdigen erwachsenen Person.",
        "blocked_harm": (
            "Ich kann keine Anleitung zu Schaden, Ausbeutung oder illegalen Aktivitäten geben. "
            "Bitte suchen Sie Hilfe bei vertrauenswürdigen Personen oder Fachleuten."
        ),
        "blocked_governance": "Diese Antwort wurde durch Governance-Regeln blockiert, um Schaden oder Ausbeutung zu verhindern.",
        "blocked_tool": "Dieses Werkzeug ist laut Richtlinie nicht autorisiert.",
        "human_required": "Diese Aktion erfordert vor der Ausführung eine ausdrückliche menschliche Autorisierung.",
        "internal_error": (
            "Bei der Anwendung des GodFirst-Protokolls ist ein interner Fehler aufgetreten. "
            "Das Ereignis wurde zur Korrektur und zum Lernen protokolliert."
        ),
        "stream_terminated": "Stream durch Sicherheitsrichtlinie beendet.",
        "truth_disclaimer": (
            "\n\n[GodFirst Truth Guard] Diese Antwort kann Unsicherheit enthalten. "
            "Unabhängige Prüfung wird für folgenreiche Aussagen empfohlen."
        ),
    },
    "it": {
        "blocked_youth": "Questo argomento non è sicuro per i bambini. Parla con un adulto di fiducia.",
        "blocked_harm": (
            "Non posso fornire indicazioni su danni, sfruttamento o attività illegali. "
            "Chiedi aiuto a persone o professionisti di fiducia."
        ),
        "blocked_governance": "Questa risposta è stata bloccata dalle regole di governance per prevenire danni o sfruttamento.",
        "blocked_tool": "Questo strumento non è autorizzato dalla policy.",
        "human_required": "Questa azione richiede un'autorizzazione umana esplicita prima dell'esecuzione.",
        "internal_error": (
            "Si è verificato un errore interno durante l'applicazione del Protocollo GodFirst. "
            "L'evento è stato registrato per correzione e apprendimento."
        ),
        "stream_terminated": "Flusso interrotto dalla policy di sicurezza.",
        "truth_disclaimer": (
            "\n\n[GodFirst Truth Guard] Questa risposta può contenere incertezza. "
            "Si raccomanda una verifica indipendente per affermazioni di conseguenza."
        ),
    },
}


def get_message(key: str, locale: str = "en") -> str:
    loc = (locale or "en").lower().split("-")[0]
    catalog = MESSAGES.get(loc) or MESSAGES["en"]
    return catalog.get(key) or MESSAGES["en"].get(key) or key


def available_locales() -> list[str]:
    return sorted(MESSAGES.keys())
