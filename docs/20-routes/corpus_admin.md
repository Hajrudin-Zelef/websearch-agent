# routes/corpus_admin.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : API admin du corpus — /admin/api/corpus/*.
**Emplacement** : `routes/corpus_admin.py`

## API publique

- `class ChunkWrite`
- `class ChunkDelete`
- `class DedupApply`
- `async def corpus_stats()`
- `async def corpus_collections()`
- `async def corpus_collection(name: str)`
- `async def corpus_chunks(collection: str | None=None, domain: str | None=None, task: str | None=None, role: str | None=None, layer: str | None=None, q: str | None=None, sort: str | None=None, page: int=Query(1, ge=1), size: int=Query(50, ge=1, le=200))`
- `async def corpus_chunk(rel: str)`
- `async def corpus_search(q: str=Query(..., min_length=1, max_length=2000), limit: int=Query(3, ge=1, le=10), collection: str | None=None)`
- `async def corpus_check(fix: bool=False)`
- `async def corpus_duplicates(near_threshold: int=Query(3, ge=0, le=8), limit: int=Query(200, ge=1, le=500))`
- `async def corpus_dedup_apply(payload: DedupApply)`
- `async def corpus_history(path: str | None=None, limit: int=Query(50, ge=1, le=500))`
- `async def corpus_history_restore(entry_id: str)`
- `async def corpus_write_chunk(payload: ChunkWrite)`
- `async def corpus_delete_chunk(rel: str, reason: str='')`
- `async def corpus_restore_chunk(rel: str)`
- `async def corpus_reindex(force: bool=False)`
- `async def corpus_check_fix(fix: bool=True)`

## Dépendances

- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
