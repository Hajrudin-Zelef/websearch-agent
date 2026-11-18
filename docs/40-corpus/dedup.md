# Doublons

## Rapport (lecture seule)

- Exact : meme `sha256`.
- Proche : simhash 32 bits (shingles de 4 tokens, echantillonnes), LSH 4x8 bits,
  verification Hamming <= seuil **et** Jaccard >= 0,75.
- Cache 5 minutes ; aucun fichier ni ligne modifiee.

## Application

`POST /admin/api/corpus/dedup/apply` avec le `token` du rapport :

- garde un exemplaire par groupe exact (ordre lexicographique) ;
- retire les autres par **tombstone** (base) ou suppression d'overlay ;
- enregistre l'historique et reindexe le lot.

Un token perime renvoie `409`. Les quasi-doublons ne sont jamais supprimes
automatiquement (revue manuelle).
