# sources/pipeline.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Pipeline de recuperation web reutilisable (search + deepsearch).
**Emplacement** : `sources/pipeline.py`

## API publique

- `def retrieve_web(query: str, max_results: int=8, time_range: str | None=None, include_domains: list[str] | None=None, exclude_domains: list[str] | None=None, max_sources: int | None=None, origin: str='deepsearch', multi: bool=False)`

## Dépendances

- `core.circuit_breaker`
- `core.source_telemetry`
- `core.tools`
- `sources`
- `sources._base`
- `sources.clean`
- `sources.merge`
- `sources.router`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_tmux.py`
- `tests/test_search_enrich.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
