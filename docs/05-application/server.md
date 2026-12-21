# server.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Serveur FastAPI — bootstrap et montage des routes.
**Emplacement** : `server.py`

## API publique

- `class BodySizeLimitMiddleware`
- `async def add_security_headers(request: Request, call_next)`
- `async def block_docs_in_production(request: Request, call_next)`
- `async def admin_auth(request: Request, call_next)` — Protege les routes admin avec authentification.
- `async def csrf_protection(request: Request, call_next)` — Vérifie le token CSRF sur les routes admin mutantes (POST/PUT/DELETE).
- `async def api_index()` — Liste les endpoints publics, sans authentification.
- `async def root()`
- `async def admin_root()`
- `async def assetlinks()` — Statement list pour la Trusted Web Activity.
- `async def shutdown_event()`
- `async def startup_event()` — Start background cleanup task.

## Dépendances

- `core`
- `core.activity_rollup`
- `core.alerts`
- `core.doctor`
- `core.logging_setup`
- `core.monitoring`
- `core.settings`
- `core.system_health`
- `core.version`
- `routes.activity`
- `routes.admin`
- `routes.api`
- `routes.auth`
- `routes.chunk`
- `routes.corpus_admin`
- `routes.deepsearch`
- `routes.docs_public`
- `routes.feedback`
- `routes.oauth`
- `routes.rag`
- `routes.rate_limit`
- `routes.sources_admin`
- `sources`
- `sources.content_extractor`
- `sources.registry`
- `sources.router`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- `corpus.warm`
- `exception.suppressed`
- `sources.ready`

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_warm.py`
- `tests/test_csrf.py`
- `tests/test_docs.py`
- `tests/test_integration.py`
- `tests/test_metrics_ui.py`
- `tests/test_no_prints.py`
- `tests/test_oauth.py`
- `tests/test_observability_ui.py`
- `tests/test_public_docs.py`
- `tests/test_rag_contract.py`
- `tests/test_routes.py`
- `tests/test_settings_contract.py`

## Points de vigilance

- 13 bloc(s) `except Exception` (chacun est journalise).
