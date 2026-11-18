# sources/langsearch.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source LangSearch — recherche web via l'API LangSearch (langsearch.com).
**Emplacement** : `sources/langsearch.py`

## API publique

- `def langsearch_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via LangSearch et retourne des resultats structures.

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_sources_health_api.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
