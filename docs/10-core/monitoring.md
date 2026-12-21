# core/monitoring.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Monitoring — compteurs par source, latence, erreurs.
**Emplacement** : `core/monitoring.py`

## API publique

- `class SourceStats` — Statistiques par source de recherche, avec breakdown par origine (chat/search).
- `class CacheStats` — Statistiques du cache.
- `class AgentStats` — Statistiques de l'agent.
- `class RateLimitStats` — Statistiques du rate limiting.
- `def get_all_metrics()` — Retourne toutes les métriques.
- `def save_snapshot()` — Enregistre un snapshot courant des metriques + purge au-dela de la retention.
- `def get_history(since_seconds: int=3600)` — Retourne l'historique des snapshots depuis N secondes.
- `def start_snapshot_thread()` — Demarre le thread de snapshot periodique (idempotent).

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_fr_labels_index.py`
- `tests/test_import_livraisons.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
