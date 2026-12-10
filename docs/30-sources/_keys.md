# sources/_keys.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Rotation de cles multiples pour un provider (401/402/403 = cle morte, 429 = pause).
**Emplacement** : `sources/_keys.py`

## API publique

- `def is_dead(provider: str, key: str)`
- `def mark_dead(provider: str, key: str)`
- `def mark_cooldown(provider: str, key: str, seconds: int=300)`
- `def alive(provider: str, keys: list[str])`
- `def state_of(provider: str, key: str)` — alive | dead | cooldown (pour l'admin, jamais de valeur).
- `def cooldown_until(provider: str, key: str)` — Fin de pause (epoch) ou None.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity_alerts.py`
- `tests/test_admin_keys.py`
- `tests/test_admin_sources.py`
- `tests/test_apikeys.py`
- `tests/test_doctor.py`
- `tests/test_secrets.py`
- `tests/test_settings_contract.py`
- `tests/test_upgrade.py`

## Points de vigilance

- Aucun point de vigilance automatique.
