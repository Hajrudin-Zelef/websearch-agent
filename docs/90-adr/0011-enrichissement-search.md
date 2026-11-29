# ADR 0011 — Enrichissement de `/search` par le corpus local

**Statut** : accepte (2026-11-29).

## Contexte

CETAS Lite (VPS) consomme `GET /search` comme fournisseur complementaire. Il a
son propre corpus/RAG local ; notre corpus de 25 306 fiches lui est utile, mais
il ne peut pas appeler `/rag` ou `/deepsearch` sans modification de son code et
un redeploiement. Son timeout sur `/search` est de 4 000 ms.

## Decision

Enrichir **la reponse de `/search`** cote serveur, par client :

- `off` (defaut) : comportement inchange ;
- `corpus` : 2-3 fiches du corpus, inserees par RRF (poids 0,9), uniquement si
  `covered` **et** `bm25Top >= 9` ;
- `deep` : consolidation corpus + web multi-sources (sans LLM) quand le routeur
  juge la requete complexe (`level >= 2` et `score >= 50`).

Les fiches portent `type: "corpus"` (champ ignore par les parseurs tolerants) et
une URL : la `source` http(s) d'origine si elle existe, sinon un lien signe
stable `https://<base>/c/<token>` (HMAC-SHA256, secret persiste dans
`settings.json`, revocable par rotation).

Le mode fait partie de la cle de cache de `/search` pour eviter qu'un client
enrichi et un client non enrichi se servent mutuellement leurs reponses.

## Consequences

- Aucun changement ni redeploiement cote CETAS Lite.
- Seuil calibre : les requetes pertinentes mesurent `bm25Top >= 10,2`, le faux
  positif « quelle heure est-il » 7,0. Un seuil a 25 (regle crosslingue) aurait
  tout exclu.
- `deep` depasse le timeout de 4 s de CETAS ; il faut le relever (~12 s) avant
  de l'activer pour ce client.
- Le corpus devient consultable par lien, sans cle d'API (page `noindex`,
  rate-limitee par IP, non enumerable).
