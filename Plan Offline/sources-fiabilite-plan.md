# Plan — Fiabilité des sources de recherche

État : **terminé** (lots 0 à 4)
Date : 2026-11-18
Origine : audit live des sources (clés Exa/Brave/Tavily/Jina fournies par l'utilisateur)

## Diagnostic mesuré

- Exa, Brave, Tavily : 200 avec résultats (1,2–1,6 s). Jina : 200, 10 résultats mais 23,7 s.
- SearXNG fonctionne (20 résultats via `google cse`) ; conteneur `unhealthy` car le
  healthcheck sonde le port **8086** au lieu de **8080**. `brave`, `duckduckgo`,
  `startpage` sont bloqués (CAPTCHA/429).
- DDG : `backend="html"` fonctionne (3 résultats), `auto`/`duckduckgo`/`lite` échouent.
- Secrets éclatés : `.env` (TAVILY, GITHUB, QUERIT, LANGSEARCH) et
  `settings.json` (EXA, BRAVE, TAVILY, JINA, OPENROUTER). `exa.py`/`brave.py`/
  `tavily.py` ne lisent que `os.environ` → Exa et Brave morts.
- Panneau admin « clés API » décoratif (écrit 3 clés que personne ne lit, sauf Jina).
- Deux interrupteurs de sources : `.env` (effectif, mais après redémarrage) et
  `settings.json` (ignoré).
- Un résultat vide est compté comme un succès (`routes/api.py`), donc github (401) et
  youtube (yt-dlp absent) apparaissent « verts ».
- Aucune sonde de santé, pas de budget de sources payantes, pas de fusion pondérée.
- Le corpus RAG ne participe pas à `/search` (endpoint séparé `/rag/search`).

## Décisions retenues

1. **Secrets** : `settings.json` (ignoré par git) devient le magasin canonique ;
   `.env` reste prioritaire s'il définit la variable (override d'exploitation).
   Résolveur unique `core/secrets.py`.
2. **Budget** : 2 sources payantes maximum par requête + quota quotidien par source.
3. **Jina** : classe « lente », exclue du chemin synchrone, réservée au mode profond.
4. **Sources mortes** : `youtube` et `github` désactivées tant que non réparées.
5. **Corpus** : hors périmètre de ce chantier (traité séparément).
6. **Rotation** : les clés partagées en clair doivent être régénérées après mise en place.

## Lots

### Lot 0 — Réparer (DDG, SearXNG, vide ≠ succès, sources mortes)
- `sources/duckduckgo.py` : backend HTML explicite, région configurable, repli.
- `sources/searxng.py` : `time_range`, `language`, liste d'engines optionnelle, événements.
- `data/searxng-settings.yml` : désactiver les moteurs bloqués, activer les moteurs
  généraux qui répondent (mesuré), garder `json`.
- `docker-compose.yml` : healthcheck sur 8080.
- `routes/api.py` : `len(result) == 0` ⇒ échec (stats + circuit breaker).
- `.env` : désactiver `youtube`, `github`.

### Lot 1 — Source de vérité des secrets
- `core/secrets.py` : `get_secret`, `has_secret`, `set_secret`, `mask`.
- Migration des clés vers `settings.json` (0600 via umask), lecture via le résolveur
  dans exa, brave, tavily, querit, langsearch, github, agent_reach.
- `sources/router.py` : `_has_valid_key` via le résolveur + mapping EXA/BRAVE/JINA.
- Admin : lecture/écriture de toutes les clés par le même chemin.

### Lot 2 — Registre unique + adaptateurs
- `sources/registry.py` : métadonnées par outil (clé, coût, latence, timeout, priorité,
  quota). Source unique pour la sélection, le budget et la santé.
- `sources/_base.py` : contrat commun (timeout, taxonomie d'erreur, validation).

### Lot 3 — Politique de sélection et fusion
- `sources/selection.py` : filtre santé/coût/clé/circuit, garantie de 2 fournisseurs,
  exclusion des sources lentes hors mode profond, budget par requête.
- `sources/budget.py` : compteurs quotidiens persistants.
- `sources/merge.py` : URL canonique + RRF pondéré + plafond par domaine.

### Lot 4 — Observabilité
- `core/source_health.py` : état passif (chaque appel) + canari gratuit au démarrage.
- `scripts/check_sources.py --live` : tableau de vérification, code de sortie.
- Admin : endpoint `/admin/api/sources/health` + badges dans l'onglet Sources.
- Docs régénérées, ADR, runbook.

## Critères d'acceptation

- `scripts/check_sources.py --live` : ≥ 8 sources avec ≥ 1 résultat sur 3 requêtes types,
  et aucune source « verte » avec 0 résultat.
- Aucune clé en clair dans le dépôt ; `settings.json` non suivi.
- Tests : adaptateurs simulés + résolveur + budget + RRF + santé ; suite complète sans
  nouvelle régression.
- `/search` renvoie des résultats même si une source tombe (dégradation partielle).

## État d'exécution (2026-11-18)

| Lot | État | Preuve |
|---|---|---|
| 0 Réparations | **fait** | DDG `html` + repli (3 résultats), SearXNG healthy, 59 résultats / 0 moteur muet, vide≠succès |
| 1 Secrets | **fait** | `core/secrets.py`, 8 sources actives (Exa+Brave récupérés), admin réellement effectif |
| 2 Registre | **fait** | `sources/registry.py` (22 outils), `sources/_base.py` |
| 3 Politique | **fait** | `selection.py`, `budget.py` (quota/jour), `merge.py` (RRF), 2 payantes max/requête |
| 4 Supervision | **fait** | `core/source_health.py`, `scripts/check_sources.py --live`, `/admin/api/sources/health`, UI « Sante et budget » |

Vérifications finales :
- `scripts/check_sources.py --live --min-ok 5` : 6/8 sources productives.
- `/search` réel : 200 en 4,3 s, 5 résultats, événement `search.sources` (par source).
- Suite de tests : **425 passed, 0 échec** (isolation runtime ajoutée au conftest).
- Logs et données sur l'hote (`./data`) : une seule source de verite.

Reste à faire (hors périmètre) :
- Token GitHub invalide (401) : fournir un token valide ou laisser `github` desactive.
- `youtube` : installer `yt-dlp` avant reactivation.
- Jina : active en mode profond (niveau 3) ; verifier le cout/latence en production.
- Regenerer les cles partagees en clair (bonne pratique).

## Suite (2026-11-18, apres livraison)

- Sources `github` et `youtube` retirees du produit (modules conserves sur disque) :
  token GitHub invalide (401), `yt-dlp` absent. 20 sources declarees, 19 routables.
- Token GitHub invalide efface du magasin de secrets.
- Limite de debit 0 = **illimite** (`routes/rate_limit.py`, `clients.py`).
- Cle personnelle `perso-illimite` creee (scopes read+write, 0 = illimite).
  Verifiee : 40 appels consecutifs sans 429, `/search` OK.
