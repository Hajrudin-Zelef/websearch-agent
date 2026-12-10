# routes/feedback.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Feedback qualité : vote 👍/👎 sur les réponses et file de correction.
**Emplacement** : `routes/feedback.py`

## API publique

- `class FeedbackRequest`
- `class ResolveRequest`
- `async def submit(payload: FeedbackRequest, request: Request)`
- `async def list_feedback(request: Request, rng: str=Query('7d', alias='range'), rating: str='')`
- `async def resolve_feedback(item_id: str, payload: ResolveRequest, request: Request)`

## Dépendances

- `core`
- `routes.guards`
- `routes.oauth`
- `routes.rate_limit`

## Données et effets de bord

- Acces a une base SQLite locale.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_backup_restore.py`
- `tests/test_corpus_ui.py`
- `tests/test_feedback.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
