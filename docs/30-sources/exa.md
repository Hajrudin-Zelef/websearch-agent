# sources/exa.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Exa — recherche semantique via l'API Exa (exa.ai).
**Emplacement** : `sources/exa.py`

## API publique

- `def exa_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche semantique via Exa et retourne des resultats structures.

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_admin_keys.py`
- `tests/test_admin_sources.py`
- `tests/test_budget.py`
- `tests/test_collect_clean.py`
- `tests/test_collect_cli.py`
- `tests/test_collect_dedup.py`
- `tests/test_collect_fetch.py`
- `tests/test_collect_format.py`
- `tests/test_collector.py`
- `tests/test_corpus.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_push.py`
- `tests/test_corpus_sync.py`
- `tests/test_corpus_tool.py`
- `tests/test_corpus_verify.py`
- `tests/test_corpus_warm.py`
- `tests/test_count_mojibake.py`
- `tests/test_deepsearch.py`
- `tests/test_events.py`
- `tests/test_feed_collector.py`
- `tests/test_fr_labeling.py`
- `tests/test_fr_labels_index.py`
- `tests/test_import_livraisons.py`
- `tests/test_jina_reader.py`
- `tests/test_merge.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_rag_contract.py`
- `tests/test_refusal.py`
- `tests/test_release_hygiene.py`
- `tests/test_search_enrich.py`
- `tests/test_search_read_top.py`
- `tests/test_search_relevance.py`
- `tests/test_secrets.py`
- `tests/test_source_telemetry.py`
- `tests/test_sources_adapters.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_new.py`
- `tests/test_sources_registry.py`
- `tests/test_ssrf.py`
- `tests/test_write_lock.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
