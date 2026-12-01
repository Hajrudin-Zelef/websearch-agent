# core/secrets.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Resolveur unique de secrets.
**Emplacement** : `core/secrets.py`

## API publique

- `def get_secret(name: str)` — Retourne le secret, ou une chaine vide s'il est absent ou factice.
- `def has_secret(name: str)`
- `def get_secret_pool(name: str)` — Cles multiples : NAME, NAME_2 ... NAME_9, ordre stable, sans doublon.
- `def mask(name: str)` — Representation masquee, sure pour les logs et l'API.
- `class contextlib_suppress`
- `def set_secret(name: str, value: str)` — Ecrit (ou supprime si vide) un secret dans settings.json + environnement.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_admin_keys.py`
- `tests/test_admin_sources.py`
- `tests/test_auth_security.py`
- `tests/test_docs_users.py`
- `tests/test_secrets.py`
- `tests/test_secrets_resilience.py`
- `tests/test_settings_contract.py`
- `tests/test_sources_new.py`

## Points de vigilance

- Aucun point de vigilance automatique.
