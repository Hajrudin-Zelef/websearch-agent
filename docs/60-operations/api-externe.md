# Brancher une application externe

Guide destiné aux applications (LXC, VPS, scripts, front web) qui consomment
l'API WebSearch.

## 1. Adresse

```
https://votre-domaine.example
```

- `/api` — index des endpoints (public)
- `/health` — état du service (public)
- `/docs` — Swagger UI (public si `PUBLIC_DOCS=true`)
- `/openapi.json` — schéma OpenAPI

## 2. Authentification

Une clé par application, créée dans l'admin (**Clients**). Elle porte un **plan**
(`basic`, `standard`, `unlimited`) qui détermine débit, concurrence, accès à
`/deepsearch` et modèles autorisés.

```http
Authorization: Bearer ws_...
```
ou
```http
X-API-Key: ws_...
```

Une clé `unlimited` n'a aucune limite de débit ; `basic` et `standard` sont
bridés (30 et 300 requêtes/min) et partagent le même service sans se pénaliser.

## 3. Endpoints utiles

| Méthode | Chemin | Rôle |
|---|---|---|
| GET | `/search?q=...` | résultats web fusionnés (RRF) |
| POST | `/chat` | réponse rédigée (agent + outils) ; `stream:true` pour SSE |
| POST | `/rag/search` | recherche dans le corpus local |
| POST | `/deepsearch` | corpus + web + synthèse citée |
| GET | `/health` | supervision |

## 4. Exemples

```bash
curl -H "Authorization: Bearer $KEY" \
  "https://votre-domaine.example/search?q=fortigate+vlan&max_results=5"
```

```bash
curl -X POST "https://votre-domaine.example/chat" \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"message":"Explique les VLANs en 3 phrases"}'
```

```bash
curl -X POST "https://votre-domaine.example/deepsearch" \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"question":"Comment configurer un VLAN sur FortiGate ?","mode":"fast"}'
```

Streaming (SSE) :

```bash
curl -N -X POST "https://votre-domaine.example/chat" \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"message":"...","stream":true}'
```

## 5. CORS (applications navigateur)

- `CORS_ORIGINS` vide (ou `*`) ⇒ toutes les origines sont acceptées, **sans
  cookies** (l'auth passe par l'en-tête `Authorization`).
- Pour restreindre : `CORS_ORIGINS=https://mon-app.example.com,http://1.2.3.4:3000`.

## 6. Codes d'erreur

| Code | Signification |
|---|---|
| 401 | clé absente ou invalide |
| 403 | scope ou fonctionnalité non autorisée par le plan |
| 402 | budget LLM mensuel atteint (`/deepsearch`) |
| 429 | débit ou concurrence dépassés (`Retry-After` fourni) |
| 200 + `sources: []` | aucune source trouvée (ce n'est pas une erreur) |

## 7. Limites et bonnes pratiques

- Cache de 60 s sur `/search`, 5 min sur `/deepsearch` : réutiliser la même
  requête est gratuit (`X-Cache: HIT`).
- `/chat` et `/deepsearch` peuvent prendre 10–30 s (recherche + LLM) : prévoir un
  timeout client ≥ 60 s, et privilégier `stream:true` pour l'affichage.
- Toujours vérifier `count`/`sources` : un 200 avec 0 source est un résultat
  métier, pas une panne.
