# core/spans.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Etapes chronometrees d'un appel HTTP (waterfall) : routage, sources, LLM, synthese.
**Emplacement** : `core/spans.py`

## API publique

- `def add(name: str, kind: str, start_ts: float, dur_ms: float, ok: bool=True, detail: str | None=None)` — Ajoute une etape a l'appel en cours (sans effet hors requete).
- `def span(name: str, kind: str, detail: str | None=None)`
- `def submit_with_ctx(executor, fn, *args, **kwargs)` — executor.submit en propageant le contexte (les threads du pool ne l'heritent pas).

## Dépendances

- `core.api_calls`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
