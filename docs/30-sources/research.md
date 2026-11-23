# sources/research.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Research — recherche approfondie via sources primaires.
**Emplacement** : `sources/research.py`

## API publique

- `def research_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche approfondie — combine Wikipedia + web search.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_groups.py`
- `tests/test_source_groups.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
