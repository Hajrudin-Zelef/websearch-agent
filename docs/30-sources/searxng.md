# sources/searxng.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source SearXNG — recherche web via une instance SearXNG self-hosted ou publique.
**Emplacement** : `sources/searxng.py`

## API publique

- `def searxng_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via SearXNG et retourne des resultats structures.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_router.py`
- `tests/test_sources_adapters.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
