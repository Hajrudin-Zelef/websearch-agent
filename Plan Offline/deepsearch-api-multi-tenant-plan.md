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
| P1 | Paliers clients (migration `plan`), sémaphores, backpressure 429 | unlimited=0 ; saturation → 429 `Retry-After` |
| P2 | Streaming SSE `/chat` + `/deepsearch` + nginx | tokens fluides, zéro 504 |
| P3 | Longues sessions (tokens, résumé glissant, sources persistées) | reprise fidèle, citations conservées |
| P4 | `/deepsearch` + catalogue + repli | end-to-end, `answer:null` si LLM KO, 402 au plafond |
| P5 | Module UI Deepsearch (Interroger/Historique/Modèles/Usage/Aide) | 5 onglets, zéro catch silencieux |
| P6 | VPS : CORS, `/health` public, rate-limit IP, docs | requête depuis VPS OK |
| P7 | Observabilité + bench + ADR/runbooks | tests verts + bench |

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
