# core/crosslingual.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Traduction cross-lingue des requetes RAG (FR -> EN) pour le corpus anglophone.
**Emplacement** : `core/crosslingual.py`

## API publique

- `class HTTPError`
- `def reset()`
- `def enabled()`
- `def looks_french(query: str)`
- `def keywords_en(text: str)` — Requete mots-cles : retire les mots interrogatifs de la traduction.
- `def translate(query: str, budget_ms: float | None=None)`
- `def state()`

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus_warm.py`
- `tests/test_crosslingual.py`
- `tests/test_rag_contract.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
