# core/password.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Gestion sécurisée des mots de passe — Argon2id + migration legacy.
**Emplacement** : `core/password.py`

## API publique

- `def hash_password(plain: str)` — Hash un mot de passe avec Argon2id.
- `def verify_password(plain: str, stored: str)` — Vérifie un mot de passe contre un hash Argon2id.
- `def migrate_legacy_password(env_path: Path)` — Migration rétrocompatible: ADMIN_PASSWORD (clair) → ADMIN_PASSWORD_HASH.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_auth_security.py`
- `tests/test_integration.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`

## Points de vigilance

- Aucun point de vigilance automatique.
