# Plan — reste à faire (validations, robustesse, perf, refonte)

**Statut** : plan enregistré, **non exécuté** (à reprendre plus tard).
**Date** : 2026-11-22. **Base** : `main` = `d6dd5bf`.
**Périmètre** : sections A (validations + 3 correctifs), B (réseau & deepsearch),
C (qualité/perf), D (refonte premium, plan séparé).

---

## 0. Constats vérifiés (lecture seule, avant d'agir)

| Point | État réel | Preuve |
|---|---|---|
| A1 deepsearch → LLM | Bloc `add_llm` ajouté au commit `d6dd5bf` ; les 3 lignes `/deepsearch` en base datent de 16:53–17:05, **avant** le déploiement → `llm_calls=0`, `extra.llm=[]` | `data/api_calls.db` (id 453/457) |
| A1 tableau | Déjà codé : `admin/js/activity.js:333` mappe `r.extra.llm`, `:360` rend la table « Appels LLM » | code |
| A2 traceback | `core/logging_setup.py:126` garde les **8000 premiers** caractères → la ligne fautive (fin de pile) est coupée ; `routes/activity.py:519` recoupe à 8000 | code |
| A3 intents | Déjà corrigé : plus aucun `["intents"]` / `["domains"]` en dur ; la ligne 500 (id 374) est **historique** | `grep` |
| A4 Classements→Journal | Fonctionnel : `dashTopCard` → `dashGoJournal(kind, data-v)` | `admin/js/dashboard.js:164-183` |
| A5 rollup | `_overview_accelerated` renvoie `by_model:{}, top:{}, errors:[]` et un `kpi` **sans** `err5xx/err4xx` ; table `api_hourly` **inexistante** (seuil 1 M jamais atteint) → bug latent | `routes/activity.py` + requête |
| **A0 groupe payant** | **0 membre** dans `payant` alors que **8 providers sont facturés** ; tous classés `gratuit` | `sources/groups.py:36-40` |
| B1 IP | nginx envoie `X-Real-IP=$remote_addr` (IP NATée `10.10.10.1`) ; pas de module realip ; `get_client_ip` ne retient `x-real-ip` que si le pair est privé → **tous les clients externes partagent le bucket 30/min** | `nginx.conf:62`, `routes/rate_limit.py:88` |
| B2 durée synthèse | `_log_usage` passe la durée **totale** de la requête à `add_llm` ; `synthesize()` ne mesure rien ; aucun span deepsearch | `routes/deepsearch.py:76`, `sources/deepsearch_answer.py:94` |
| B3 alertes UI | `/admin/api/activity/alerts` → `{active, history, config}` existe ; Dashboard ne l'appelle pas, aucun badge d'onglet | `routes/activity.py`, `admin/js/dashboard.js` |
| C1 `_app_logs` | relit **tout** `data/logs/app.jsonl` (3,4 Mo, croissant) à chaque ouverture du panneau | `routes/activity.py:_app_logs` |
| C2 `.bak` | **53** fichiers `*.bak*` ; `.dockerignore` n'a pas `*.bak*` → embarqués par `COPY admin/` | `ls`, `.dockerignore` |
| C3 mobile | Seule règle : `@media(max-width:900px){.dash-split…}` ; pas de règle pour `act-tabs` / `act-drawer` | `admin/premium.css:314` |
| C4 code mort | `admin/pwa.js` (764 l., ancien `loadDashboard` sur `stats-grid`) et `admin/js/pwa.js` **non référencés** par `index.html`, `app.html`, `login.html`, service worker ni manifest | `grep` |

---

## 1. Décisions à prendre avant exécution

