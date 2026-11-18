# sources/brave.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Brave Search — recherche web via l'API Brave Search.
**Emplacement** : `sources/brave.py`

## API publique

- `def brave_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via Brave Search et retourne des resultats structures.

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_budget.py`
- `tests/test_health_selection.py`
- `tests/test_merge.py`
- `tests/test_router.py`
- `tests/test_secrets.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
