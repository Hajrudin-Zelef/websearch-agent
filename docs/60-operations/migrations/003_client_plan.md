# migrations/003_client_plan.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Migration 003 : ajout du plan client (basic / standard / unlimited).
**Emplacement** : `migrations/003_client_plan.py`

## API publique

- `def migrate_003_client_plan()`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_client_plans.py`

## Points de vigilance

- Aucun point de vigilance automatique.
