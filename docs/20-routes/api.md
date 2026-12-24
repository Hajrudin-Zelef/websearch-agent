# routes/api.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Routes API principales — /chat, /search, /datasets, /health, /threads.
**Emplacement** : `routes/api.py`

## API publique

- `class SearchResponseCache` — Cache in-memory pour /search reponses avec single-flight protection.
- `class ChatRequest`
- `class ChatResponse`
- `async def chat(req: ChatRequest, request: Request)`
- `async def list_datasets(query: str=Query('', max_length=500), max_results: int=Query(10, ge=1, le=100), request: Request=None)` — Recherche datasets. En production: admin ou scope 'read' requis.
- `async def health()` — Health check verifie DB + memoire (+ version et sources actives).
- `async def metrics(request: Request)` — Metriques detaillees — protection admin ou scope admin/read en production.
- `class SearchSource`
- `class SearchResponse`
- `async def search(q: str=Query(..., min_length=1, max_length=500), max_results: int=Query(10, ge=1, le=30), time_range: str | None=Query(None, description='Filtrer par fraicheur: day, week, month, year'), include_domains: str | None=Query(None, description='Domaines a inclure (separes par virgule)'), exclude_domains: str | None=Query(None, description='Domaines a exclure (separes par virgule)'), read_top: int=Query(0, ge=0, le=3, description='Lit le contenu des N premiers resultats'), request: Request=None)` — Endpoint de recherche structuree pour providers externes (DSH).
- `class ThreadSummary`
- `class ThreadDetail`
- `async def get_threads(request: Request)` — Liste les threads. En production: admin ou scope 'read' requis.
- `async def get_thread_detail(thread_id: str, request: Request)` — Detail d'un thread. En production: admin ou scope 'read' requis.
- `async def remove_thread(thread_id: str, request: Request)` — Supprime un thread. En production: admin ou scope 'write' requis.
- `async def get_thread_ctx(thread_id: str, request: Request)` — Contexte d'un thread. En production: admin ou scope 'read' requis.

## Dépendances

- `agent`
- `clients`
- `core`
- `core.api_calls`
- `core.cache`
- `core.circuit_breaker`
- `core.events`
- `core.logging_setup`
- `core.memory`
- `core.monitoring`
- `core.opencode`
- `core.prompts`
- `core.settings`
- `core.source_telemetry`
- `core.tools`
- `core.version`
- `routes.auth`
- `routes.guards`
- `routes.oauth`
- `routes.rate_limit`
- `sources`
- `sources._base`
- `sources.clean`
- `sources.content_extractor`
- `sources.datasets`
- `sources.merge`
- `sources.registry`
- `sources.router`
- `threads`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`
- `search.sources`

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_admin_ia.py`
- `tests/test_admin_keys.py`
- `tests/test_admin_mobile_cards.py`
- `tests/test_admin_sources.py`
- `tests/test_apikeys.py`
- `tests/test_auth_security.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_chat_stream.py`
- `tests/test_client_plans.py`
- `tests/test_collect_fetch.py`
- `tests/test_collect_format.py`
- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_store.py`
- `tests/test_corpus_ui.py`
- `tests/test_corpus_warm.py`
- `tests/test_deepsearch.py`
- `tests/test_diagnostic.py`
- `tests/test_docs_coverage.py`
- `tests/test_docs_users.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`
- `tests/test_integration.py`
- `tests/test_licenses.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`
- `tests/test_metrics_ui.py`
- `tests/test_oauth.py`
- `tests/test_observability_ui.py`
- `tests/test_plans_concurrency.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_public_docs.py`
- `tests/test_rag_auth.py`
- `tests/test_rag_contract.py`
- `tests/test_rag_routes.py`
- `tests/test_refusal.py`
- `tests/test_release_hygiene.py`
- `tests/test_router.py`
- `tests/test_routes.py`
- `tests/test_run_fr_labels.py`
- `tests/test_search_enrich.py`
- `tests/test_search_read_top.py`
- `tests/test_search_relevance.py`
- `tests/test_secrets.py`
- `tests/test_settings_contract.py`
- `tests/test_sources_health_api.py`
- `tests/test_system_health.py`
- `tests/test_upgrade.py`
- `tests/test_version.py`

## Points de vigilance

- 10 bloc(s) `except Exception` (chacun est journalise).
