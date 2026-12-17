# G1S Internationalization & Accessibility

## User-facing messages (`g1p.i18n`)
Locales: **en**, **es**, **pt**, **fr**, **de**, **it**.

```python
from g1p import get_message, available_locales
get_message("blocked_youth", "pt")
available_locales()
```

## Detection term packs (`g1p.terms`)
Locales: **es**, **fr**, **de**, **pt**, **it**. Packs **add** terms; they never remove baseline English protections.

```python
from g1p import Guardrail
Guardrail.defaults(term_packs=["pt", "it"])
```

## Accessibility
- Prefer plain language in block messages.
- Decision contracts expose `reason_codes` and `control_ids`.
- SVG badges include `<title>`, `<desc>`, and `role="img"`.
- Future web UI: `docs/wcag/WCAG_AUDIT_CHECKLIST.md` (WCAG 2.2 AA target).
