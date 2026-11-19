# routes/guards.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Garde-fous de concurrence pour les routes couteuses.
**Emplacement** : `routes/guards.py`

## API publique

- `async def concurrency_slot(client: dict | None, client_ip: str)`
- `def require_feature(client: dict | None, feature: str)` — Refuse une fonctionnalite non incluse dans le plan du client.

## Dépendances

- `core`
- `core.concurrency`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_plans_concurrency.py`

## Points de vigilance

- Aucun point de vigilance automatique.
