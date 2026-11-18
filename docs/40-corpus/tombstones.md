# Tombstones

`_overlay/deletions.json` :

```json
{"deleted":[{"path":"collection/a.md","at":"2026-11-18T16:00:00Z",
 "reason":"doublon exact","base_sha":"..."}]}
```

## Semantique

- Un tombstone masque un chunk de base sans modifier la base.
- Il est reversible (`restore_chunk` retire l'entree).
- Un tombstone orphelin (base absente) est signale par le verificateur
  (`orphan_tombstone`) et supprimable via `verify(fix=True)`.
- Les tombstones crees par le dedup portent `reason="doublon exact"`.
