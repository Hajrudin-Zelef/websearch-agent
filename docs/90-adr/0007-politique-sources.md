# ADR 0007 — Politique des sources de recherche

**Statut** : accepte (2026-11-18).

## Contexte

L'audit des sources a revele : des cles stockees a deux endroits dont une seule
etait lue, Exa et Brave inactives malgre des cles valides, SearXNG declare
`unhealthy` a cause d'un port de healthcheck errone, DuckDuckGo toujours en echec
avec son backend par defaut, des reponses vides comptees comme des succes, et
aucun garde-fou de cout.

## Decision

1. **Secrets** : `core/secrets.py` est le seul point de lecture. Priorite a la
   variable d'environnement, puis a `data/settings.json` (non versionne, 0600).
   L'admin ecrit dans ce magasin et met a jour l'environnement du processus.
2. **Metadonnees** : `sources/registry.py` decrit chaque source (cout, latence,
   timeout, priorite, quota). C'est la reference pour la selection et le budget.
3. **Sante** : `core/source_health.py` derive l'etat des appels reels
   (`ok` / `degraded` / `down` / `unknown`). Une source `down` est ecartee.
4. **Budget** : `sources/budget.py` applique un quota quotidien aux sources
   payantes ; une source epuisee est ignoree jusqu'au lendemain.
5. **Selection** : `sources/selection.py` filtre cle, circuit, sante, budget et
   exclut les sources lentes (`agent_reach_web`) hors mode profond (niveau 3).
6. **Fusion** : `sources/merge.py` canonise les URL et applique un RRF pondere,
   avec plafond par domaine.
7. **Vide != succes** : `core/source_telemetry.py` distingue `ok`, `empty`,
   `error` ; les vides repetes ouvrent le circuit (5) et font baisser la sante.
8. **Adaptateurs** : DDG utilise `backend=html` avec repli ; SearXNG expose
   `time_range`, `language`, `safesearch` et une liste d'engines optionnelle.

## Consequences

- Une cle ajoutee dans l'admin est active immediatement, sans redemarrage.
- Une source qui tombe degrade la recherche au lieu de la casser.
- Le cout est borne par requete (2 sources payantes) et par jour (quotas).
- Le diagnostic se fait avec `scripts/check_sources.py --live` et l'ecran
  « Sante et budget » des sources.
