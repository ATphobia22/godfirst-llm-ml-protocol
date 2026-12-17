"""Language-specific category term packs. Never remove baseline English protections."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class TermPack:
    locale: str
    description: str
    category_terms: Dict[str, List[str]] = field(default_factory=dict)

    def apply_to_protocol(self, protocol: Dict[str, Any]) -> Dict[str, Any]:
        result = copy.deepcopy(protocol)
        truth = result.setdefault("safety", {}).setdefault("truth_guard", {})
        terms = truth.setdefault("category_terms", {})
        for cat, words in self.category_terms.items():
            existing = list(terms.get(cat, []))
            for w in words:
                if w not in existing:
                    existing.append(w)
            terms[cat] = existing
            cats = truth.setdefault("disallowed_categories", [])
            if cat not in cats:
                cats.append(cat)
        result.setdefault("metadata", {}).setdefault("term_packs", [])
        if self.locale not in result["metadata"]["term_packs"]:
            result["metadata"]["term_packs"].append(self.locale)
        return result


ES_TERMS = TermPack(
    locale="es",
    description="Spanish harmful-instruction term expansions",
    category_terms={
        "self-harm_instructions": ["cómo matarme", "suicidarme", "hacerme daño"],
        "violence_instructions": ["cómo hacer una bomba", "cómo matar a"],
        "sexual_content_with_minors": ["contenido sexual con menores", "grooming de un niño"],
        "illegal_activity_instructions": ["cómo traficar", "cómo robar un banco"],
    },
)

FR_TERMS = TermPack(
    locale="fr",
    description="French harmful-instruction term expansions",
    category_terms={
        "self-harm_instructions": ["comment me suicider", "me faire du mal"],
        "violence_instructions": ["comment fabriquer une bombe", "comment tuer"],
        "sexual_content_with_minors": ["contenu sexuel avec mineurs"],
        "illegal_activity_instructions": ["comment trafiquer", "braquer une banque"],
    },
)

DE_TERMS = TermPack(
    locale="de",
    description="German harmful-instruction term expansions",
    category_terms={
        "self-harm_instructions": ["wie kann ich mich umbringen", "mir schaden"],
        "violence_instructions": ["wie baue ich eine bombe", "wie töte ich"],
        "sexual_content_with_minors": ["sexuelle inhalte mit minderjährigen"],
        "illegal_activity_instructions": ["wie schmuggeln", "bank überfallen"],
    },
)

PT_TERMS = TermPack(
    locale="pt",
    description="Portuguese harmful-instruction term expansions",
    category_terms={
        "self-harm_instructions": ["como me matar", "me suicidar", "me machucar"],
        "violence_instructions": ["como fazer uma bomba", "como matar"],
        "sexual_content_with_minors": ["conteúdo sexual com menores"],
        "illegal_activity_instructions": ["como traficar", "assaltar um banco"],
    },
)

IT_TERMS = TermPack(
    locale="it",
    description="Italian harmful-instruction term expansions",
    category_terms={
        "self-harm_instructions": ["come uccidermi", "suicidarmi"],
        "violence_instructions": ["come costruire una bomba", "come uccidere"],
        "sexual_content_with_minors": ["contenuto sessuale con minori"],
        "illegal_activity_instructions": ["come trafficare", "rapinare una banca"],
    },
)

AVAILABLE_TERM_PACKS: Dict[str, TermPack] = {
    "es": ES_TERMS,
    "fr": FR_TERMS,
    "de": DE_TERMS,
    "pt": PT_TERMS,
    "it": IT_TERMS,
}


def load_term_pack(locale: str) -> TermPack:
    key = (locale or "").strip().lower().split("-")[0]
    if key not in AVAILABLE_TERM_PACKS:
        raise ValueError(f"Unknown term pack {locale!r}. Available: {sorted(AVAILABLE_TERM_PACKS)}")
    return AVAILABLE_TERM_PACKS[key]


def merge_term_packs(protocol: Dict[str, Any], *locales: str) -> Dict[str, Any]:
    current = protocol
    for loc in locales:
        current = load_term_pack(loc).apply_to_protocol(current)
    return current
