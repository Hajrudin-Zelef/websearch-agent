# core/tools.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Registry des outils de recherche — definitions, dispatch, filtres.
**Emplacement** : `core/tools.py`

## API publique

- `def with_chat_tools(routed_tools: list[str] | None)` — Complete les outils routes avec les outils locaux disponibles pour /chat.

## Dépendances

- `sources`
- `sources.router`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_cache.py`
- `tests/test_corpus.py`
- `tests/test_corpus_export.py`
- `tests/test_corpus_tool.py`
- `tests/test_deepsearch.py`
- `tests/test_parser.py`
- `tests/test_plans_concurrency.py`
- `tests/test_rag_contract.py`
- `tests/test_router.py`
- `tests/test_search_enrich.py`
- `tests/test_search_read_top.py`
- `tests/test_search_relevance.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
