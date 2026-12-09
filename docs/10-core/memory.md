# core/memory.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Resume glissant des threads longs (execution en arriere-plan).
**Emplacement** : `core/memory.py`

## API publique

- `def needs_summary(thread_id: str, threshold: int=DEFAULT_THRESHOLD)`
- `async def maybe_summarize(thread_id: str, model_id: str | None=None, threshold: int=DEFAULT_THRESHOLD)` — Condense les messages anciens si le thread depasse le seuil.

## Dépendances

- `core.model_catalog`
- `core.opencode`
- `core.secrets`
- `core.tokens`
- `threads`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_metrics_ui.py`
- `tests/test_system_health.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
