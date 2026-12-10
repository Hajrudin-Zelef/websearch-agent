# routes/guards.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Garde-fous de concurrence pour les routes couteuses.
**Emplacement** : `routes/guards.py`

## API publique

- `def is_admin_request(request)` — Vrai si la requete porte une session admin valide (interface integree).
- `def admin_as_client(request)` — Client virtuel illimite pour l'interface d'administration.
- `async def concurrency_slot(client: dict | None, client_ip: str)`
- `def require_feature(client: dict | None, feature: str)` — Refuse une fonctionnalite non incluse dans le plan du client.

## Dépendances

- `core`
- `core.concurrency`
- `routes.auth`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_diagnostic.py`
- `tests/test_plans_concurrency.py`
- `tests/test_system_health.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
