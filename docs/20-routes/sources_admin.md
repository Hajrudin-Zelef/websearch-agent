# routes/sources_admin.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : API admin : sante et budget des sources.
**Emplacement** : `routes/sources_admin.py`

## API publique

- `async def sources_health()`

## Dépendances

- `core.source_health`
- `sources`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_sources_health_api.py`

## Points de vigilance

- Aucun point de vigilance automatique.
