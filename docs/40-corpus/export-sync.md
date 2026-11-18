# Export et synchronisation

## Export

`scripts/corpus_repo_export.py` :

- `--dry-run` : compte les fichiers, n'ecrit rien.
- `--effective` : applique l'overlay et exclut les tombstones.
- Exclut tarballs, `.bin`, `.vecteurs`, `_tools`, `_overlay`, secrets.
- Ecrit `VERSION`, `CHANGELOG.md`, `MANIFEST.sha256` (deterministe).
- Reecrit les manifestes de collection pour retirer les chunks absents.

## Synchronisation

`scripts/corpus_sync.py --repo <depot> [--apply]` :

- `git pull --ff-only` ; en echec, la base courante n'est pas touchee (fail-open).
- `--apply` recopie l'export vers la base puis reindexe.
- Retourne `ok`, `pulled`, `applied`, `reindexed`, `version`.

## Restauration

La base peut etre remplacee par un tag precedent (`git checkout <tag>` + reindex).
Les overlays locaux survivent et se reappliquent.
