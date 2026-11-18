# migrations/002_drop_plaintext_keys.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Migration 002: Suppression des colonnes api_key et client_secret en clair.
**Emplacement** : `migrations/002_drop_plaintext_keys.py`

## API publique

- `def migrate_002_drop_plaintext_keys()` — Supprime les colonnes api_key et client_secret en clair de la table clients.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_apikeys.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
