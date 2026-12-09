# core/system_health.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Santé système du conteneur — cgroup v2 + /proc, sans dépendance externe.
**Emplacement** : `core/system_health.py`

## API publique

- `def snapshot()`
- `def get_health()`
- `def start_sampler()`

## Dépendances

- `core.concurrency`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_metrics_ui.py`
- `tests/test_observability_ui.py`
- `tests/test_system_health.py`

## Points de vigilance

- 5 bloc(s) `except Exception` (chacun est journalise).
