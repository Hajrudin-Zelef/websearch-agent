# routes/rag.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Routes RAG — /rag/search, /rag/status, /rag/corpora.
**Emplacement** : `routes/rag.py`

## API publique

- `class RagSearchRequest`
- `async def rag_search(payload: RagSearchRequest, request: Request)`
- `async def rag_status(request: Request)`
- `async def rag_corpora(request: Request)`

## Dépendances

- `clients`
- `core`
- `core.api_calls`
- `routes.oauth`
- `routes.rate_limit`
- `sources`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_auth_security.py`
- `tests/test_client_plans.py`
- `tests/test_collect_clean.py`
- `tests/test_collect_fetch.py`
- `tests/test_collect_format.py`
- `tests/test_corpus.py`
- `tests/test_corpus_render.py`
- `tests/test_corpus_warm.py`
- `tests/test_crosslingual.py`
- `tests/test_csrf.py`
- `tests/test_feedback_contract.py`
- `tests/test_fr_labeling.py`
- `tests/test_fr_labels_index.py`
- `tests/test_import_livraisons.py`
- `tests/test_merge.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_rag_auth.py`
- `tests/test_rag_contract.py`
- `tests/test_rag_eval.py`
- `tests/test_rag_routes.py`
- `tests/test_router.py`
- `tests/test_routes.py`
- `tests/test_search_enrich.py`
- `tests/test_secrets_resilience.py`
- `tests/test_source_groups.py`
- `tests/test_sources_health_api.py`
- `tests/test_totp_persistence.py`
- `tests/test_upgrade.py`

## Points de vigilance

- 6 bloc(s) `except Exception` (chacun est journalise).
