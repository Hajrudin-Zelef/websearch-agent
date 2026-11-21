# sources/router.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Routeur intelligent ultra-performant — version optimisee.
**Emplacement** : `sources/router.py`

## API publique

- `def route_query(query: str)` — Route intelligemment — MoE scoring dynamique pour chaque requête.

## Dépendances

- `core.circuit_breaker`
- `core.logging_setup`
- `core.secrets`
- `core.settings`
- `core.source_health`
- `sources`
- `sources.registry`
- `sources.selection`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `exception.suppressed`
- `router.decision`

## Tests associés

- `tests/test_admin_keys.py`
- `tests/test_chat_stream.py`
- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_deepsearch.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_memory_tokens.py`
- `tests/test_provider_breaker.py`
- `tests/test_rag_auth.py`
- `tests/test_rag_routes.py`
- `tests/test_router.py`
- `tests/test_secrets.py`
- `tests/test_settings_contract.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_registry.py`
- `tests/test_systemctl.py`

## Points de vigilance

- 3 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
