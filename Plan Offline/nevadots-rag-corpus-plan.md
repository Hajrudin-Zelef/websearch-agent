# NevaDots — Plan RAG + Corpus + websearch_agent

> Bureau de plans du fork (`OffLineFork/`). Document de travail — à figer/convertir une fois exécuté.
> Rédigé le 2026-11-18. État : **à exécuter** (bloqué sur le corpus à jour + l'adresse du service sur 103).

## 1. Règle fondatrice

> **Le corpus est une connaissance supplémentaire, jamais une dépendance, jamais un remplacement.**
> NevaDots doit rester pleinement satisfaisant sans lui. S'il est coupé, lent ou en erreur, le Dot répond avec ce qu'il sait, exactement comme aujourd'hui.

Promesse produit : **« Ton Dot est à jour par défaut. »** Le modèle a une date de gel ; le corpus, rafraîchi tous les ~15 jours, est la couche de fraîcheur — sans jamais amputer la connaissance native du modèle.

Escalade (dégradation gracieuse) :

```
1. Corpus (silencieux, par défaut)     ← la fraîcheur
2. Connaissance native du modèle       ← toujours là, jamais amputée
3. Web (acte explicite de l'utilisateur)
```

Conséquence sur la porte : **un faux négatif est gratuit** (le modèle répond normalement), **un faux positif coûte la confiance** → on biaise le seuil haut.

## 2. Architecture cible

```
   collecte (VPS, manuelle / Playwright)
        │  git push (tag v2026-XX)
        ▼
┌─────────────────────────────┐
│  dépôt privé « corpus »     │  ← source unique de vérité
│  texte + manifestes + tags  │     versionnée, sauvegardée
│  vecteurs = assets release  │
└──────────────┬──────────────┘
        git pull + réindex (webhook / timer)
               ▼
┌──────────────────────────────────────┐
│  websearch_agent (LXC 103)           │
│  /rag/search   → FTS5 + rerank + porte│
│  /search /chat → 22 sources web      │
│  OAuth2 + scopes + rate-limit + cache│
└───────┬──────────────────┬───────────┘
        │ clé client       │ clé client
        ▼                  ▼
   NevaDots (102)     cetas-lite / mobile / autres
```

**Rôles, strictement séparés :**

| Composant | Responsable de |
|---|---|
| **Dépôt corpus** | l'actif (texte, manifestes, tags). Pas de code. |
| **websearch_agent** | le retrieval (index, recherche, porte) **et** le web. |
| **NevaDots / consommateurs** | l'injection et les textes de directive (la voix de l'app). |

## 3. Les cinq invariants

1. **Fail-open partout.** Timeout court ; si le service est down → on répond avec sa connaissance propre. Aucun consommateur ne casse.
2. **Une seule implémentation de retrieval** (Python, FTS5 + rerank). Résultats identiques pour tous les consommateurs.
3. **L'injection reste dans chaque consommateur.** Les interdits (« pas de citation », « pas de méta ») sont le métier de l'app hôte, pas du service.
4. **Corpus versionné par tags.** Rollback = `git checkout v-1` + réindex (~10 s).
5. **Porte biaisée haut.** BM25 ≥ 2,5 **ou** cosinus ≥ 0,38, **veto si rerank < 0,2** (seuils calibrés sur le corpus réel, commit `880752e8` de cetas-lite).

## 4. Contrat d'API

`POST /rag/search` — auth clé client :

```json
// requête
{ "query": "Qu'est-ce que Kimi K3 ?", "limit": 3, "corpus": "ai-industry-kb-2026-wave6" }

// réponse
{
  "corpusVersion": "v2026-11-18",
  "covered": true,
  "bm25Top": 4.2,
  "rerankTop": 0.71,
  "hits": [
    { "title": "…", "path": "ai-industry-kb-2026-wave6/…", "snippet": "…" }
  ]
}
```

- `corpus` optionnel (focus, comme les questions suggérées).
- L'app renvoie les **scores bruts** : le consommateur décide seul s'il injecte, et comment il formule.

`GET /rag/status` → `{ corpusVersion, chunks, lastBuild, ageDays }` — pour la supervision et l'alerte « corpus périmé ».

## 5. Les lots

### Lot 0 — Fondations

