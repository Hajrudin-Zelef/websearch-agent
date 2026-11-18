# Runbook — corpus corrompu ou index incoherent

1. Verifier : `/admin` -> Corpus -> Sante -> **Verifier**.
2. Consulter `corpus.index.error` et `corpus.verify.end` dans `corpus.jsonl`.
3. Reindexer : bouton **Reindexer** (ou `POST /admin/api/corpus/reindex?force=true`).
4. Si l'index est illisible : arreter le service, sauvegarder `data/corpus.sqlite`,
   le supprimer, redemarrer (reconstruction complete ~30 s).
5. Ne jamais supprimer `/corpus` ; restaurer depuis le depot (`corpus_sync.py`).
