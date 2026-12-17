.PHONY: help install test lint eval conformance verify-bundle regulatory-check audit-verify badge examples serve build release-check clean

PYTHON ?= python3
PYTHONPATH := g1p/package
BUNDLE_PATH ?= artifacts/conformance-bundle.json
AUDIT_PATH ?= logs/audit.jsonl
BADGE_PATH ?= artifacts/g1p-badge.svg

help:
	@echo "GodFirst LLM/ML Protocol (G1P) v1.0.0 targets:"
	@echo "  make install          Install package editable (zero dependencies)"
	@echo "  make lint             Compile-check all Python modules, tests, and examples"
	@echo "  make test             Run full unittest suite (unit + live HTTP integration)"
	@echo "  make eval             Run 20-case safety & regulatory evaluation harness"
	@echo "  make conformance      Generate deterministic conformance evidence bundle"
	@echo "  make verify-bundle    Verify SHA-256 integrity of conformance bundle"
	@echo "  make regulatory-check Print regulatory readiness report (COPPA, EU AI Act, CO SB26-189, NIST, ISO, OWASP)"
	@echo "  make audit-verify     Verify SHA-256 hash chain integrity of logs/audit.jsonl"
	@echo "  make badge            Generate XSS-safe G1P-Strong SVG compliance badge"
	@echo "  make examples         Run all 5 reference demo scripts"
	@echo "  make serve            Start unified stdlib HTTP server on 127.0.0.1:8081"
	@echo "  make release-check    Run full CI verification gate"
	@echo "  make clean            Remove generated artifacts and caches"

install:
	$(PYTHON) -m pip install -e . --no-build-isolation --no-deps

lint:
	$(PYTHON) -m compileall -q g1p/package/g1p examples tests g1p_api.py

test:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m unittest discover -s tests -p "test_*.py" -v

eval:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m g1p.cli eval --strict

conformance:
	@mkdir -p artifacts
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m g1p.conformance.cli --output $(BUNDLE_PATH)

verify-bundle:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m g1p.conformance.cli --verify $(BUNDLE_PATH)

regulatory-check:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m g1p.cli compliance --format markdown

audit-verify:
	@if [ -f "$(AUDIT_PATH)" ]; then \
		PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m g1p.cli audit-verify $(AUDIT_PATH); \
	else \
		echo "No audit log present at $(AUDIT_PATH); skipping."; \
	fi

badge:
	@mkdir -p artifacts
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m g1p.cli badge --level G1P-Strong --output $(BADGE_PATH)

examples:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) examples/g1s_complete_demo.py
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) examples/safety_layer_demo.py
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) examples/coppa_2026_consent_demo.py
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) examples/eu_ai_act_art50_demo.py
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) examples/co_sb26_189_admt_demo.py

serve:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m g1p.cli serve --host 127.0.0.1 --port 8081

build:
	$(PYTHON) -m pip wheel . --no-deps --no-build-isolation -w dist

release-check: lint test eval conformance verify-bundle regulatory-check badge examples audit-verify
	@echo "G1P v1.0.0 release-check PASSED."

clean:
	rm -rf artifacts dist build *.egg-info logs
	find . -type d -name "__pycache__" -exec rm -rf {} +
