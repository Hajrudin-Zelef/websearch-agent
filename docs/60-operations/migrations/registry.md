# migrations/registry.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Registre des migrations applicatives.
**Emplacement** : `migrations/registry.py`

## API publique

- `def applied()`
- `def pending()`
- `def mark(version: int)`
- `def run_pending()` — Applique les migrations en attente et les marque. Retourne les versions.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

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
