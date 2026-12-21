# routes/chunk.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Route publique des chunks du corpus : `/c/<token>`.
**Emplacement** : `routes/chunk.py`

## API publique

- `def read_chunk(path: str)` — (titre, corps) du chunk, ou None s'il est introuvable.
- `async def get_chunk(token: str, request: Request)`

## Dépendances

- `core`
- `routes.rate_limit`
- `sources`

## Données et effets de bord

- Acces a une base SQLite locale.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_collect_dedup.py`
- `tests/test_collect_format.py`
- `tests/test_collector.py`
- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_export.py`
- `tests/test_corpus_guard.py`
- `tests/test_corpus_overlay.py`
- `tests/test_corpus_store.py`
- `tests/test_corpus_ui.py`
- `tests/test_corpus_verify.py`
- `tests/test_count_mojibake.py`
- `tests/test_feedback.py`
- `tests/test_feedback_api.py`
- `tests/test_fr_labels_index.py`
- `tests/test_import_livraisons.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_rag_contract.py`
- `tests/test_run_fr_labels.py`
- `tests/test_search_enrich.py`

## Points de vigilance

- Aucun point de vigilance automatique.
