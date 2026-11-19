# core/plans.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Paliers clients : capacites accordees selon le plan.
**Emplacement** : `core/plans.py`

## API publique

- `class PlanSpec`
- `def get(name: str | None)`
- `def for_client(client: dict | None)`
- `def effective_rate_limit(client: dict)` — Le rate_limit explicite du client prime ; sinon celui du plan.
- `def allows_model(plan: PlanSpec, tier: str)`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_client_plans.py`
- `tests/test_plans_concurrency.py`

## Points de vigilance

- Aucun point de vigilance automatique.
