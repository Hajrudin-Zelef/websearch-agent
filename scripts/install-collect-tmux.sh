#!/usr/bin/env bash
# Installe le pipeline de collecte URLs dans un tmux detache `nws-collect`,
# maintenu par un service systemd utilisateur (relance au demarrage, linger).
# Desactive le timer nws-collect-urls.timer pour eviter tout doublon.
#
# Usage :
#   ./scripts/install-collect-tmux.sh --dry-run
#   ./scripts/install-collect-tmux.sh --corpus-dir /chemin/corpus \
#       --corpus-repo /chemin/depot-corpus
#
# Options : --repo-root PATH --corpus-dir PATH --corpus-repo PATH
#           --data-dir PATH --python PATH --container NAME --session NAME
#           --no-enable --dry-run

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
CORPUS_DIR="${CORPUS_DIR:-$REPO_ROOT/corpus}"
CORPUS_REPO="${CORPUS_REPO:-$REPO_ROOT/corpus-repo}"
DATA_DIR="${COLLECT_DATA_DIR:-$REPO_ROOT/data}"
PYTHON_BIN="${PYTHON_BIN:-$REPO_ROOT/venv/bin/python}"
CONTAINER="${RAG_CONTAINER:-websearch-agent}"
SESSION="${COLLECT_TMUX_SESSION:-nws-collect}"
DRY_RUN=0
DO_ENABLE=1

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --no-enable) DO_ENABLE=0 ;;
    --repo-root) REPO_ROOT="$2"; shift ;;
    --corpus-dir) CORPUS_DIR="$2"; shift ;;
    --corpus-repo) CORPUS_REPO="$2"; shift ;;
    --data-dir) DATA_DIR="$2"; shift ;;
    --python) PYTHON_BIN="$2"; shift ;;
    --container) CONTAINER="$2"; shift ;;
    --session) SESSION="$2"; shift ;;
    -h|--help) sed -n '2,17p' "$0"; exit 0 ;;
    *) echo "option inconnue: $1" >&2; exit 2 ;;
  esac
  shift
done

UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"

service_unit() {
  cat <<EOF
[Unit]
Description=Collecte URLs NWS persistante (tmux $SESSION)
After=network-online.target

[Service]
Type=simple
WorkingDirectory=$REPO_ROOT
Environment=CORPUS_DIR=$CORPUS_DIR
Environment=CORPUS_REPO=$CORPUS_REPO
Environment=COLLECT_DATA_DIR=$DATA_DIR
Environment=RAG_CONTAINER=$CONTAINER
Environment=COLLECT_TMUX_SESSION=$SESSION
ExecStart=$REPO_ROOT/scripts/collect_tmux_supervisor.sh
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
EOF
}

if [ "$DRY_RUN" = "1" ]; then
  echo "# NWS tmux install (dry-run)"
  echo "## $UNIT_DIR/nws-collect-tmux.service"
  service_unit
  echo "## session tmux: $SESSION (detachee, en arriere-plan)"
  exit 0
fi

"$PYTHON_BIN" -c "import sys; sys.exit(0)" 2>/dev/null || { echo "python introuvable: $PYTHON_BIN" >&2; exit 1; }
command -v tmux >/dev/null 2>&1 || { echo "tmux introuvable" >&2; exit 1; }
mkdir -p "$UNIT_DIR" "$DATA_DIR/logs"
chmod 700 "$DATA_DIR" 2>/dev/null || true
chmod +x "$REPO_ROOT/scripts/collect_urls_daemon.sh" "$REPO_ROOT/scripts/collect_tmux_supervisor.sh"
service_unit > "$UNIT_DIR/nws-collect-tmux.service"
echo "Unit ecrite dans $UNIT_DIR/nws-collect-tmux.service"

if [ "$DO_ENABLE" = "1" ]; then
  systemctl --user stop nws-collect-urls.timer 2>/dev/null || true
  systemctl --user disable nws-collect-urls.timer 2>/dev/null || true
  systemctl --user daemon-reload
  systemctl --user enable --now nws-collect-tmux.service
  echo "Service nws-collect-tmux active ; session tmux: $SESSION"
fi
