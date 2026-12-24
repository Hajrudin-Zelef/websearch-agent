# sources/enrich.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Enrichissement de `/search` par le corpus local.
**Emplacement** : `sources/enrich.py`

## API publique

- `def corpus_rows(query: str, limit: int=MAX_CORPUS_ROWS, min_bm25: float=MIN_BM25)` — Fiches corpus pretes pour rrf_merge (vide si couverture insuffisante).
- `def is_complex(query: str)` — Vrai si le routeur classe la requete comme complexe (multi-hop).
- `def deep_rows(query: str, max_results: int=8, corpus_limit: int=DEEP_CORPUS_ROWS)` — Consolidation corpus + web multi-sources (sans LLM).

## Dépendances

- `core`
- `sources`
- `sources.merge`
- `sources.pipeline`
- `sources.router`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_format.py`
- `tests/test_rag_contract.py`
- `tests/test_search_enrich.py`
- `tests/test_search_relevance.py`

## Points de vigilance

- 4 bloc(s) `except Exception` (chacun est journalise).
