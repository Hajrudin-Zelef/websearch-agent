# Corrections du module corpus — plan d'exécution

> Dérivé de `corrections-corpus-plan.md` (priorités P0 → P1 → P2) et
> `module-corpus-premium-plan.md` (architecture). Rédigé le 2026-11-18.
> État : **en exécution** — T1 en cours.
>
> Écarts assumés par rapport au plan initial, justifiés par l'état vérifié
> du code et des données :
> - suppression par **tombstones** (base immuable), jamais de `rm` physique ;
> - archives **uniques** conservées (`Collect RAG*`, `vague2-*`, `clean_en` :
>   0–1 % de contenu partagé) ;
> - export de sauvegarde **avant** le ménage ;
> - `git` conteneur : code corrigé, **rebuild différé** (image de base absente) ;
> - BM25 : poids explicites **sans changement de comportement** ;
> - `chunk_issues` : déjà alimentée → statu quo documenté ; `search_log` reportée.


## État d'exécution (2026-11-18)

| Lot | État | Preuve |
|---|---|---|
| T1 rapport doublons | **fait** | 93 tests module ; API live 200 ; 918 groupes exacts / 965 en trop / 5,7 Mo ; 2 094 groupes proches (revue manuelle) |
| T2 export baseline | **fait** | 23 212 fichiers / 219 Mo → `/home/sam/nevadots-corpus-baseline`, tag local `v2026-11-18-raw` |
| T3 ménage réversible | **fait et appliqué** | 22 485 → **21 520** fiches, 965 tombstones, 0 groupe exact restant ; restauration testée en live (+1/−1) |
| T4 base unique / sync | **fait (local)** | dépôt propre `/home/sam/nevadots-corpus` : 22 049 fichiers, tag `v2026-11-18` ; baseline `v2026-11-18-raw` ; push + 102 restent utilisateur |
| T5 restauration unifiée | **fait** | create → delete → restore rend le contenu, action `history_restored` |
| T6 git cohérent | **fait** | image reconstruite : `git 2.47.3`, commits `add`/`delete` vérifiés, `_overlay/history/` ignoré |
| T7 finitions P2 | **fait** | 6 poids bm25 explicites, commentaire corrigé, historique de recherche local |
| Plafond conteneur | **fait** | `memory: 1G`, réservation `256M` ; `docker inspect` = 1 GiB |

## Constats vérifiés (2026-11-18)

- 105 collections, 22 485 chunks indexés, 106 dossiers, 148 Mo de tarballs.
- Doublons exacts : 965 chunks. Redondance par collection :
  `lot-mikrotik` 675/691 (98 %), `lot-rattrapage` 118/118 (100 %),
  `clean4` 152/244 (62 %).
- Non redondants : `Collect RAG` 3/340 (1 %), `Collect RAG Vague 2` 1/160,
  `vague2-*` 0/168, `clean_en` 0/668.
- Aucun outil simhash/quasi-doublons dans `sources/`.
- `restore_chunk()` ne remonte pas vers l'historique pour un ajout supprimé.
- `git` absent de l'image ; `ensure_git()` ne configure pas l'identité d'un
  dépôt existant.
- `bm25(chunks_fts, 3.0, 2.0, 1.0)` sur 6 colonnes : les 3 dernières valent
  1.0 par défaut ; `3,2,1,1,1,1` est un no-op.

## T1 — Rapport de doublons (lecture seule)

**Fichiers** : `sources/corpus_dedup.py`, `routes/corpus_admin.py`,
`admin/js/corpus/health.js`, `admin/index.html`, `tests/test_corpus_dedup.py`,
`tests/test_corpus_admin.py`, `tests/test_corpus_ui.py`.

**Produit** : `report(limit=200) -> dict` avec groupes exacts (sha256) et
quasi-doublons (simhash 64 bits, shingles de 4 tokens, Hamming ≤ 3, LSH 4×16),
savings estimés, chemins limités.

**API** : `GET /admin/api/corpus/duplicates?near_threshold=3`.

**Acceptation** : aucun fichier ni ligne de `chunks` modifié ; groupes exacts
et proches corrects sur fixture ; bouton UI présent et handler défini.

## T2 — Export « baseline » (avant ménage)

**Fichiers** : `scripts/corpus_repo_export.py`, `tests/test_corpus_export.py`.

**Produit** : export déterministe (chunks `.md`, manifestes, `INDEX.md`,
`NOTES.md`, `suggested-questions.yaml`, `VERSION`, `CHANGELOG.md`), exclusions
tarballs/`.bin`/`.vectors`/overlay/historique. `--dry-run`.

**Acceptation** : exclusions testées ; deux exports identiques ont le même
manifeste ; tag `v2026-11-18-raw` posable.

## T3 — Ménage réversible

**Fichiers** : `sources/corpus_dedup.py` (apply), `routes/corpus_admin.py`,
`admin/js/corpus/health.js`, tests associés.

**Produit** : `POST /admin/api/corpus/dedup/apply` avec `confirm_token` issu du
rapport ; tombstones uniquement ; historique + `index_path` par fiche.

**Acceptation** : dry-run sans écriture ; apply ciblé ; `restore_history`
remet chaque fiche ; `lot-mikrotik`/`lot-rattrapage` retirés de l'index.

## T4 — Base unique et alignée

**Fichiers** : `scripts/corpus_sync.py`, `tests/test_corpus_sync.py`, docs.

**Produit** : `git pull --ff-only` + réindexation, fail-open. Push, tag et
accès 102 restent des opérations utilisateur documentées.

**Acceptation** : dépôt absent → no-op propre ; pull en échec → base conservée.

## T5 — Restauration unifiée

**Fichiers** : `sources/corpus_store.py`, `admin/js/corpus/explorer.js`,
`tests/test_corpus_store.py`, `tests/test_corpus_admin.py`.

**Produit** : si ni tombstone ni base, `restore_chunk()` rejoue la dernière
entrée d'historique `removed` ; action `history_restored`.

**Acceptation** : add → delete → restore rend le texte ; cas vide → 404.

## T6 — Git cohérent

**Fichiers** : `sources/corpus_store.py`, `Dockerfile`,
`tests/test_corpus_store.py`.

**Produit** : identité locale toujours vérifiée ; `_overlay/history/` ignoré ;
`git` ajouté au Dockerfile (rebuild non exécuté ici).

**Acceptation** : dépôt existant sans identité → configuré ; git absent → `False`.

## T7 — Finitions P2

**Fichiers** : `sources/corpus.py`, `admin/js/corpus/search.js`,
`tests/test_corpus.py`.

**Produit** : 6 poids BM25 explicites, commentaire `covered` corrigé ; retour
de l'historique de recherche local ; décision `search_log` documentée.

**Acceptation** : 6 poids présents ; calibration 18/18 inchangée.

## Ordre et vérification

`T1 → T2 → T3 → T4 → T5 → T6 → T7`

Chaque lot : tests rouges → implémentation → tests verts → `pytest` du module
→ vérification live si l'API est touchée. Aucune suppression physique.
