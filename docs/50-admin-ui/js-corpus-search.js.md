# admin/js/corpus/search.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/corpus/search.js`

## API publique

- `corpusCalibDelta()`
- `corpusCalibMean()`
- `corpusCalibReason()`
- `corpusClearSearchHistory()`
- `corpusEnsureCalibState()`
- `corpusExportCalibration()`
- `corpusHighlight()`
- `corpusOpenFromSearch()`
- `corpusPushSearchHistory()`
- `corpusReadCalibRun()`
- `corpusReadSearchHistory()`
- `corpusRenderCalibration()`
- `corpusRenderSearch()`
- `corpusRenderSearchHistory()`
- `corpusReplaySearch()`
- `corpusSearchTerms()`
- `runCalibration()`
- `searchCorpus()`
- `setCalibFilter()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Aucun element DOM statique.

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_activity.py`
- `tests/test_admin_mobile_cards.py`
- `tests/test_admin_sources.py`
- `tests/test_alerts_ui.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_backup_restore.py`
- `tests/test_budget.py`
- `tests/test_collect_fetch.py`
- `tests/test_collector.py`
- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_mobile.py`
- `tests/test_corpus_render.py`
- `tests/test_corpus_store.py`
- `tests/test_corpus_tool.py`
- `tests/test_corpus_ui.py`
- `tests/test_corpus_warm.py`
- `tests/test_dashboard_ui.py`
- `tests/test_deepsearch.py`
- `tests/test_docs_users.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`
- `tests/test_fr_labeling.py`
- `tests/test_fr_labels_index.py`
- `tests/test_groups.py`
- `tests/test_integration.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`
- `tests/test_merge.py`
- `tests/test_oauth.py`
- `tests/test_observability_ui.py`
- `tests/test_parser.py`
- `tests/test_plans_concurrency.py`
- `tests/test_rag_auth.py`
- `tests/test_rag_contract.py`
- `tests/test_rag_eval.py`
- `tests/test_rag_routes.py`
- `tests/test_router.py`
- `tests/test_routes.py`
- `tests/test_search_enrich.py`
- `tests/test_search_read_top.py`
- `tests/test_search_relevance.py`
- `tests/test_settings_modal.py`
- `tests/test_settings_resilience.py`
- `tests/test_source_groups.py`
- `tests/test_source_telemetry.py`
- `tests/test_sources_adapters.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_new.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
