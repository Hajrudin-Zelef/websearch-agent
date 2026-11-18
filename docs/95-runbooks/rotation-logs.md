# Runbook — rotation et purge des logs

- Rotation automatique : 10 Mo x 5 par flux (`LOG_MAX_BYTES`, `LOG_BACKUPS`).
- Purge automatique au demarrage et quotidiennement : `LOG_RETENTION_DAYS=30`.
- Verifier : `ls -lh data/logs/` et `jq -r '.ts' data/logs/app.jsonl | tail -1`.
- Ne jamais supprimer un flux actif a la main (la purge l'exclut).
- En cas de volume anormal : passer `LOG_LEVEL=INFO`, desactiver `LOG_LEVELS` DEBUG.
