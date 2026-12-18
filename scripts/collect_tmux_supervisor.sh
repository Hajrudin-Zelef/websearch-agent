#!/usr/bin/env bash
# Superviseur systemd : maintient une session tmux detachee `nws-collect`
# qui execute le daemon de collecte. Relance la session si elle disparait.

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SESSION="${COLLECT_TMUX_SESSION:-nws-collect}"
DAEMON="${COLLECT_DAEMON_SCRIPT:-$ROOT/scripts/collect_urls_daemon.sh}"
TMUX_BIN="${TMUX_BIN:-/usr/bin/tmux}"
LOG_DIR="${COLLECT_LOG_DIR:-$ROOT/data/logs}"
LOG_FILE="${COLLECT_LOG_FILE:-$LOG_DIR/collect_tmux_supervisor.log}"

mkdir -p "$LOG_DIR"
log() { printf '[%s] %s\n' "$(date -u +%FT%TZ)" "$*" >> "$LOG_FILE"; }

log "supervisor start (session=$SESSION)"
while true; do
  if ! "$TMUX_BIN" has-session -t "$SESSION" 2>/dev/null; then
    log "creation session tmux $SESSION"
    if ! "$TMUX_BIN" new-session -d -s "$SESSION" "$DAEMON" >> "$LOG_FILE" 2>&1; then
      log "echec creation session tmux"
    fi
  fi
  sleep 15
done
