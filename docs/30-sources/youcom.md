# sources/youcom.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : You.com — recherche web (POST ydc-index.io/v1/search). Pool de cles.
**Emplacement** : `sources/youcom.py`

## API publique

- `def youcom_search(query: str, max_results: int=5, time_range: str | None=None, include_domains=None, exclude_domains=None)`

## Dépendances

- `core.secrets`
- `sources`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_admin_sources.py`
- `tests/test_sources_new.py`

## Points de vigilance

- Aucun point de vigilance automatique.
