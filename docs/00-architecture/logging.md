# Journalisation

## Flux

| Flux | Fichier | Niveau | Usage |
|---|---|---|---|
| app | `data/logs/app.jsonl` | INFO | applicatif, LLM, source, erreurs |
| access | `data/logs/access.jsonl` | INFO | une ligne par requete HTTP |
| audit | `data/logs/audit.jsonl` | WARNING | actions sensibles |
| corpus | `data/logs/corpus.jsonl` | INFO | index, mutations, dedup, verify |

Les fichiers texte historiques `data/websearch-agent.log` et `data/audit.log`
restent ecrits (interface admin).

## Format

```json
{"ts":"2026-11-18T21:00:00.000+00:00","level":"INFO","logger":"websearch-agent",
 "event":"corpus.index.end","msg":"index reconstruit","request_id":"ab12cd34",
 "chunks":21520,"added":0,"updated":0,"removed":0,"seconds":12.6}
```

## Configuration

`LOG_DIR`, `LOG_LEVEL`, `LOG_LEVELS=module:DEBUG`, `LOG_JSON`, `LOG_CONSOLE`,
`LOG_MAX_BYTES` (10 Mo), `LOG_BACKUPS` (5), `LOG_RETENTION_DAYS` (30),
`LOG_QUERIES` (false).

## Catalogue d'evenements

| Evenement | Champs principaux |
|---|---|
| `http.request.end` | method, route, status, duration_ms, client |
| `http.request.error` | route, method, exc_type |
| `auth.login.success|failure` | ip, user, reason |
| `auth.ratelimit` | ip |
| `admin.action` | action, target, session, ip |
| `source.call.end|error` | source, count, duration_ms |
| `router.decision` | level_num, intents, domains, tools |
| `llm.call.end|error` | kind, model, provider, duration_ms, tokens |
| `corpus.index.end|error` | chunks, added, updated, removed, seconds |
| `corpus.mutation.*` | path, layer/action |
| `corpus.dedup.report|apply` | groups, removed |
| `corpus.verify.end` | checked, errors, warnings, infos, fixed |
| `circuit.open|close|half_open` | source |
| `exception.suppressed` | location |
| `thread.exception`, `asyncio.exception`, `process.exception` | pile |

## Exploitation

```bash
jq -c 'select(.level=="ERROR")' data/logs/app.jsonl
jq -c 'select(.request_id=="ab12cd34")' data/logs/*.jsonl
```

La purge supprime les fichiers de plus de 30 jours, jamais le flux actif.
