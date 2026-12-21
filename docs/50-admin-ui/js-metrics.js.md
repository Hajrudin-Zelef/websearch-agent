# admin/js/metrics.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/metrics.js`

## API publique

- `loadSystemHealth()`
- `renderSystemDeps()`
- `renderSystemError()`
- `renderSystemHealth()`
- `renderSystemResources()`
- `renderSystemSaturation()`
- `setMetricsLive()`
- `startMetricsPolling()`
- `stopMetricsPolling()`
- `sysBytes()`
- `sysSeries()`
- `sysStatus()`
- `sysTone()`
- `sysUptime()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Aucun element DOM statique.

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_admin_ia.py`
- `tests/test_import_livraisons.py`
- `tests/test_integration.py`
- `tests/test_metrics_ui.py`
- `tests/test_observability_ui.py`

## Points de vigilance

- Aucun point de vigilance automatique.
