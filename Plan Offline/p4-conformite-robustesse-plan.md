# P4 — Conformité et robustesse

**Décisions** : anonymisation IP active par défaut · rétention unique (jours) ·
rollup horaire pour overview+budget · bypass TestClient supprimé.

## T1 — Base injectable
`API_CALLS_DB`, `configure()`, `flush()`, table `api_meta`, suppression du bypass.
`tests/conftest.py` pointe `API_CALLS_DB` vers un fichier temporaire.

## T2 — Index + rétention
`idx_ac_ts_ok(ts, ok)`, `idx_ac_ip_ts(ip, ts)`, `retention_days()`, `purge_now()`
(démarrage, 1×/heure, après sauvegarde des réglages).

## T3 — Anonymisation
`mask_ip` (IPv4 a.b.c.0, IPv6 /48, invalide → ""), masquage à l'écriture + `xff`,
`anonymize_existing()`, backfill unique via `api_meta`, endpoint admin.

## T4 — Prompts/réponses
Tests d'allowlist du schéma + sentinelle ; ADR 0009.

## T5 — Agrégation horaire
`core/activity_rollup.py`, table `api_hourly`, gate `ACTIVITY_ROLLUP_THRESHOLD`
(1 000 000), tranches > 72 h pour overview/budget.

## T6 — UI + docs + déploiement
Section `privacy` (anonymize_ip, retention_days), carte Paramètres → Données,
docs/60-operations/confidentialite.md, rebuild + vérification live.
