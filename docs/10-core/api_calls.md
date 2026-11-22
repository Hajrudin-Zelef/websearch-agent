# core/api_calls.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Journal des appels API : une ligne par requete (module Threads / Activity).
**Emplacement** : `core/api_calls.py`

## API publique

- `def new_ctx()`
- `def note(**kw)` — Enrichit l'appel HTTP en cours (modele, tokens, cout, sources...).
- `def add_llm(entry: dict)`
- `def record_http(scope, request_id: str, ctx: dict, status: int, duration_ms: float)`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
