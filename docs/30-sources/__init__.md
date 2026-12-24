# sources/__init__.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Package sources — point d'entree unique pour toutes les sources de donnees.
**Emplacement** : `sources/__init__.py`

## API publique

- `def get_source(name: str)` — Retourne la fonction de recherche d'une source par son nom (lazy).
- `def list_sources()` — Retourne la liste des sources avec leurs metadonnees.
- `def search(source_name: str, query: str, **kwargs)` — Recherche unifiee — appelle la bonne source par son nom (lazy).
- `def smart_search(query: str, max_results: int=5)` — Recherche intelligente — route automatiquement vers les sources pertinentes.

## Dépendances

- `core.logging_setup`
- `core.source_telemetry`
- `sources`
- `sources._base`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `source.call.budget`
- `source.call.error`

## Tests associés

- `tests/test_collect_fetch.py`
- `tests/test_empty_completion.py`
- `tests/test_jina_reader.py`
- `tests/test_settings_contract.py`
- `tests/test_source_telemetry.py`
- `tests/test_sources_adapters.py`
- `tests/test_sources_new.py`
- `tests/test_write_lock.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
