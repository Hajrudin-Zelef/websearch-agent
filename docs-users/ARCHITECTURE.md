# ARCHITECTURE — Architecture technique

> Voir aussi : [README](./README.md), [AGENT](./AGENT.md), [SEARCH_SOURCES](./SEARCH_SOURCES.md), [CORPUS](./CORPUS.md), [OBSERVABILITY](./OBSERVABILITY.md)

---

## 1. Vue d'ensemble

Une application FastAPI unique expose :

- une API publique (`/chat`, `/search`, `/rag`, `/deepsearch`, `/threads`, `/datasets`, `/health`) ;
- une API admin (`/admin/api/...`) ;
- une interface statique (`/admin`) ;
- une documentation (`/admin/docs`, `/docs`).

Les routeurs sont montés dans un ordre précis :

```text
api
corpus_admin
sources_admin
deepsearch
activity
admin          <- catch-all statique en dernier
oauth
rag
chunk
```

`corpus_admin` et `sources_admin` sont montés avant `admin` pour ne pas être interceptés par le catch-all `/admin/{filename:path}`.

---

## 2. Middlewares

Ordre d'ajout (le dernier ajouté est la couche la plus externe) :

1. `ProxyHeadersMiddleware`
2. `GZipMiddleware`
3. `CORSMiddleware`
4. `BodySizeLimitMiddleware`
5. En-têtes de sécurité
6. Blocage des docs en production
7. Authentification admin
8. Protection CSRF
9. Contexte de requête

Ordre effectif entrant → sortant :

```text
RequestContext -> CSRF -> admin_auth -> docs -> security_headers
-> BodySizeLimit -> CORS -> GZip -> ProxyHeaders -> routeur
```

Conséquences :

- `request_id` est posé en premier et renvoyé en `X-Request-ID`.
- L'authentification admin et le CSRF sont vérifiés avant la limite de corps.
- Les IP réelles sont lues via `X-Real-IP` lorsque le pair est de confiance.

---

## 3. Flux d'une requête

```text
Client
  -> middlewares
  -> routes/api.py (auth, scope, plan, rate limit, concurrence)
  -> agent.py
       -> sources/router.py (intention, complexité, groupe, source)
       -> cache
       -> core/models.py ou core/opencode.py (LLM)
       -> exécution des outils
       -> sources/* (recherche)
       -> fusion RRF
       -> synthèse
  -> threads.py (persistance)
  -> clients.py (journal)
  -> réponse JSON ou SSE
```

Le deepsearch suit un pipeline distinct dans `routes/deepsearch.py` et `sources/deepsearch_answer.py`.

---

## 4. Composants

### Racine

| Fichier | Rôle |
|---|---|
| `server.py` | Bootstrap, middlewares, montage, startup |
| `agent.py` | Boucle agent, outils, synthèse, streaming |
| `clients.py` | Clients, clés, scopes, plans, journal |
| `threads.py` | Threads et messages SQLite |

### `core/`

| Domaine | Modules |
|---|---|
| Configuration | `settings`, `secrets`, `plans` |
| Journal | `logging_setup`, `api_calls`, `spans`, `activity_rollup`, `alerts` |
| LLM | `models`, `model_catalog`, `opencode`, `llm_budget`, `tokens` |
| Exécution | `tools`, `prompts`, `parser`, `memory`, `cache`, `concurrency` |
| Sources | `source_health`, `source_telemetry`, `circuit_breaker`, `monitoring` |
| Sécurité | `password`, `ssrf`, `crosslingual`, `chunk_links`, `events` |

### `routes/`

| Fichier | Rôle |
|---|---|
| `api.py` | `/chat`, `/search`, `/threads`, `/datasets`, `/health`, `/metrics` |
| `rag.py` | `/rag/search`, `/rag/status`, `/rag/corpora` |
| `deepsearch.py` | `/deepsearch` et administration |
| `oauth.py` | `/oauth/token`, refresh |
| `auth.py` | Sessions admin, 2FA, CSRF |
| `rate_limit.py` | Fenêtre glissante |
| `guards.py` | Plans, concurrence, features |
| `admin.py` | Settings, clients, sources, logs, docs, statique |
| `corpus_admin.py` | Administration du corpus |
| `sources_admin.py` | Santé des sources |
| `activity.py` | Activité et métriques |
| `chunk.py` | Liens publics de chunk |

### `sources/`

| Domaine | Modules |
|---|---|
| Registre | `registry`, `groups`, `router` |
| Pipeline | `pipeline`, `merge`, `clean`, `budget` |
| Adaptateurs | `tavily`, `brave`, `exa`, `youcom`, `querit`, `langsearch`, `parallel`, `oxylabs`, `searxng`, `wikipedia`, `wikipedia_en`, `news_rss`, `research`, `datasets` |
| Corpus | `corpus`, `corpus_store`, `corpus_verify`, `corpus_dedup`, `corpus_export`, `corpus_sync` |
| Synthèse | `deepsearch_answer`, `enrich`, `content_extractor`, `jina_reader` |

### `admin/`

SPA statique sans build :

- `index.html` : application ;
- `docs.html` : documentation ;
- `js/` : un module par page ;
- `js/corpus/` : sous-modules corpus ;
- `service-worker.js` : PWA.

---

## 5. Stockage

| Fichier | Contenu |
|---|---|
| `data/threads.db` | Threads, messages, clients, journal client |
| `data/api_calls.db` | Journal d'appels, spans, alertes |
| `data/corpus.sqlite` | Index FTS5 |
| `data/corpus-overlay/` | Mutations du corpus |
| `data/settings.json` | Réglages et secrets |
| `data/logs/` | Journaux JSONL |

---

## 6. Conventions

| Aspect | Convention |
|---|---|
| Langue | Français pour la documentation, l'UI et les messages |
| Erreurs | `HTTPException`, log associé, pas d'`except` muet |
| Config | `settings.json` + variables d'environnement, cache 30 s |
| Base | SQLite WAL, écritures verrouillées |
| Auth | Clé API, OAuth2, session admin, anonyme |
| Rate limit | Fenêtre glissante 60 s |
| Tests | pytest avec isolation `conftest.py` |
| Docs | `docs/` généré, `docs-users/` manuel |
| Sauvegardes | `*.bak-<motif>` uniquement |

---

## 7. Migrations

Deux migrations sont exécutées au démarrage :

- `002_drop_plaintext_keys.py` : supprime les credentials en clair ;
- `003_client_plan.py` : ajoute le plan client.

Voir [MIGRATIONS](./MIGRATIONS.md).

---

## 8. Points de vigilance

- Le routeur admin finit par un catch-all : tout nouveau routeur `/admin/...` doit être monté avant.
- Les sessions, le CSRF et le rate limit sont en mémoire : un seul worker est recommandé.
- Les caches agent (`/chat`) et recherche (`/search`) sont distincts.
- Le corpus de base est en lecture seule ; toute mutation passe par l'overlay.
- Le streaming SSE doit désactiver le buffering du proxy.
