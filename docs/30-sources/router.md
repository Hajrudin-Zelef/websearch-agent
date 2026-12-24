# sources/router.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Routeur intelligent ultra-performant — version optimisee.
**Emplacement** : `sources/router.py`

## API publique

- `def route_query(query: str, pick_tool: bool=True)` — Choisit UNE source : groupe actif + tirage aleatoire.
- `def route_multi(query: str, max_tools: int=3)` — Comme route_query, mais renvoie jusqu'a `max_tools` sources distinctes du groupe actif.

## Dépendances

- `core.logging_setup`
- `core.secrets`
- `core.settings`
- `sources`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `router.decision`

## Tests associés

- `tests/test_admin_keys.py`
- `tests/test_admin_sources.py`
- `tests/test_chat_stream.py`
- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_tool.py`
- `tests/test_deepsearch.py`
- `tests/test_diagnostic.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_memory_tokens.py`
- `tests/test_provider_breaker.py`
- `tests/test_public_docs.py`
- `tests/test_rag_auth.py`
- `tests/test_rag_contract.py`
- `tests/test_rag_routes.py`
- `tests/test_router.py`
- `tests/test_search_enrich.py`
- `tests/test_search_read_top.py`
- `tests/test_search_relevance.py`
- `tests/test_secrets.py`
- `tests/test_settings_contract.py`
- `tests/test_sources_health_api.py`
- `tests/test_system_health.py`
- `tests/test_systemctl.py`
- `tests/test_version.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
