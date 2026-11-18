# sources/duckduckgo.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source DuckDuckGo — recherche web via ddgs (sans API key).
**Emplacement** : `sources/duckduckgo.py`

## API publique

- `def duckduckgo_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via DuckDuckGo et retourne des resultats structures.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_merge.py`
- `tests/test_router.py`
- `tests/test_sources_adapters.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
