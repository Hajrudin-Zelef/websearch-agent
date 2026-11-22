# ADR 0008 — API ouverte aux applications externes

**Statut** : accepté (2026-11-19).

## Contexte

L'API (`/search`, `/chat`, `/rag/*`, `/deepsearch`) est destinée à être consommée
par des applications externes (LXC locaux, VPS). L'authentification se fait par
clé (`Authorization: Bearer ws_...` ou `X-API-Key`), **jamais par cookie** pour
les apps tierces. Deux blocages existaient : CORS vide en production, et
documentation inaccessible sans session admin.

## Décision

1. **CORS permissif par défaut** : `CORS_ORIGINS` vide ou `*` ⇒
   `allow_origins=["*"]` avec `allow_credentials=False` (obligatoire : les
   navigateurs refusent `*` avec credentials). Une liste explicite réactive les
   credentials pour les déploiements qui en ont besoin.
2. **Documentation publique** : nouveau drapeau `PUBLIC_DOCS` (défaut `true`) qui
   ouvre `/docs`, `/redoc` et `/openapi.json` **sans authentification**. La
   session admin reste requise pour `/admin/*`.
3. **Index public** : `GET /api` renvoie la liste des endpoints, la version, les
   URLs de documentation et le mode d'authentification.
4. **`/health` enrichi** : version, nombre de sources actives/total — utilisable
   par un monitoring distant.
5. **En-têtes** : `X-Request-ID`, `X-Cache` et `Retry-After` exposés en CORS pour
   le diagnostic côté client.

## Conséquences

- Une app externe peut appeler l'API sans configuration préalable, en fournissant
  simplement sa clé.
- En production, `PUBLIC_API_ANONYMOUS=false` rend la clé obligatoire ; les
  limites restent celles du plan du client (`basic`/`standard`/`unlimited`).
- Les docs exposent les schémas OpenAPI, ce qui permet de générer des SDK.
