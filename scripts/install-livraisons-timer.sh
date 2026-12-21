#!/usr/bin/env bash
# Installe le timer systemd utilisateur d'import quotidien des livraisons Muse :
#   - nws-livraisons.service : pull + import des nouveaux livraisons/AAAAMMJJ/
#   - nws-livraisons.timer   : toutes les 2 heures de 08:30 a 22:30 UTC
#
# Le depot nws-livraisons est lu uniquement (jamais de push).
#
# Usage :
#   ./scripts/install-livraisons-timer.sh --dry-run
#   ./scripts/install-livraisons-timer.sh --livraisons-repo ../nws-livraisons
#
# Options : --repo-root PATH --livraisons-repo PATH --corpus-dir PATH
#           --corpus-repo PATH --data-dir PATH --python PATH
#           --container NAME --no-enable --dry-run

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="${REPO_ROOT:-$(cd "$SCRIPT_DIR/.." && pwd)}"
LIVRAISONS_REPO="${LIVRAISONS_REPO:-$(dirname "$REPO_ROOT")/nws-livraisons}"
CORPUS_DIR="${CORPUS_DIR:-$REPO_ROOT/corpus}"
CORPUS_REPO="${CORPUS_REPO:-$REPO_ROOT/corpus-repo}"
DATA_DIR="${COLLECT_DATA_DIR:-$REPO_ROOT/data}"
PYTHON_BIN="${PYTHON_BIN:-$REPO_ROOT/venv/bin/python}"
CONTAINER="${RAG_CONTAINER:-websearch-agent}"
DRY_RUN=0
DO_ENABLE=1

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --no-enable) DO_ENABLE=0 ;;
    --repo-root) REPO_ROOT="$2"; shift ;;
    --livraisons-repo) LIVRAISONS_REPO="$2"; shift ;;
    --corpus-dir) CORPUS_DIR="$2"; shift ;;
    --corpus-repo) CORPUS_REPO="$2"; shift ;;
    --data-dir) DATA_DIR="$2"; shift ;;
    --python) PYTHON_BIN="$2"; shift ;;
    --container) CONTAINER="$2"; shift ;;
    -h|--help)
      sed -n '2,17p' "$0"
      exit 0
      ;;
    *)
      echo "option inconnue: $1" >&2
      exit 2
      ;;
  esac
  shift
done

UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"

livraisons_service() {
  cat <<EOF
[Unit]
Description=Import quotidien des livraisons Muse (NWS)
After=network-online.target

[Service]
Type=oneshot
WorkingDirectory=$REPO_ROOT
Environment=CORPUS_DIR=$CORPUS_DIR
Environment=CORPUS_REPO=$CORPUS_REPO
Environment=COLLECT_DATA_DIR=$DATA_DIR
Environment=RAG_CONTAINER=$CONTAINER
Environment=LIVRAISONS_REPO=$LIVRAISONS_REPO
ExecStart=$PYTHON_BIN $REPO_ROOT/scripts/import_livraisons.py --repo $LIVRAISONS_REPO
EOF
}

livraisons_timer() {
  cat <<'EOF'
[Unit]
Description=Import des livraisons Muse toutes les 2 heures (08:30-22:30 UTC)

[Timer]
OnCalendar=*-*-* 08..22/2:30:00 UTC
Persistent=true

[Install]
WantedBy=timers.target
EOF
}

if [ "$DRY_RUN" = "1" ]; then
  echo "# NWS livraisons timer install (dry-run)"
  echo "## $UNIT_DIR/nws-livraisons.service"
  livraisons_service
  echo "## $UNIT_DIR/nws-livraisons.timer"
  livraisons_timer
  echo "## depot livraisons: $LIVRAISONS_REPO (lecture seule)"
  exit 0
fi

mkdir -p "$UNIT_DIR" "$DATA_DIR"
chmod 700 "$DATA_DIR" 2>/dev/null || true
livraisons_service > "$UNIT_DIR/nws-livraisons.service"
livraisons_timer > "$UNIT_DIR/nws-livraisons.timer"
echo "Units ecrites dans $UNIT_DIR"

if [ "$DO_ENABLE" = "1" ]; then
  if command -v systemctl >/dev/null 2>&1; then
    systemctl --user daemon-reload
    systemctl --user enable --now nws-livraisons.timer
    echo "Timer active : systemctl --user list-timers 'nws-livraisons*'"
  else
    echo "systemctl absent : activez manuellement les units" >&2
  fi
fi
