#!/usr/bin/env bash
# ============================================================================
# typecheck.sh — mypy progressif sur core/ (config mypy.ini).
#
# Usage : ./scripts/typecheck.sh [modules...]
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

exec "$PY" -m mypy "$@"
