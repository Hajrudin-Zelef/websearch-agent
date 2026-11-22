# admin/js/metrics.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/metrics.js`

## API publique

- `buildMetricsDetailContent()`
- `fetchMetrics()`
- `loadMetricsHistory()`
- `renderCallsChart()`
- `renderCircuitBreakers()`
- `renderLatencyChart()`
- `renderMetricsDashboard()`
- `renderOriginBreakdown()`
- `renderOriginList()`
- `renderSourceTable()`
- `showMetricsDetail()`
- `startMetricsPolling()`
- `stopMetricsPolling()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#callsGrad`
- Element DOM `#latGrad`
- Element DOM `#logs-panel`
- Element DOM `#metrics-detail-body`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_integration.py`
- `tests/test_observability_ui.py`

## Points de vigilance

- Aucun point de vigilance automatique.