1. **A0 groupe payant** — laquelle ?
   - (a) règle stricte : `is_paid(t)` ⇒ `payant`, et `payant` prioritaire s'il a une source utilisable
     (searxng/wikipedia alors **inutilisés** tant qu'une clé payante est valide ; coût ≈ 0,001–0,01 $/req) ;
   - (b) payant seulement en `deep` / `/deepsearch`, gratuit pour `/search` ;
   - (c) panachage : 1 payant + 1 gratuit par requête.
2. **A5 rollup** — option A (détails bornés à 72 h + `partial:true`, simple) ou
   option B (table de dimensions `api_hourly_dim` exacte sur 30 j, plus lourde).
3. **B1 IP** — poser nginx realip + `trusted_hosts` maintenant (le réseau suit), ou
   attendre la désactivation du SNAT pour tester d'un coup.
4. **C2/C4** — supprimer les 53 `.bak` et les 2 `pwa.js` morts dans le même passage ?
5. **D** — plan séparé tout de suite, ou après validation A–C ?

---

## Phase A — Valider + 3 correctifs (+ A0)

### T-A0 — Classification des groupes de sources

**Files**
- Modify: `sources/groups.py` (`group_of`)
- Test: `tests/test_source_groups.py` (nouveau)

**Implémentation**
```python
def group_of(tool: str) -> str:
    override = _get_setting("source_groups", tool, "") or ""
    if override in GROUPS:
        return override
    if tool in BUILTIN:
        return BUILTIN[tool]
    meta = REGISTRY.get(tool)
    if meta and is_paid(tool):
        return "payant"
    return "gratuit"
```
Ajouter `is_paid` à l'import depuis `sources.registry`.

**Tests**
- Les 8 payants (`brave`, `exa`, `langsearch`, `oxylabs`, `parallel`, `querit`, `tavily`, `youcom`) sont dans `payant`.
- `searxng_search` reste `gratuit` ; `datasets_search` en `data` ; `news/research/wikipedia*` en `autre`.
- Un override `settings.source_groups` prime sur la dérivation.
- Selon la décision 1, `active_group()` vaut `payant` (a) ou reste `gratuit` (b/c).

**Acceptation** : page Sources → 8 providers sous « Payant » ; `GET /admin/sources` renvoie `group:"payant"` pour eux.

### T-A1 — Confirmer la capture LLM du deepsearch

- Lancer un `/deepsearch` avec une question inédite, puis
  `GET /admin/api/activity/call/{id}`.
- Attendu : `llm_calls=1`, `extra.llm[0].kind="synthesis"`, modèle + tokens + coût.
- Si `llm_calls=0` : le contexte de requête manque au moment de `_log_usage` →
  correctif dans `routes/deepsearch.py` + test `tests/test_deepsearch_llm_log.py`.

### T-A2 — Tracebacks complets (tête + queue)

**Files**
- Modify: `core/logging_setup.py:126`
- Modify: `routes/activity.py:519`
- Test: `tests/test_logging.py`

**Implémentation** : helper `clip_stack(text, head=6000, tail=2000)` qui conserve le
début, insère `… [N caractères tronqués] …`, puis la fin. Réutilisé aux deux endroits
(importer depuis `core.logging_setup`).

**Test** : pile de 40 000 caractères contenant `KeyError: 'intents'` en fin doit être
présente dans `stack`.

### T-A3 — Non-régression 500 sur `/chat` et `/deepsearch`

- Tests avec routeur v2 (`route_query` sans `intents`/`domains`) : les deux endpoints
  répondent 200, jamais 500.

### T-A4 — Rollup : détails manquants

**Files**
- Modify: `core/activity_rollup.py` (colonnes `err5xx`, `err4xx`)
- Modify: `routes/activity.py` (`_overview_accelerated`)
- Test: `tests/test_activity.py`

**Option A (recommandée)** : `partial: true` + `detail_window_hours = rollup.RAW_WINDOW`
et remplissage de `top` / `by_model` / `errors_5xx` / `kpi.err5xx|err4xx` par une
requête brute bornée à 72 h.
**Option B** : table `api_hourly_dim(hour, dim, key, calls, errors, tokens, cost, sum_ms)`.

**Test** : forcer `rollup.enabled()=True` avec 3 h de données → `err5xx>0`, `top.model`
non vide, `partial=true`.

---

## Phase B — Réseau & deepsearch

### T-B1 — IP réelle

- `nginx.conf` (bloc serveur `nws`) :
  ```nginx
  set_real_ip_from 10.10.10.1;
  set_real_ip_from 172.16.0.0/12;
  real_ip_header X-Forwarded-For;
  real_ip_recursive on;
  ```
- `server.py:119` : `ProxyHeadersMiddleware(trusted_hosts=[... "10.10.10.1", "172.18.0.0/16"])`.
- Script `scripts/check_client_ip.py` : lit la dernière ligne de `/admin/api/activity/logs`.
- Doc `docs/60-operations/ip-reelle.md` (2 options : realip nginx ou désactivation du SNAT).
- ⚠️ Sans changement réseau, `$remote_addr` reste `10.10.10.1` : realip ne suffit que
  si la passerelle transmet `X-Forwarded-For`.

### T-B2 — Durée de synthèse + spans deepsearch

- `synthesize()` : `t0 = time.perf_counter()` → `usage["duration_ms"]`.
- `_log_usage` : `duration_ms = usage.get("duration_ms") or duration*1000`.
- Spans `corpus`, `web`, `synthese` via `core/spans.span()`.
- Test : `usage.duration_ms` ≈ mesuré ; 3 spans dans `api_spans` pour un `/deepsearch`.

### T-B3 — Alertes dans l'onglet Système

- `loadDashboard()` : 4ᵉ fetch `/admin/api/activity/alerts`.
- Badge sur l'onglet Système (`active.length`) + section « Alertes actives / historique ».
- Doc : notifications via `fire_webhook` ⇒ URL publique requise (SSRF).

---

## Phase C — Qualité & performance

### T-C1 — `_app_logs` (lecture de queue)

Ouvrir en `'rb'`, lire les 2 derniers Mo par blocs de 256 Ko, s'arrêter après 200 lignes
ou dès que `request_id` est trouvé ; mémo `{request_id: (mtime, lines)}`.

### T-C2 — Nettoyage

Supprimer les 53 `*.bak*` ; ajouter `*.bak*` et `*.tar.gz` à `.dockerignore` ;
test `tests/test_image_hygiene.py` (aucun `.bak` dans `admin/`).

### T-C3 — Mobile

`@media(max-width:760px)` : `act-tabs` en scroll horizontal, `act-drawer` plein écran,
tables en cartes. Vérifier via DevTools/Playwright si disponible.

### T-C4 — Code mort

Supprimer `admin/pwa.js` et `admin/js/pwa.js` (confirmés non référencés) — ou les
aligner sur `#dash-root` si le mode PWA doit rester.

---

## Phase D — Refonte premium (plan séparé)

Métriques, Service, Paramètres, Apps, Clés API, Modèles, Sources.
Même méthode : capture → grep → patch → rebuild → vérif→ deploy → commit/push.
Un plan dédié par module ; **ne pas** mélanger avec A–C.

---

## Commandes de vérification (à chaque phase)

```bash
cd ~/websearch_agent
./venv/bin/python -m pytest -q                  # attendu : tout vert
./venv/bin/python scripts/gen_docs.py --write
./venv/bin/python scripts/gen_api_docs.py
docker compose up -d --build websearch-agent
curl -s localhost:4500/health
```

## Definition of done (par tâche)

- Test écrit d'abord, vu rouge, puis vert.
- `pytest -q` complet vert (576+ actuellement).
- Docs régénérées si l'API ou la config change.
- Déploiement vérifié (`/health`, endpoint concerné).
- Commit atomique + push (`main`).
