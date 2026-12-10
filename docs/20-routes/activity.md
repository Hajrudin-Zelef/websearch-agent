# routes/activity.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Activite API : agregats, exploration et logs des appels (table api_calls).
**Emplacement** : `routes/activity.py`

## API publique

- `def overview(rng_q: str=Query('24h', alias='range'), ai: int=0)`
- `def explore(rng_q: str=Query('24h', alias='range'), metric: str='requests', group: str='model', top: int=8, ai: int=0)`
- `def logs(rng_q: str=Query('24h', alias='range'), status: str='', model: str='', app: str='', ip: str='', q: str='', limit: int=50, offset: int=0, ai: int=0, sort: str='ts', direction: str=Query('desc', alias='dir'))`
- `def export(rng_q: str=Query('24h', alias='range'), status: str='', model: str='', app: str='', ip: str='', q: str='', ai: int=0, sort: str='ts', direction: str=Query('desc', alias='dir'), fmt: str=Query('csv', alias='format'))`
- `def trends(rng_q: str=Query('24h', alias='range'), ai: int=0)`
- `def recent_errors(since: float=0, minutes: int=15)`
- `def sources_view(rng_q: str=Query('24h', alias='range'))`
- `def slow(rng_q: str=Query('24h', alias='range'), by: str='duration', limit: int=10, ai: int=0)`
- `def budget()`
- `def anonymize_ips()` — Masque les IP des lignes existantes (idempotent).
- `def alerts_view()`
- `def call_detail(call_id: int)`

## Dépendances

- `core`
- `core.circuit_breaker`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_admin_ia.py`
- `tests/test_dashboard_ui.py`
- `tests/test_feedback_ui.py`
- `tests/test_metrics_ui.py`
- `tests/test_observability_ui.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
