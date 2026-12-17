# Implementation notes

## Package layout

`g1p/package/g1p/` is the installable package (`pip install -e .`).

| Module | Role |
|--------|------|
| `guard.py` | Public PEP API |
| `api.py` | Generate path + authorize_action |
| `decision.py` | PolicyDecision, ActionRequest |
| `audit.py` | Privacy-first logging |
| `safety.py` / `filters.py` / `governance.py` | Engines |
| `adapters.py` | Vendor-neutral backends |
| `policy/` | consumer / youth / enterprise packs |
| `terms/` | Locale detection terms |
| `streaming.py` | Stream + multimodal gates |
| `evaluation.py` | Regression suite |
| `conformance/` | Evidence bundles + registry |
| `i18n.py` / `badges.py` | Messages + SVG badges |

## Tests

```bash
PYTHONPATH=g1p/package python -m unittest discover -s tests -v
```

## Do not

- Log raw prompts by default
- Allow tools without explicit allow-list entries
- Claim ISO/EU/NIST certification from this repo alone
