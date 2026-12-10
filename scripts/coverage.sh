#!/usr/bin/env bash
# ============================================================================
# coverage.sh — Suite de tests avec couverture (core, routes, sources).
#
# Usage : ./scripts/coverage.sh [options pytest]
# Variables : PYTHON (defaut venv/bin/python)
# ============================================================================

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ -n "${PYTHON:-}" ]; then
    PY="$PYTHON"
elif [ -x "$ROOT/venv/bin/python" ]; then
    PY="$ROOT/venv/bin/python"
else
    PY="python3"
fi

exec "$PY" -m pytest tests -q --cov --cov-report=term-missing --cov-fail-under=65 "$@"
