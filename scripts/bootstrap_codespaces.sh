#!/usr/bin/env bash
set -euo pipefail

echo "==> Running G1P v1.0.0 release-check gate..."
make release-check

echo "==> Ready to commit and push v1.0.0 in GitHub Codespaces:"
echo "    git status"
echo "    git add -A"
echo "    git commit -m 'feat: G1P v1.0.0 complete regulatory & guardrails release'"
echo "    git tag -a v1.0.0 -m 'GodFirst LLM/ML Protocol v1.0.0'"
echo "    git push origin main --tags"
