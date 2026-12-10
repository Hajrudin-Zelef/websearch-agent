# sources/registry.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Registre des sources : metadonnees uniques (cle, cout, latence, timeout, quota).
**Emplacement** : `sources/registry.py`

## API publique

- `class SourceMeta`
- `def meta(tool: str)` — Metadonnees d'un outil, avec des valeurs sures par defaut.
- `def is_slow(tool: str)`
- `def is_paid(tool: str)`
- `def quota(tool: str)`
- `def canary_sources()`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_migrations.py`
- `tests/test_router.py`
- `tests/test_secrets.py`
- `tests/test_source_groups.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_registry.py`
- `tests/test_upgrade.py`

## Points de vigilance

- Aucun point de vigilance automatique.
