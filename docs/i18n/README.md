# G1S Internationalization & Accessibility

## i18n
- Safe user-facing strings live in `g1p.i18n.MESSAGES`.
- Default locale: `en`. Additional locale: `es` (starter).
- Enforcement logic is language-agnostic; only explanations are localized.
- Add a locale by extending `MESSAGES` and covering keys used in blocks.

## Accessibility (a11y)
- Prefer plain language in block messages.
- Avoid relying on color alone in any future UI badges.
- CLI and JSON decision contracts expose machine-readable `reason_codes` and `control_ids` for AT.
- Conformance worksheets are plain Markdown/JSON for screen-reader friendly review.
- Future: WCAG 2.2 AA review of any web UI for certification badges or registry pages.
