# sources/wikipedia_en.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Wikipedia EN — recherche via l'API officielle (en.wikipedia.org).
**Emplacement** : `sources/wikipedia_en.py`

## API publique

- `def wikipedia_en_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche Wikipedia EN et retourne une liste de resultats.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_source_groups.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
