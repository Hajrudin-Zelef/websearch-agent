# core/api_calls.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Journal des appels API : une ligne par requete (module Threads / Activity).
**Emplacement** : `core/api_calls.py`

## API publique

- `def configure(db_path: str | Path)` — Bascule le journal sur une autre base (tests, deploiement).
- `def flush()` — Attend la fin des ecritures en file (utile aux tests).
- `def meta_get(key: str, default: str | None=None)`
- `def meta_set(key: str, value: str)`
- `def new_ctx()`
- `def note(**kw)` — Enrichit l'appel HTTP en cours (modele, tokens, cout, sources...).
- `def lookup(request_id: str)` — Retourne l'appel journalise pour un request_id (ou None).
- `def add_llm(entry: dict)`
- `def retention_days()` — Duree de conservation des appels/spans (reglable dans Parametres).
- `def purge_now()` — Supprime appels et spans plus anciens que la retention. Retourne le total.
- `def mask_ip(value: str | None)` — Masque une IP : IPv4 -> dernier octet a 0, IPv6 -> /48, invalide -> "".
- `def anonymize_existing()` — Masque les IP deja stockees (idempotent). Retourne le nombre de lignes.
- `def maybe_backfill()` — Anonymise une seule fois les lignes anterieures a l'activation.
- `def record_http(scope, request_id: str, ctx: dict, status: int, duration_ms: float)`

## Dépendances

- `core.settings`

## Données et effets de bord

- Acces a une base SQLite locale.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_corpus_ui.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`

## Points de vigilance

- 5 bloc(s) `except Exception` (chacun est journalise).
