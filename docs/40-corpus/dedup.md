# Doublons

## Rapport (lecture seule)

- Exact : meme `sha256`.
- Proche : simhash 32 bits (shingles de 4 tokens, echantillonnes), LSH 4x8 bits,
  verification Hamming <= seuil **et** Jaccard >= 0,75.
- Cache 5 minutes ; aucun fichier ni ligne modifiee.

## Application des doublons exacts

`POST /admin/api/corpus/dedup/apply` avec le `token` du rapport :

- garde un exemplaire par groupe exact (ordre lexicographique) ;
- retire les autres par **tombstone** (base) ou suppression d'overlay ;
- enregistre l'historique et reindexe le lot.

Un token perime renvoie `409`.

## Application des quasi-doublons (revue)

Decision du 2026-11-18 : apres revue, les quasi-doublons sont retires par
tombstones avec un motif explicite.

- `quasi-doublon path_duplicate` : 1 587 fiches ;
- `quasi-doublon cross_collection` : 485 fiches ;
- total **2 072**, un exemplaire conserve par groupe ;
- rapport restant : **246 groupes / 307 fiches**.

Chaque retrait est reversible : le lecteur du chunk propose **Restaurer**
(`restore_chunk` -> historique) et `POST /admin/api/corpus/history/{id}/restore`
rejoue l'etat precedent.

L'endpoint `dedup/apply` ne couvre que l'exact ; l'application des proches a ete
faite hors endpoint et reste tracee dans `_overlay/history/index.jsonl`.
