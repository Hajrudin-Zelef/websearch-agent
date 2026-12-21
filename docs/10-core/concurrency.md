# core/concurrency.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Limiteur de concurrence : protege le service contre la saturation.
**Emplacement** : `core/concurrency.py`

## API publique

- `class TooBusy` — Aucune place disponible dans le delai d'attente.
- `class ConcurrencyLimiter`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_auto_fr_labels.py`
- `tests/test_plans_concurrency.py`
- `tests/test_run_fr_labels.py`
- `tests/test_system_health.py`

## Points de vigilance

- Aucun point de vigilance automatique.
