# core/activity_rollup.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Agrégation horaire du journal d'appels.
**Emplacement** : `core/activity_rollup.py`

## API publique

- `def enabled(now: float | None=None)` — Vrai si le volume justifie l'agrégation (cache 5 min).
- `def rollup(now: float | None=None)` — Agrège les heures complètes depuis la dernière heure connue.
- `def rollup_if_needed()`
- `def hours(since: float, until: float)` — Heures agrégées disponibles dans [since, until).
- `async def run_loop()`

## Dépendances

- `core`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
