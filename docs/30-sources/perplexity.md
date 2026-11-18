# sources/perplexity.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Perplexity — recherche web via l'API Perplexity (sonar).
**Emplacement** : `sources/perplexity.py`

## API publique

- `def perplexity_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via Perplexity sonar et retourne des resultats structures.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_parser.py`
- `tests/test_router.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
