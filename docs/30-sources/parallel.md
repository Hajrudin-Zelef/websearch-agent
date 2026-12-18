# sources/parallel.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Parallel AI — recherche web (POST api.parallel.ai/v1beta/search).
**Emplacement** : `sources/parallel.py`

## API publique

- `def parallel_search(query: str, max_results: int=5, time_range: str | None=None)`

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus.py`
- `tests/test_sources_new.py`

## Points de vigilance

- Aucun point de vigilance automatique.
