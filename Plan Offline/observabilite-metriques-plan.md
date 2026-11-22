# Observabilité intégrée à Métriques — plan d'exécution

**But** : ajouter 4 onglets (Sources, Budget, Lentes/Coûteuses, Alertes) dans le module
Métriques existant, sans nouvelle page ni régression du temps réel.

## Décisions
- Emplacement : `#page-metrics` (pas de nouvelle entrée de nav).
- Seuils : persistés via `POST /admin/settings` → section `alerts` (schéma + bornes à ajouter).
- Alertes : lecture seule + filtres (pas d'acquittement).
- Module JS : `admin/js/observability.js` (logique des 4 nouveaux onglets).

## T1 — Backend seuils persistables
- `routes/admin.py` : `_SETTINGS_SCHEMA["alerts"]` + `_BOUNDS`.
- `tests/test_activity_alerts.py` : validation, bornes, types, persistance, `alerts.config()`.
- Corrige un bug silencieux : la section `alerts` était ignorée sans erreur.

## T2 — HTML onglets dans Métriques
- `admin/index.html` : `#metrics-tabs` (live/sources/budget/slow/alerts),
  contenu existant enveloppé dans `#mt-pane-live`, 4 panneaux vides, script `observability.js`.

## T3 — CSS
- `admin/premium.css` : `#page-metrics` ajouté aux sélecteurs des variables `--act-*` (197)
  et des règles mobiles `.act-table` (267-276).

## T4 — `admin/js/observability.js`
`obInit`, `mtTab`, `obSources`, `obBudget`, `obSlow`, `obAlerts`, `obSaveThresholds`.
Réutilise `api()`, `actSpark`, `actBars`, `actEsc`, `actMs`, `actN`, `actLab`, `actOpen`.

## T5 — Branchement
- `admin/js/init.js` : `obInit()` à l'entrée sur la page.
- `admin/service-worker.js` : bump.

## T6 — Docs + vérification
- `tests/test_observability_ui.py` (statique), `docs/60-operations/observabilite.md`,
  générateurs, pytest, rebuild, smoke admin (4 endpoints + aller-retour des seuils).
