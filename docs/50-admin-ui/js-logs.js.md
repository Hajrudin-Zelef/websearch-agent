# admin/js/logs.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/logs.js`

## API publique

- `clearLogs()`
- `downloadLogs()`
- `fetchLogs()`
- `filterLogs()`
- `renderLogsTimeline()`
- `setLogCategory()`
- `setLogLevel()`
- `startLogs()`
- `stopLogs()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#logs-empty-state`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_integration.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`
- `tests/test_systemctl.py`

## Points de vigilance

- Aucun point de vigilance automatique.
