# sources/firecrawl_search.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Firecrawl Search — recherche web avec extraction de contenu complet.
**Emplacement** : `sources/firecrawl_search.py`

## API publique

- `def firecrawl_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via Firecrawl avec extraction de contenu.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_router.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
