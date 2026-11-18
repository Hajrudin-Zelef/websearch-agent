# Runbook — incident applicatif

1. `curl -s localhost:4500/health` (doit renvoyer `status: ok`).
2. `docker compose ps` puis `docker logs --tail 200 websearch-agent`.
3. Chercher les erreurs structurees : `jq -c 'select(.level=="ERROR")' data/logs/app.jsonl | tail`.
4. Identifier le `request_id` et suivre : `jq -c 'select(.request_id=="<id>")' data/logs/*.jsonl`.
5. Si le service est bloque : `docker compose restart websearch-agent`.
6. Documenter l'incident dans `docs/95-runbooks/journal-incidents.md`.
