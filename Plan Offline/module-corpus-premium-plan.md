# Module de gestion du corpus — plan « premium »

> Document de travail. Rédigé le 2026-11-18.
> État : **à exécuter** (validé sur les choix d'architecture ci-dessous).


## 0. État d'exécution (2026-11-18)

- **P0 — terminé et vérifié** : parseur frontmatter complet, schéma v2, fusion base/overlay,
  store sandboxé, vérification, API admin, `/rag/rebuild` fermé au public, reconstruction non
  bloquante, volume Docker. Index migré : 22 485 chunks, 105 collections, reconstruction complète
  en 30,7 s.
- **P1 — terminé (UI vérifiée statiquement)** : onglets Vue d'ensemble / Collections / Explorateur /
  Recherche / Santé, lecteur-éditeur markdown assaini, historique natif avec restauration.
- **Écart au plan** : git n'est pas présent dans l'image `python:3.13-slim`. Le versionnement est
  assuré par un **journal + snapshots natifs** (`_overlay/history/`), git restant best-effort.
- **Reste** : P2 (import/export, corbeille UI, doublons), P3 (intelligence), P4 (finitions).

## 1. Diagnostic — pourquoi le module est plat aujourd'hui

- **Métadonnées perdues.** Le frontmatter des chunks contient 14 champs
  (`id, role, actors, dates, source, source_anchor, source_lines, section…`),
  mais l'index n'en conserve que 6 (`sources/corpus.py:109-123`). Toute la
  provenance disparaît à l'indexation.
- **Aucune notion de collection.** `manifest.json` (titre, version, relation
  base/delta, `chunk_count`) est ignoré. Une « collection » n'est que le
  premier segment du chemin (`sources/corpus.py:300`).
- **API trop pauvre.** Seulement `search / status / corpora / rebuild`
  (`routes/rag.py`). Aucune création, édition, suppression, import, export
  ni vérification.
- **Sécurité.** `/rag/rebuild` est public (auth client optionnelle :
  `extract_and_verify_client` renvoie `None` sans en-tête) et s'exécute en
  **synchrone dans une route `async def`** : il bloque tout l'agent pendant
  la reconstruction (`routes/rag.py:92-97`).
- **Interface minimale.** 4 cartes + 1 champ de recherche + 1 bouton +
  calibration codée en dur (18 requêtes) + historique en `localStorage`
  (`admin/js/corpus.js`, `admin/index.html:291+`).
- **Blocage structurel.** `/corpus` est monté en lecture seule (`:ro`),
  donc impossible d'ajouter ou modifier sans changer l'architecture.

État mesuré de l'index : 22 485 chunks, 105 collections, ~285 Mo de SQLite,
corpus source ~425 Mo (23 176 fichiers `.md`), réindexation incrémentale ~3 s.

## 2. Architecture retenue

Choix validés : **overlay** (base en lecture seule + couche modifiable),
**git auto-commit**, **pas d'embeddings** (FTS5 + rerank), **import de chunks
`.md` au format corpus** uniquement.

```
/corpus                      → base immuable (lecture seule)
/app/data/corpus-overlay     → couche modifiable (dépôt git) : TOUTES les écritures
/app/data/corpus.sqlite      → index effectif = base + overlay fusionnés
```

Fusion, par chemin relatif :

| Situation | Résultat |
|---|---|
| fichier seulement dans la base | `base` |
| même chemin dans l'overlay | `override` (remplace la base) |
| fichier seulement dans l'overlay | `add` |
| base + marqueur de suppression | exclu (réversible) |

La base n'est **jamais** modifiée. « Réinitialiser une surcharge » = supprimer
le fichier dans l'overlay → retour à la base. Supprimer un chunk de base =
marqueur de suppression (tombstone) réversible.

Contenu de l'overlay :

```
_overlay/deletions.json      → tombstones {path, at, reason, base_sha}
_overlay/collections.json    → métadonnées / patchs / nouvelles collections
<collection>/…/<chunk>.md    → ajouts et surcharges (miroir de l'arborescence base)
.git/                        → auto-commit à chaque mutation
```

Git : `git init` au premier démarrage, 1 commit par mutation, pas de push.
Rollback = `git revert` + réindexation. Un dépôt « sale » est signalé par le
vérificateur.

## 3. Fichiers

### Créés

- `sources/corpus_store.py` — CRUD overlay : sandbox de chemins, copie
  base→overlay, tombstones, sauvegardes `.bak.<ts>`, commit/revert git,
  écriture atomique.
- `sources/corpus_verify.py` — moteur de vérification / qualité.
- `routes/corpus_admin.py` — API `/admin/api/corpus/*`.
- `admin/js/corpus/overview.js`
- `admin/js/corpus/collections.js`
- `admin/js/corpus/explorer.js`
- `admin/js/corpus/reader.js`
- `admin/js/corpus/search.js`
- `admin/js/corpus/health.js`
- `admin/vendor/purify.min.js` — assainissement HTML (`marked` déjà chargé).
- Tests : `tests/test_corpus_store.py`, `tests/test_corpus_verify.py`,
  `tests/test_corpus_admin.py`.

### Modifiés

- `sources/corpus.py` — parseur complet, schéma v2, fusion base+overlay,
  scores détaillés, statistiques par couche.
- `routes/rag.py` — `/rag/rebuild` retiré du public ; appels SQL en
  `run_in_threadpool` ; réponse `/rag/search` toujours compatible.
- `server.py`, `routes/__init__.py` — montage du nouveau routeur.
- `admin/index.html` — onglets de la page corpus + scripts.
- `admin/js/init.js` — chargement par onglet.
- `docker-compose.override.yml` — volume overlay inscriptible +
  `CORPUS_OVERLAY_DIR`.
- `.env.example` — `CORPUS_OVERLAY_DIR`.
- `tests/test_corpus.py` — mise à jour pour le schéma v2.

## 4. Modèle de données v2 (`PRAGMA user_version = 2`)

- `collections` : corpus, titre, description, version, source, relation
  (base/delta), `delta_of`, tags, manifeste, `chunk_count`, couche, date.
- `chunks` : + `doc_id, role, section, actors, dates, source, source_anchor,
  source_lines, body_len, tokens_est, layer, base_sha, created_at, updated_at`.
- `chunks_fts` : `title, keywords, body, domain, actors, section` (pondérés).
- `chunk_issues` : sévérité, type, détail, réparable.
- `index_runs` : déclencheur, durée, ajouts/mises à jour/suppressions, erreurs.
- `search_log` : requête, couverture, latence (côté serveur, remplace le
  `localStorage`).

Migration : reconstruction depuis les fichiers, idempotente.

## 5. API `/admin/api/corpus/*` (session admin + CSRF)

**Lecture** : `stats`, `collections`, `collections/{nom}`, `chunks`
(pagination, tri, filtres), `chunks/{chemin}`, `search?explain=true`,
`duplicates`, `verify`.

**Écriture** :
- `chunks` : création, édition avec verrou optimiste `If-Match`, `?reset=true`.
- `DELETE chunks/{chemin}` : base → tombstone ; overlay → suppression.
- `chunks/restore`.
- `collections` : création / patch / suppression.
- `import` : dry-run puis application.
- `export` : zip d'une collection.
- `reindex` : asynchrone (`job_id` + progression + annulation).
- `verify?fix=true`.
- `calibrate` : jeu de référence côté serveur.
- `snapshot` / `rollback`.

Chaque mutation est journalisée dans `data/audit.log` et commitée dans git.
`/rag/search|status|corpora` restent publics et compatibles.

## 6. Interface — 6 onglets

1. **Vue d'ensemble** : indicateurs (base / ajouts / surcharges / tombstones),
   santé, fraîcheur, anomalies.
2. **Collections** : tableau + panneau détaillé (manifeste, répartition par
   domaine/tâche/rôle, mots-clés, couche).
3. **Explorateur** : tableau virtualisé, filtre plein texte + filtres
   multiples (collection, domaine, tâche, rôle, dates, longueur) + choix des
   colonnes.
4. **Lecture/Édition** : rendu markdown | éditeur frontmatter+corps, panneau
   provenance (source, lignes, ancre, sha), liens retour, historique git,
   « Enregistrer et réindexer », conflits de surcharge.
5. **Recherche et calibration** : décomposition du score (bm25 / ancrage /
   ratio / rerank), explication « pourquoi couvert », seuils avec aperçu,
   jeu de référence persistant.
6. **Santé/Qualité** : rapport par sévérité + corrections en un clic,
   doublons côte à côte, tombstones périmés, dérive base/overlay, timeline
   des tâches, import/export, corbeille, journal d'audit.

Transverse : palette de commandes (⌘K), notifications, squelettes de
chargement, états vides, responsive, thème sombre cohérent.

## 7. Vérification (règles)

Clés obligatoires manquantes · `id` en doublon · sha incohérent · corps
vide/trop court · `chunk_count` de manifeste périmé · entrées de manifeste
orphelines ou fichiers absents · `source_anchor` cassé · format de `dates` ·
surcharge obsolète (le `base_sha` n'existe plus côté base) · tombstone périmé ·
dépôt git sale · quasi-doublons (titre + simhash du corps).

Sévérités `error` / `warn` / `info`, avec `fix` automatique quand c'est possible.

## 8. Sécurité

- Sandbox de chemins : `resolve()` doit rester dans l'overlay ; refus de
  `..`, des chemins absolus et des symlinks.
- Protection zip-slip, taille d'upload limitée, extensions autorisées.
- Écriture atomique (`tempfile` + `os.replace` + `fsync`), mode 0644.
- Sauvegarde avant toute destruction (`.bak.<ts>` + corbeille).
- Reconstruction en `run_in_threadpool` avec verrou ; jamais de blocage de
  l'event loop.
- Limitation de débit sur les routes destructrices.
- Assainissement HTML (DOMPurify) avant rendu markdown.
- `/rag/rebuild` fermé au public.
- Journal d'audit de chaque mutation.

## 9. Découpage et livraison

- **P0 — Fondations** : parseur/schéma v2, overlay + sandbox, reconstruction
  non bloquante, squelette des routes admin, volume Docker.
- **P1 — Lecture premium** : vue d'ensemble, collections, explorateur,
  lecteur, recherche expliquée, vérification.
- **P2 — Écriture** : création/édition/suppression, tombstones/restauration,
  import/export, verrou optimiste, git.
- **P3 — Intelligence** : doublons, lacunes de couverture, réglage par
  collection, réindexation auto par webhook.
- **P4 — Finitions** : palette de commandes, SSE, journal d'audit.

## 10. Tests

- Unitaires : parseur complet, sandbox, tombstones, fusion avec dérive.
- API : auth/CSRF, verrou optimiste, dry-run d'import, cycle de vie des tâches.
- Non-régression : 18 requêtes de calibration, fail-open si index corrompu.
- Performance : réindexation de 22 485 chunks, objectif < 40 s.

## 11. Risques

- Volume disque : index ~285 Mo + corpus ~425 Mo + overlay.
- Dérive base/overlay si la base est mise à jour en amont → détectée par
  `base_sha` + avertissement.
- Historique git stocké dans le conteneur → prévoir un export/sauvegarde
  régulier (documenté).
