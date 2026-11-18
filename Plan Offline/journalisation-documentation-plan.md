# Journalisation et documentation — plan d'exécution

> Rédigé le 2026-11-18. Décisions validées : français, un `.md` par fichier (~135),
> requêtes jamais loggées en clair par défaut, rotation 10 Mo × 5 + purge 30 j,
> carte des tests unique, `docs-users/` intact, un commit par lot + push.
> État : **terminé** (L1-L3, D1-D4).

## Constat mesuré

- 167 blocs `except` applicatifs : **86 sans log ni raise**.
- **47 `print()` dans `sources/`** (invisibles en production).
- Logs actuels : texte rotatif `data/websearch-agent.log`, audit séparé, `basicConfig(INFO)`.
  Pas de JSON, pas de `request_id`, pas de redaction, pas de log d'accès structuré.
- Surface : ~56 fichiers Python applicatifs, 37 fichiers admin, 10 fichiers d'exploitation,
  5 scripts, 29 tests → **~135 documents**.

## Contraintes globales

- Français ; identifiants de code en anglais.
- `docs-users/` non modifié ; doc technique dans `docs/`.
- Secrets jamais loggés (redaction deny-by-default) ; `LOG_QUERIES=true` pour opt-in.
- Rétention : 10 Mo × 5 par flux ; purge 30 jours.
- Chaque lot : tests verts + smoke + commit + push.

## Lot L1 — Socle de logs

**Créer `core/logging_setup.py`**
- `configure_logging()` idempotent : console texte (dev) + JSONL (prod).
- Flux : `app`, `access`, `audit`, `corpus` (loggers `websearch-agent[.access|.audit|.corpus]`).
- `request_id` en `ContextVar` + middleware ASGI (UUID court, header `X-Request-ID`).
- `RedactionFilter` : clés sensibles + motifs `ghp_…`, `github_pat_…`, `sk-…`, `Bearer …`.
- `log_event(logger, event, level, msg, **fields)` : champs promus au premier niveau.
- `install_exception_hooks(app)` : FastAPI, `sys.excepthook`, asyncio.
- `purge_old_logs()` (30 j).

**Compatibilité** : conserver `data/websearch-agent.log` (texte, lisible par l'UI admin)
et `data/audit.log`, en plus des JSONL `data/logs/*.jsonl`.

**Tests** : `tests/test_logging.py`, `tests/test_logging_redaction.py`.

## Lot L2 — Zéro erreur silencieuse

- Politique : tout `except` logge (`debug` bénin, `warning` fail-open, `error` inattendu
  avec `exc_info`) ou relance.
- Corriger les 86 handlers ; remplacer les 47 `print` de `sources/`.
- `tests/test_no_silent_errors.py` (AST + allowlist `# silent-ok: <raison>`),
  `tests/test_no_prints.py`.

## Lot L3 — Instrumentation

Catalogue d'événements (documenté dans `docs/00-architecture/logging.md`) :
`http.request.*`, `auth.login.*`, `auth.session.*`, `auth.ratelimit`, `admin.action`,
`source.call.*`, `llm.call.*`, `corpus.index.*`, `corpus.mutation.*`, `corpus.dedup.*`,
`corpus.verify.*`, `corpus.export|sync.*`, `job.*`, `cache.*`, `security.ssrf.blocked`,
`app.startup|shutdown`.

## Lot D1 — Squelette et garde-fous

- `docs/README.md` (index généré), `scripts/gen_docs_index.py --check`.
- `tests/test_docs_coverage.py` : un `.md` par fichier applicatif (allowlist).
- `tests/test_docs_quality.py` : sections obligatoires, liens, pas de TODO.
- `scripts/gen_config_docs.py --check`, `scripts/gen_api_docs.py --check`.

Template par fichier : Rôle · Entrées/Sorties · API publique · Données · **Événements
loggés** · Dépendances · Tests · Vigilance.

## Lot D2 — Architecture, ADR, runbooks

- `docs/00-architecture/` : vue d'ensemble, cycle requête, données, sécurité,
  configuration (générée), logging, erreurs.
- `docs/40-corpus/` : format chunk, overlay, tombstones, historique, dedup, export/sync.
- `docs/90-adr/` : overlay, historique natif, tombstones, dedup, BM25, mémoire.
- `docs/95-runbooks/` : incident, corpus corrompu, OOM, restauration, rotation, sync.

## Lot D3 — Docs cœur, routes, sources, corpus

`docs/10-core/` (12), `docs/20-routes/` (8), `docs/30-sources/` (30),
`docs/40-corpus/` (6), `docs/70-tests/carte-tests.md`.

## Lot D4 — Admin, ops, scripts

`docs/50-admin-ui/` (35 + un doc pour `vendor/`), `docs/60-operations/`
(Docker, compose, nginx, systemd, install/backup/restore/entrypoint, 5 scripts,
migrations), `docs/80-api/` (générés).

## Vérification finale

```bash
pytest tests/test_no_silent_errors.py tests/test_logging.py \
       tests/test_logging_redaction.py tests/test_docs_coverage.py \
       tests/test_docs_quality.py -q
python scripts/gen_config_docs.py --check
python scripts/gen_api_docs.py --check
grep -RE 'ghp_|github_pat_|sk-[A-Za-z0-9]{10,}' data/logs/*.jsonl   # vide
```

## État d'exécution (2026-11-18)

| Lot | État | Preuve |
|---|---|---|
| L1 socle | **fait** | `core/logging_setup.py`, 4 flux JSONL, request_id, redaction, purge ; 12 tests |
| L2 zéro silence | **fait** | 77 handlers instrumentes, hooks thread/asyncio/sys ; tests AST bloquants |
| L3 instrumentation | **fait** | source/router/LLM/auth/corpus/circuit ; 4 tests d'événements |
| D1 garde-fous | **fait** | `gen_docs.py`, `gen_config_docs.py`, `gen_api_docs.py` + 5 tests |
| D2 architecture/ADR/runbooks | **fait** | 7 + 6 + 6 documents |
| D3/D4 docs par fichier | **fait** | **146 fichiers md** (118 générés + guides) |
| Vérification | **fait** | 349 passed (8 échecs pré-existants `test_router`) |

## Effort

L1 0,5 j · L2 1 j · L3 1 j · D1 0,5 j · D2 0,5 j · D3 1 j · D4 1 j → **~5,5 j**.
