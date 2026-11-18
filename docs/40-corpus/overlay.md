# Overlay

## Principe

La base (`CORPUS_DIR`) est en lecture seule. Toute ecriture va dans
`CORPUS_OVERLAY_DIR` :

```
_collections.json  (metadonnees)
_overlay/deletions.json
_overlay/history/
<collection>/.../<chunk>.md
.git/
```

## Resolution

| Situation | Couche |
|---|---|
| fichier seulement en base | `base` |
| meme chemin dans l'overlay | `override` |
| fichier seulement dans l'overlay | `add` |
| base + tombstone | exclu |

## Ecritures

`write_chunk` (ajout/surcharge), `delete_chunk` (tombstone ou suppression overlay),
`restore_chunk` (retrait de tombstone/surcharge, repli historique).
Chaque mutation : sauvegarde, entree d'historique, commit git best-effort,
mise a jour d'index par chunk.

## Sandbox

Les chemins sont resolus dans l'overlay ; `..`, chemins absolus, `_overlay` et
`.git` sont refuses.
