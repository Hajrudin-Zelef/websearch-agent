# sources/tavily.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Tavily — recherche web via l'API Tavily.
**Emplacement** : `sources/tavily.py`

## API publique

- `def tavily_search(query: str, max_results: int=5, time_range: str | None=None, include_domains: list[str] | None=None, exclude_domains: list[str] | None=None)` — Recherche web via Tavily et retourne des resultats structures.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_router.py`
- `tests/test_source_telemetry.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
