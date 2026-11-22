# Plan — API de connaissances multi-tenant (deepsearch + durcissement)

État : **en exécution**
Date : 2026-11-19

## Objectif

Une API de connaissances (search + corpus + chat + deepsearch) rapide, multi-tenant,
dimensionnée pour des sessions longues, utilisable depuis les LXC locaux comme depuis
les VPS distants. Les performances de chaque client sont proportionnelles à son plan ;
le plan `unlimited` dispose de 100 % de la capacité.

## Décisions

| Sujet | Décision |
|---|---|
| Endpoint | `POST /deepsearch` + UI admin dédiée (5 onglets) |
| Modèle par défaut | `deepseek-v4.1-flash` (Go) |
| Sélecteur de modèle | Deepsearch et Chat (Chat : `model` optionnel, défaut inchangé) |
| Streaming | Opt-in (`stream: true` → SSE) |
| Paliers | `basic` / `standard` / `unlimited` |
| Mapping | perso-illimite → unlimited ; nevadots & CETAS → standard ; nouveaux → basic |
| Sessions longues | budget 16k tokens + résumé glissant + sources persistées |
| Historique UI | local navigateur (50 entrées) |
| Budget LLM | plafond mensuel $, arrêt à 100 %, alerte 80 % |
| Fournisseurs | Zen `https://opencode.ai/inference/openai/v1`, Go `https://opencode.ai/inference/go/openai/v1` |

## Capacités par plan

| Capacité | basic | standard | unlimited |
|---|---|---|---|
| rate_limit (/min) | 30 | 300 | 0 (∞) |
| concurrence | 2 | 6 | 16 |
| streaming | non | oui | oui |
| deepsearch | non | oui | oui |
| max_sources | 3 | 8 | 15 |
| modèles | free | free+eco+standard | tous |
| historique thread | 20 msg | 100 msg | budget tokens |

## Audit initial

- `/search`, `/rag`, `/chat` existent et parallélisent les sources.
- Contexte de thread : fenêtre fixe de 10 messages, sans budget tokens, sans sources persistées.
- Streaming : réglage `streaming` inutilisé, `/chat` renvoie du JSON après génération complète.
- Paliers : seulement `rate_limit` + scopes ; pas de concurrence ni de backpressure.
- CORS via `CORS_ORIGINS`; TLS via nginx ; `proxy_read_timeout 60s` (insuffisant pour le streaming).
- Pas de comptage de tokens ; body limit 10 Ko.

## Phases

| Phase | Livrable | Critère |
|---|---|---|
| P0 ✅ | LiteLLM + clé OpenCode + catalogues modèles + rebuild image | `import litellm` conteneur ; 2 catalogues 200 |
| P1 ✅ | Paliers clients (migration `plan`), sémaphores, backpressure 429 | unlimited=0 ; saturation → 429 `Retry-After` |
| P2 ✅ | Streaming SSE `/chat` (+ nginx dédié) | tokens fluides, zéro 504 |
| P3 ✅ | Longues sessions : budget tokens, résumé glissant, sources persistées | 467 tests, live OK |
| P4 ✅ | `/deepsearch` + catalogue + repli + budget mensuel | 10-14 sources, réponse citée, coût ~0,0009 $ |
| P5 ✅ | Module UI Deepsearch (5 onglets) | page servie, 7 tests UI |
| P6 ⏳ | VPS : CORS, `/health` public, rate-limit IP, docs | **restant** |
| P7 ⏳ | Observabilité + bench + ADR/runbooks | **restant** |

## Invariants

- Aucune régression de `/search`, `/chat` (sans `model`/`stream`), `/rag/*`.
- Jamais de repli automatique vers un modèle `high`.
- Sources traitées comme données (anti-injection) ; markdown assaini.
- `data/deepsearch_usage.jsonl` sans texte de question (hash), rotation 10 Mo × 5.
- Chaque phase : tests d'abord, commit, push.

## Constats P0 (2026-11-19)

- LiteLLM + tiktoken installés (venv **et** image) ; clé `OPENCODE_API_KEY` dans
  `settings.json` (0600), visible dans le conteneur.
- `GET https://opencode.ai/inference/v1/models` → 46 modèles ; `.../go/v1/models` → 31.
- Les endpoints OpenCode exigent l'en-tête **`x-opencode-session`** (UUID) : sans lui,
  erreur 400 « Request is missing x-opencode-session ». On generera un identifiant
  stable par client+thread.
