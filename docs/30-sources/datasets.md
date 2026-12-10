# sources/datasets.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Datasets — recherche dans un index local de ~1000 datasets publics.
**Emplacement** : `sources/datasets.py`

## API publique

- `def datasets_search(query: str='', max_results: int=10, time_range: str | None=None)` — Recherche des datasets publics par mots-cles.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_groups.py`
- `tests/test_integration.py`
- `tests/test_release_hygiene.py`
- `tests/test_router.py`
- `tests/test_routes.py`
- `tests/test_source_groups.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
