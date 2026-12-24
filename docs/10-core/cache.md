# core/cache.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Cache LRU en memoire — resultats de recherche avec TTL.
**Emplacement** : `core/cache.py`

## API publique

- Aucune API publique (module interne).

## Dépendances

- `core.logging_setup`
- `core.monitoring`
- `core.settings`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_admin_keys.py`
- `tests/test_admin_sources.py`
- `tests/test_cache.py`
- `tests/test_corpus.py`
- `tests/test_corpus_tool.py`
- `tests/test_corpus_ui.py`
- `tests/test_crosslingual.py`
- `tests/test_dashboard_ui.py`
- `tests/test_deepsearch.py`
- `tests/test_integration.py`
- `tests/test_jina_reader.py`
- `tests/test_metrics_ui.py`
- `tests/test_no_silent_errors.py`
- `tests/test_rag_contract.py`
- `tests/test_search_enrich.py`
- `tests/test_search_relevance.py`
- `tests/test_secrets.py`
- `tests/test_secrets_resilience.py`
- `tests/test_settings.py`
- `tests/test_settings_contract.py`
- `tests/test_settings_resilience.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
