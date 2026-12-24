# sources/write_lock.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Verrou d'ecriture partage entre la collecte et l'import des livraisons.
**Emplacement** : `sources/write_lock.py`

## API publique

- `class WriteLockError` — Erreur d'acquisition ou de configuration du verrou d'ecriture.
- `class WriteLockBusy` — Le verrou est deja detenu par un autre processus.
- `class WriteLockPermissionError` — Le verrou ou son dossier n'est pas accessible avec les droits courants.
- `def default_path(data_dir: Path)` — Chemin du verrou partage, surchargeable par CORPUS_WRITE_LOCK_PATH.
- `class CorpusWriteLock` — Verrou `flock` partage, avec attente optionnelle et erreurs distinctes.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus_push.py`
- `tests/test_write_lock.py`

## Points de vigilance

- Aucun point de vigilance automatique.
