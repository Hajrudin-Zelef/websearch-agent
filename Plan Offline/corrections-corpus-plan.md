# Corrections du module corpus — plan priorisé

> Rédigé le 2026-11-18. État : **à exécuter**.
> Complète `module-corpus-premium-plan.md` (architecture et lots P0-P4 du module).
> Ce document ne traite que les **corrections à surveiller**, classées par impact.

## 0. Constat de départ — quel corpus est le vrai ?

| | LXC 102 (IALocal) | LXC 103 (Websearch) |
|---|---|---|
| Dossier | `~/.config/cetas-lite/rag` | `/home/sam/corpus` |
| Dossiers de corpus | 100 | 110 |
| Version | 2026-10-01 | **2026-11-18** |
| Chunks indexés | 16 098 | **22 485** |

Comparaison dossier par dossier : **tout ce qui est sur 102 est sur 103** (rien de propre à 102).
103 contient en plus `clean4`, `clean_en`, `lot-mikrotik`, `lot-rattrapage` et les collectes
`collect-261001-*` récentes.

**Conclusion : la base de référence est sur 103.** 102 est un sous-ensemble daté.

Réserve : 103 contient aussi des restes d'archives (`Collect RAG`, `Collect RAG Vague 2`, `RAG`,
tarballs au premier niveau) qui gonflent le compte à 105 collections. À nettoyer en P0.

---

## P0 — Source de vérité du corpus (le point structurel)

**Problème.** Deux copies divergent ; la mise à jour passe par des tarballs ; rien n'est versionné
ni sauvegardé ; les corrections (overlay) sont en danger à chaque remplacement de la base.

**Objectif.** Une seule base, versionnée, sauvegardée, lue par toutes les machines ; les corrections
restent dans l'overlay local.

### Étapes

1. **Dedup de la base 103** (dry-run d'abord) :
   - supprimer les dossiers d'archives (`Collect RAG*`, `RAG`, `Vague*`) et les tarballs résiduels ;
   - lancer le vérificateur (quasi-doublons, simhash) et **revue manuelle** de la liste avant toute
     suppression ;
   - objectif : une base propre, sans doublons `collect5` / `collect-261001-*`.
2. **Créer le dépôt privé `nevadots-corpus`** :
   - contenu : chunks `.md` + `manifest.json` + `INDEX.md`/`NOTES.md` + `suggested-questions.yaml` ;
   - **pas de `.bin`** (vecteurs = assets de release, 96 Mo qui changent entièrement à chaque build) ;
   - un tag par collecte (`v2026-11-18`), `CHANGELOG.md`.
3. **Pousser la base propre**, taguer.
4. **Aligner les deux machines** : 102 et 103 tirent le même tag
   (`git pull --ff-only` + réindexation).
5. **Synchro automatique** : webhook GitHub (push → réindex) ou timer quotidien ; fail-open
   (pull en échec = on garde la base courante).

### Garde-fous

- Les **overlays** (102 et 103) ne sont pas dans le dépôt : ils restent locaux et survivent aux mises
  à jour de la base (c'est tout l'intérêt du `base_sha`).
- Un tag raté se retire par `git checkout <tag précédent>` + réindexation.
- Ne jamais forcer un push qui écrase un tag publié.

**Effort :** ~1 session. **Risque :** un dedup trop agressif perd des chunks → dry-run + revue.
**Tests :** `git pull` sur une copie neuve + réindexation ; vérification que les overlays existants
restent appliqués après changement de base.

---

## P1 — Restauration unifiée (bug de justesse)

**Problème.** Un chunk **ajouté puis supprimé** renvoie `404 « Rien à restaurer »` sur
`/admin/api/corpus/chunks/{rel}/restore`, alors que son contenu est conservé dans
`_overlay/history/<id>/before.md`. Le bouton « Restaurer » du lecteur peut donc échouer là où
l'utilisateur attend son contenu.

**Cause.** `restore_chunk()` ne gère que deux cas : retrait d'un tombstone, retrait d'une surcharge.
Il ne remonte pas vers `restore_history()` quand le chunk n'existe plus qu'en historique.

**Correctif.** Dans `restore_chunk()`, si aucun tombstone et aucune base :
- chercher la dernière entrée d'historique `action == "removed"` pour ce chemin ;
- la rejouer via la logique existante de `restore_history()` ;
- si rien : `404` (comportement actuel).

Résultat : **un seul bouton restaure** quel que soit le cas (tombstone / surcharge / ajout supprimé).

**Effort :** ~30 min. **Risque :** quasi nul (logique déjà éprouvée).
**Tests :** cycle complet add → delete → restore (chunk et historique), + cas « rien à restaurer ».

---

## P1 — Git homogène entre hôte et conteneur

**Problème.** Sur 102 (hôte), le dépôt git de l'overlay fonctionne. Dans l'image
`python:3.13-slim`, `git` est absent : seul l'historique natif fonctionne. Même code, deux régimes.

**Correctif.** `apt-get install -y git` dans le `Dockerfile` (+ `git config user.name/user.email`
à l'initialisation du dépôt). Quelques Mo.

**Effort :** 10 min. **Risque :** nul.
**Tests :** `ensure_git()` renvoie vrai dans le conteneur ; un commit apparaît après une mutation.

---

## P2 — BM25 sur 6 colonnes (classement, pas couverture)

**Problème.** `bm25(chunks_fts, 3.0, 2.0, 1.0)` alors que la table FTS indexe 6 colonnes
(`title, keywords, body, domain, actors, section`) : les trois dernières prennent le poids 1.0.

**Précision importante.** La porte de couverture **n'utilise pas** bm25 : `covered = bool(rows)`,
filtré par ancrage titre/mots-clés + ratio de termes. bm25 ne sert qu'au **classement** des hits à
ratio égal. L'enjeu est donc la qualité du tri, pas la justesse du « couvert / non couvert ».

**Correctif.** Passer 6 poids explicites (proposition : `3, 2, 1, 1, 1, 1`) et corriger le
commentaire `covered = bool(rows)` qui parle encore de « AND + ancrage » alors que la requête est OR.

**Effort :** 15 min. **Risque :** nul (recalibration 18 requêtes après changement).

---

## P2 — Tables `chunk_issues` et `search_log`

**Problème.** `chunk_issues` est créée mais jamais alimentée (le vérificateur calcule à la volée) ;
`search_log` figure au plan mais est absente du schéma (l'historique de recherche reste en
`localStorage`).

**Décision proposée.**
- **`chunk_issues`** : persister le dernier rapport de vérification (utile pour suivre l'évolution
  dans le temps : « 428 infos » aujourd'hui, combien demain ?).
- **`search_log`** : reporter (le `localStorage` suffit au mono-utilisateur). Mettre le plan en
  cohérence plutôt que d'implémenter une table inutile.

**Effort :** ~30 min. **Risque :** nul.

---

## Ordre d'exécution

```
P0 (source de vérité)  →  P1 (restauration + git)  →  P2 (bm25 + tables)
```

P0 d'abord : tout le reste s'appuie sur une base stable. Réparer la restauration ou le git sur une
base qui change de version, c'est construire sur du sable.

## Hors périmètre de ce document

| Chantier | Pourquoi |
|---|---|
| Auth par clé sur `/rag/search` (ouvert sur le LAN) | lot sécurité séparé |
| Client + injection dans NevaDots | lot 1 du projet, pas une correction du module |
