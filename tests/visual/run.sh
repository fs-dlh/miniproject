#!/usr/bin/env bash
# Pre-DELIVER gate for the visual claims of REQ-002 (TST-028..031, RVW-034).
#
#   tests/visual/run.sh            # builds nothing; needs the browsers installed once:
#                                  #   uv run --group visual playwright install chromium
#
# Exits non-zero on the first failure. Paste the output into the sprint's TCP.
set -euo pipefail

cd "$(git rev-parse --show-toplevel 2>/dev/null || { cd "$(dirname "$0")/../.." && pwd; })"

echo "== visual checks (TST-028..031) =="
uv run --group visual pytest -m visual --no-cov -q "$@"
