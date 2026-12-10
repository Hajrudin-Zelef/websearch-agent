# routes/deepsearch.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : /deepsearch — recherche consolidee (corpus + web) avec synthese LLM citee.
**Emplacement** : `routes/deepsearch.py`

## API publique

- `class DeepSearchRequest`
- `async def deepsearch(payload: DeepSearchRequest, request: Request)`
- `async def deepsearch_admin(payload: DeepSearchRequest, request: Request)`
- `async def get_settings(request: Request)`
- `async def update_settings(request: Request)`
- `async def models_catalog(request: Request, refresh: bool=False)`
- `async def usage(request: Request, limit: int=50)`

## Dépendances

- `clients`
- `core`
- `core.concurrency`
- `core.logging_setup`
- `core.monitoring`
- `core.settings`
- `routes.guards`
- `routes.oauth`
- `routes.rate_limit`
- `sources`
- `sources.deepsearch_answer`
- `sources.pipeline`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- `deepsearch.end`

## Tests associés

- `tests/test_corpus_ui.py`
- `tests/test_deepsearch.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`
- `tests/test_plans_concurrency.py`
- `tests/test_rag_contract.py`
- `tests/test_routes.py`
- `tests/test_search_enrich.py`

## Points de vigilance

- 3 bloc(s) `except Exception` (chacun est journalise).
