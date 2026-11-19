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
- `async def root()`
- `async def admin_root()`
- `async def shutdown_event()`
- `async def startup_event()` — Start background cleanup task.

## Dépendances

- `core.logging_setup`
- `core.monitoring`
- `routes.admin`
- `routes.api`
- `routes.auth`
- `routes.corpus_admin`
- `routes.deepsearch`
- `routes.oauth`
- `routes.rag`
- `routes.rate_limit`
- `routes.sources_admin`
- `sources`
- `sources.content_extractor`
- `sources.router`

## Données et effets de bord

- Acces a une base SQLite locale.
- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`
- `sources.ready`

## Tests associés

- `tests/test_corpus_admin.py`
- `tests/test_csrf.py`
- `tests/test_docs.py`
- `tests/test_integration.py`
- `tests/test_no_prints.py`
- `tests/test_oauth.py`
- `tests/test_routes.py`

## Points de vigilance

- 7 bloc(s) `except Exception` (chacun est journalise).