- **Modeles gratuits inutilisables hors OpenCode** : Zen renvoie 429 « Free usage limit
  reached » et les gratuits Go renvoient 403. Consequence : le tier `free` reste affiche
  mais marque indisponible ; le tier utile le plus bas est `eco`.
- Modeles payants verifies OK : `deepseek-v4.1-flash` (Go, ~2 s) et (Zen, ~0,7 s).

## Livré (2026-11-19)

- `core/model_catalog.py` : 77 modèles Zen+Go fusionnés, 4 tiers, cache 6 h.
- `core/opencode.py` : client OpenAI-compatible + en-tête `x-opencode-session`.
- `/chat` : modèle choisi (gating par plan), `stream:true` → SSE, repli pool.
- `core/plans.py` + `core/concurrency.py` + `routes/guards.py` : paliers
  basic/standard/unlimited, sémaphores, 429 `Retry-After`, 403 par fonctionnalité.
- `sources/pipeline.py`, `sources/deepsearch_answer.py`, `core/llm_budget.py`,
  `routes/deepsearch.py` : `/deepsearch` (corpus + web + synthèse citée, budget).
- UI : page Deepsearch (Interroger / Historique / Modèles / Usage / Aide).
- Tests : **459 passed**. Live : /search 3, /chat 1 416 car., /deepsearch 10 sources
  (coût 0,00086 $), catalogue 61 modèles disponibles.

## Reste à faire

1. **P3 longues sessions** : budget de tokens (tiktoken déjà installé), résumé
   glissant, sources persistées dans `messages.metadata`.
2. **P6 VPS** : documentation CORS, `/health` public vérifié, rate-limit IP.
3. **P7** : ADR 0009, runbook, `scripts/bench.py`, doc d'endpoint.
4. Réglage : la porte de couverture RAG renvoie 0 sur certaines formulations
   longues (« Qu est-ce que Kimi K3 ? ») alors que « Kimi K3 » renvoie 3 hits.

## P3 — décisions (2026-11-19)

- Catalogue : **exclusion des modèles dont l'output dépasse 1,20 $/1M** (37 exclus, 40 gardés).
- Raisonnement : si le modèle permet `none`/`minimal` -> desactive ; sinon -> **low**.
- Résumé glissant exécuté **apres** la reponse (arriere-plan) : aucune latence ajoutee.
- Budget d'historique : 16k tokens (tiktoken), comptage incluant les tokens de raisonnement.
- Sources des outils persistées dans `messages.metadata`.

## P3 — livré (2026-11-19)

- Catalogue filtré : **40 modèles** (output ≤ 1,20 $/1M), tiers `free 16 / eco 19 / standard 5 / high 0`.
- Politique de raisonnement : `none` quand le modèle le permet (14 modèles), sinon `low` (26).
  Vérifié : `deepseek-v4.1-flash` → `low`, `gpt-6-luna` → `none`.
- `core/tokens.py` : comptage tiktoken + fenêtrage 16k (system conservé).
- `threads.py` : colonne `summary`, `get_thread_context_tokens`, helpers de résumé.
- `core/memory.py` : résumé glissant **asynchrone** (planifié après la réponse, zéro latence).
- Sources des outils persistées dans `messages.metadata`.
- Live : `/chat` 200 (10,9 s / 15,5 s avec recherche), `/deepsearch` 200 (20,3 s, 10 sources, 0,00084 $).

## Reconciliation avec le routeur v2 (2026-11-22)

Une autre session a remplace `sources/router.py` : contrat **1 source par requete**,
groupes `payant/gratuit/data/autre` et rotation (`sources/groups.py`).
`TOOL_LEVELS` et `_select_top_sources` ont disparu.

Adaptations faites :
- `/health` : inventaire via `sources.registry.REGISTRY` (14 sources).
- `sources/pipeline.py` (deepsearch) : selectionne plusieurs **membres du groupe**
  actif (au lieu d'un seul tirage), sans melanger les groupes, puis RRF.
- Synthese deepsearch : `max_tokens` 2500 puis 4000 si reponse vide (le
  raisonnement consommait le budget), log du `finish_reason`.

Verifie en live : `/deepsearch` 200, 8 sources, synthese reelle, cout 0,00132 $.
Suite de tests : **526 passed**.