- **0a. Dépôt corpus privé.** Pousser le corpus actuel (texte + manifestes + `suggested-questions.yaml`), tag `v2026-11-XX`, vecteurs en **asset de release** (hors Git, 96,8 Mo qui changent entièrement à chaque rebuild).
- **0b. `/rag/search` dans websearch_agent.** `sources/corpus.py` : index FTS5 (`sqlite3` stdlib — **disponible**, vérifié 3.46.1) depuis le repo cloné ; requête nettoyée/ancrée (garde-fous salutations + tours méta) ; porte BM25 + rerank via **cetasrag** (déjà en service, modèle calibré). Index atomique, réindex incrémental par `sha256` de chunk.
- **0c. Tests pytest + validation** : 20 requêtes réelles, recalibrage du seuil rerank, latence mesurée.

### Lot 1 — Alimenter NevaDots

- **1a. Client `RagClient`** dans NevaDots : HTTP, timeout 300 ms, fail-open, cache court.
- **1b. Pré-recherche** dans `dot-agent.ts`, avant `buildSystemPrompt` : appel `/rag/search`, si `covered` → 3 extraits injectés **en fin de prompt** + directive « connaissance en plus » (pas « source primaire »).
- **1c. Flag `documentsEnabled` par Dot** (OFF par défaut, activation progressive) + settings (URL service, clé client, timeout).
- **1d. Tests + `specs/rag.md`** (le contrat de la section 1).

### Lot 2 — Fiabilité / opérations

- **2a.** `systemd` + `Restart=always` + health check sur websearch_agent.
- **2b.** Sync corpus auto : webhook GitHub (push → réindex) ou timer quotidien.
- **2c.** Métrique « corpus de plus de 20 jours » → rappel (rythme cible : 15 jours).
- **2d.** Sauvegarde froide mensuelle (le dépôt est déjà la sauvegarde ; export disque en bonus).

### Lot 3 — Ouverture (optionnel)

- **3a.** cetas-lite en mode « corpus distant » (appelle `/rag/search` au lieu de son index Go local).
- **3b.** Contrat documenté en OpenAPI pour tout futur client.

## 6. Priorités

| Priorité | Lots | Raison |
|---|---|---|
| 1 | 0 + 1 | NevaDots enrichi, valeur immédiate |
| 2 | 2 | robustesse (webhook, alerte, supervision) |
| 3 | 3 | quand cetas-lite / un autre client a besoin du même corpus |

## 7. Risques et parades

| Risque | Parade |
|---|---|
| Service down | fail-open + `Restart=always` |
| Faux positif | veto rerank + seuil haut |
| Corpus périmé | `ageDays` dans `/rag/status` + rappel |
| Injection via corpus | marquage « donnée, jamais instruction » + textes de directive |
| Concurrence multi-clients | scopes + rate-limit + cache (déjà dans l'app) |
| Collect raté | rollback par tag git |
| Prompt bloat | 3 extraits × ~1 200 car., jamais les 16 526 chunks |

## 8. Directive d'injection (texte à porter dans NevaDots)

Les extraits sont **des choses que tu sais en plus**, pas un cadre :
- ta connaissance propre reste valide et sert à raisonner, nuancer, compléter ;
- si l'extrait est plus récent ou plus précis que ta mémoire, tu le suis naturellement — sans le dire ;
- tu ne cites pas, tu ne mentionnes pas la base, tu ne renvoies pas l'utilisateur lire ;
- si l'extrait ne suffit pas, tu réponds avec ce que tu sais, ou tu dis que tu ne sais pas.

## 9. Décisions à verrouiller

1. **Nom/visibilité du dépôt corpus** (privé, ex. `nevadots-corpus`).
2. **Rerank via cetasrag** (recommandé, déjà calibré) ou intégré à l'app.
3. **Clé client NevaDots → app** (l'app gère déjà API keys + scopes).
4. **Quels Dots activent le corpus en premier** (LEO ?).

## 10. Blocages actuels

- **Le corpus à jour** (tarball du VPS) — ma copie locale date du 2026-10-01 ; le dépôt ne contient pas `RAG/`.
- **Adresse du service** : `10.10.10.103:4500` ne répond pas depuis 102 (app arrêtée ? bind `127.0.0.1` ? autre IP ?).
