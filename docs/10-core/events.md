# core/events.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Events system — dispatch webhook asynchrone.
**Emplacement** : `core/events.py`

## API publique

- `async def fire_webhook(event_type: str, data: dict[str, Any])` — Envoie un evenement webhook de maniere asynchrone.

## Dépendances

- `core.settings`
- `core.ssrf`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_events.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_metrics_ui.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
