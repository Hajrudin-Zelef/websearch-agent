#!/usr/bin/env bash
# Installe les timers systemd utilisateur de collecte automatique :
#   - nws-collect-urls.timer  : inbox data/url_inbox.txt toutes les 30 min
#   - nws-collect-feeds.timer : flux RSS IA/tech chaque jour a 05:15 UTC
# La collecte n'agit que dans la fenetre 22:00-08:00 Europe/Paris (filtre code).
#
# Usage :
#   ./scripts/install-collect-timer.sh --dry-run
#   ./scripts/install-collect-timer.sh --corpus-dir /chemin/vers/corpus \
#       --corpus-repo /chemin/vers/depot-corpus
#
# Options : --repo-root PATH --corpus-dir PATH --corpus-repo PATH
#           --data-dir PATH --python PATH --container NAME --no-enable --dry-run

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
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
    --corpus-dir) CORPUS_DIR="$2"; shift ;;
    --corpus-repo) CORPUS_REPO="$2"; shift ;;
    --data-dir) DATA_DIR="$2"; shift ;;
    --python) PYTHON_BIN="$2"; shift ;;
    --container) CONTAINER="$2"; shift ;;
    -h|--help)
      sed -n '2,16p' "$0"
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

urls_service() {
  cat <<EOF
[Unit]
Description=Collecte automatique des URLs (NWS)
After=network-online.target

[Service]
Type=oneshot
WorkingDirectory=$REPO_ROOT
Environment=CORPUS_DIR=$CORPUS_DIR
Environment=CORPUS_REPO=$CORPUS_REPO
Environment=COLLECT_DATA_DIR=$DATA_DIR
Environment=RAG_CONTAINER=$CONTAINER
ExecStart=$PYTHON_BIN $REPO_ROOT/scripts/collect_urls.py
EOF
}

urls_timer() {
  cat <<'EOF'
[Unit]
Description=Collecte des URLs toutes les 30 minutes

[Timer]
OnCalendar=*:0/30
OnBootSec=3min
Persistent=true

[Install]
WantedBy=timers.target
EOF
}

feeds_service() {
  cat <<EOF
[Unit]
Description=Collecte automatique des flux RSS IA/tech (NWS)
After=network-online.target

[Service]
Type=oneshot
WorkingDirectory=$REPO_ROOT
Environment=CORPUS_DIR=$CORPUS_DIR
Environment=CORPUS_REPO=$CORPUS_REPO
Environment=COLLECT_DATA_DIR=$DATA_DIR
Environment=RAG_CONTAINER=$CONTAINER
ExecStart=$PYTHON_BIN $REPO_ROOT/scripts/collect_feeds.py
EOF
}

feeds_timer() {
  cat <<'EOF'
[Unit]
Description=Collecte des flux RSS IA/tech chaque jour

[Timer]
OnCalendar=*-*-* 05:15:00
OnBootSec=10min
Persistent=true

[Install]
WantedBy=timers.target
EOF
}

if [ "$DRY_RUN" = "1" ]; then
  echo "# NWS timer install (dry-run)"
  echo "## $UNIT_DIR/nws-collect-urls.service"
  urls_service
  echo "## $UNIT_DIR/nws-collect-urls.timer"
  urls_timer
  echo "## $UNIT_DIR/nws-collect-feeds.service"
  feeds_service
  echo "## $UNIT_DIR/nws-collect-feeds.timer"
  feeds_timer
  echo "## inbox: $DATA_DIR/url_inbox.txt"
  exit 0
fi

mkdir -p "$UNIT_DIR" "$DATA_DIR"
chmod 700 "$DATA_DIR" 2>/dev/null || true
if [ ! -f "$DATA_DIR/url_inbox.txt" ]; then
  cat > "$DATA_DIR/url_inbox.txt" <<'EOF'
# Depot d'URLs pour la collecte automatique NWS.
# Une URL par ligne (texte ou Markdown). Les lignes # sont ignorees.
EOF
fi

urls_service > "$UNIT_DIR/nws-collect-urls.service"
urls_timer > "$UNIT_DIR/nws-collect-urls.timer"
feeds_service > "$UNIT_DIR/nws-collect-feeds.service"
feeds_timer > "$UNIT_DIR/nws-collect-feeds.timer"
echo "Units ecrites dans $UNIT_DIR"

if [ "$DO_ENABLE" = "1" ]; then
  if command -v systemctl >/dev/null 2>&1; then
    systemctl --user daemon-reload
    systemctl --user enable --now nws-collect-urls.timer nws-collect-feeds.timer
    echo "Timers actives : systemctl --user list-timers 'nws-collect-*'"
  else
    echo "systemctl absent : activez manuellement les units" >&2
  fi
fi
