# core/alerts.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Alertes : taux d'erreur 5xx, p95, budget LLM, anomalies (pic d'erreurs, IP trop active).
**Emplacement** : `core/alerts.py`

## API publique

- `def config()`
- `def evaluate(now=None)`
- `def history(limit: int=50)`
- `async def run_loop()`

## Dépendances

- `core`
- `core.events`
- `core.settings`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity_alerts.py`
- `tests/test_alerts_ui.py`
- `tests/test_observability_ui.py`

## Points de vigilance

- 4 bloc(s) `except Exception` (chacun est journalise).
