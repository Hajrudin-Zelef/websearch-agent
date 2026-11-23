# sources/oxylabs.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Oxylabs — recherche web (POST webapi.oxylabs.io/v1/search).
**Emplacement** : `sources/oxylabs.py`

## API publique

- `def oxylabs_search(query: str, max_results: int=5, time_range: str | None=None)` — time_range est ignore : Oxylabs rejette tout champ inconnu (400).

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_source_groups.py`
- `tests/test_sources_new.py`

## Points de vigilance

- Aucun point de vigilance automatique.
