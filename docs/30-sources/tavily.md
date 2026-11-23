# sources/tavily.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Tavily — recherche web via l'API Tavily.
**Emplacement** : `sources/tavily.py`

## API publique

- `def tavily_search(query: str, max_results: int=5, time_range: str | None=None, include_domains: list[str] | None=None, exclude_domains: list[str] | None=None)` — Recherche web via Tavily et retourne des resultats structures.

## Dépendances

- `core.secrets`
- `sources`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_admin_sources.py`
- `tests/test_budget.py`
- `tests/test_deepsearch.py`
- `tests/test_groups.py`
- `tests/test_merge.py`
- `tests/test_parser.py`
- `tests/test_source_groups.py`
- `tests/test_source_telemetry.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_new.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
