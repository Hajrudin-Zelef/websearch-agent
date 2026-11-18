# Vue d'ensemble

**But** : agent de recherche web multi-sources avec interface d'administration, corpus
documentaire local (RAG) et journalisation structuree.

## Composants

| Composant | Role |
|---|---|
| `server.py` | Application FastAPI, middlewares, montage des routeurs, hooks d'erreur |
| `routes/` | HTTP : `api`, `admin`, `auth`, `oauth`, `rag`, `corpus_admin`, `rate_limit` |
| `core/` | Briques : modeles, client LLM, outils, cache, SSRF, settings, monitoring, logs |
| `sources/` | 20+ sources de recherche + routeur d'intention + corpus local |
| `admin/` | Interface web (vanilla JS), pages et modules `corpus/*` |
| `data/` | Volumes d'execution : SQLite, overlays, logs (ignores par git) |

## Flux principal

1. Requete HTTP -> middlewares (proxy, compression, CORS, auth admin, CSRF, `request_id`).
2. Routeur d'intention (`sources/router.py`) choisit les sources.
3. Sources interrogees en parallele, resultats normalises.
4. Synthese LLM (fournisseur configure), avec outils.
5. Reponse JSON, journalisee (acces, erreurs, audit).

## Invariants

- **Fail-open** : une source ou le corpus en echec ne casse jamais la reponse.
- **Base corpus immuable** : ecritures uniquement dans l'overlay.
- **Aucune erreur silencieuse** : tout `except` logge ou relance (test AST bloquant).
- **Secrets jamais logges** : redaction centralisee.
- **Documentation par fichier** : couverture verifiee par test.
