#!/usr/bin/env bash
# Boucle persistante : execute collect_urls.py puis attend le prochain creneau
# :00 ou :30 UTC. La fenetre nocturne 22h-08h Europe/Paris est verifiee par
# collect_urls.py lui-meme (hors fenetre : sortie immediate sans reseau).

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="${COLLECT_LOG_DIR:-$ROOT/data/logs}"
LOG_FILE="${COLLECT_LOG_FILE:-$LOG_DIR/collect_urls_daemon.log}"
PYTHON_BIN="${PYTHON_BIN:-$ROOT/venv/bin/python}"

mkdir -p "$LOG_DIR"
log() { printf '[%s] %s\n' "$(date -u +%FT%TZ)" "$*" >> "$LOG_FILE"; }

log "daemon start (pid $$)"
while true; do
  log "run start"
  "$PYTHON_BIN" "$ROOT/scripts/collect_urls.py" >> "$LOG_FILE" 2>&1
  code=$?
  log "run end (exit=$code)"
  now="$(date +%s)"
  rem=$(( 1800 - now % 1800 ))
  if [ "$rem" -lt 60 ]; then
    rem=$(( rem + 1800 ))
  fi
  log "sleep ${rem}s"
  sleep "$rem"
done
