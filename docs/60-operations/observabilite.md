# Observabilité — onglets Métriques

Les 4 onglets (Sources, Budget, Lentes/Coûteuses, Alertes) vivent dans le module
**Métriques** (`#page-metrics`) ; ils ne créent ni page ni entrée de navigation.
Le temps réel existant est conservé dans l'onglet **Temps réel**.

## Sources des données

| Onglet | Endpoint | Contenu |
|---|---|---|
| Sources | `GET /admin/api/activity/sources?range=` | appels, erreurs, p95, moyenne, état du circuit par source |
| Budget | `GET /admin/api/activity/budget` | dépense du mois, cumul journalier, prévision de fin de mois |
| Lentes / Coûteuses | `GET /admin/api/activity/slow?range=&by=duration\|cost\|tokens` | 25 appels les plus lourds ; clic → tiroir de détail (spans) |
| Alertes | `GET /admin/api/activity/alerts` | alertes actives, historique (50), seuils effectifs |

Les données proviennent de `data/api_calls.db` (`api_calls`, `api_spans`) et de
`data/llm_budget.json` ; rétention 30 jours.

## Seuils d'alerte

Les seuils sont lus par `core/alerts.py` (`_get_setting("alerts", …)`) et écrits
par le formulaire de l'onglet Alertes via `POST /admin/settings` :

```json
{
  "alerts": {
    "error_rate_pct": 20,
    "p95_s": 30,
    "window_min": 15,
    "min_requests": 10,
    "budget_pct": 80,
    "ip_max_5min": 120,
    "cooldown_min": 60,
    "interval_s": 60
  }
}
```

Bornes appliquées (clamp silencieux, l'UI réaffiche la valeur réellement stockée) :

| Clé | Bornes |
|---|---|
| `error_rate_pct` | 1 – 100 |
| `p95_s` | 1 – 300 |
| `window_min` | 1 – 1440 |
| `min_requests` | 1 – 100 000 |
| `budget_pct` | 10 – 100 |
| `ip_max_5min` | 10 – 100 000 |
| `cooldown_min` | 1 – 1440 |
| `interval_s` | 15 – 3600 |

Sans entrée dans `_SETTINGS_SCHEMA`, la section était ignorée sans erreur : c'est
pourquoi `alerts` y est déclarée et testée (`tests/test_activity_alerts.py`).

## Comportement attendu

- Une alerte n'apparaît qu'après le passage de la boucle de fond (par défaut toutes
  les 60 s, `interval_s`) et n'est journalisée qu'une fois par `cooldown_min`.
- `history` reste vide tant qu'aucun seuil n'a été franchi.
- Le passage sur un autre onglet arrête le polling temps réel (`stopMetricsPolling`)
  et le retour sur « Temps réel » le relance.

## Conformité

- Aucun prompt ni réponse n'est stocké (métadonnées seules) — ADR 0009.
- IP anonymisées par défaut et rétention réglable : voir
  `docs/60-operations/confidentialite.md`.
- Index `(ts, ok)` et `(ip, ts)` ; au-delà de 1 M de lignes, `overview` et
  `budget` lisent `api_hourly` (`approx: true`).
