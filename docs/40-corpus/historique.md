# Historique de l'overlay

Chaque mutation ecrit :

```
_overlay/history/index.jsonl          (journal append-only)
_overlay/history/<id>/meta.json       (action, path, at, reason, before_state)
_overlay/history/<id>/before.md       (contenu precedent, si overlay)
```

## Operations

- `list_history(path=None, limit=50)` : entrees recentes.
- `restore_history(id)` : rejoue l'etat precedent, puis enregistre une entree
  `restore` et reindexe.
- `restore_chunk(path)` : tombstone -> retrait ; surcharge -> retour base ;
  ajout supprime -> repli sur la derniere entree `removed`.

## Git

Si `git` est disponible, chaque mutation est committee dans l'overlay
(`add <path>`, `delete <path>`, `restore <path>`). `_overlay/history/` est ignore.
