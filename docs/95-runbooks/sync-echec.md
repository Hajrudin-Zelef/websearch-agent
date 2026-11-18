# Runbook — synchronisation du corpus en echec

1. `python scripts/corpus_sync.py --repo <depot> --corpus /corpus` (sans `--apply`).
2. Lire le retour : `pulled`, `applied`, `reindexed`, `error`.
3. Pull en echec : verifier le remote et les credentials ; la base reste inchangee.
4. Ecriture refusee : verifier les droits du dossier corpus (doit etre inscriptible
   pour `--apply`).
5. Reindexation en echec : verifier `corpus.index.error` puis relancer.
