# sources/corpus.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Corpus — index local FTS5 sur les chunks Markdown du corpus RAG.
**Emplacement** : `sources/corpus.py`

## API publique

- `def parse_chunk(text: str)` — Extrait frontmatter + corps d'un chunk. Ne leve jamais.
- `def entity_labels(query: str)` — Entites versionnees lisibles (« gpt 6 2 »), pour l'echo API et les logs.
- `def build_match_query(query: str, number_variants: bool=False)` — Expression FTS5 de recuperation (OR), ensuite filtree par ancrage + ratio.
- `def freshness()` — Fraicheur reelle de l'index (independante de l'etiquette VERSION).
- `def read_deletions()` — Tombstones de l'overlay indexes par chemin relatif. Ne leve jamais.
- `def effective_files()` — Fusion base + overlay : un enregistrement par chunk effectif.
- `def index_path(rel: str, trigger: str='mutation')` — Met a jour l'index pour un seul chunk (ajout, edition, suppression).
- `def build_index(force: bool=False, trigger: str='manual')` — Construit/actualise l'index. Fail-open : retourne l'etat, jamais d'exception.
- `def ensure_index()` — Construit l'index au premier usage (idempotent, un seul build).
- `def excerpt_is_usable(snippet: str, title: str='')` — Un snippet est utile s'il reste de la prose hors titre et boilerplate.
- `def model_families(query: str, max_families: int=3)` — Familles de modeles citees dans la requete, dans l'ordre, dedoublonnees.
- `def search_multi(query: str, limit: int=3, corpus_name: str | None=None)` — `search` + apport par famille quand la requete en cite plusieurs.
- `def warm_search()` — Prechauffe FTS/SQLite et le chemin de requete /rag/search.
- `def search(query: str, limit: int=3, corpus: str | None=None)` — Recherche exacte d'abord ; secours singulier/pluriel seulement si 0 hit.
- `def sources_for_paths(paths: list[str])` — URL d'origine (champ `source`) des chunks demandes, par chemin.
- `def corpora()` — Liste des corpus indexes avec leur nombre de chunks.
- `def status()` — Etat de l'index pour la supervision.

## Dépendances

- `core.logging_setup`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit/ecrit l'index corpus et/ou la couche overlay.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- `corpus.index.blocked`
- `corpus.index.end`
- `corpus.index.error`
- `corpus.mutation.index`
- `exception.suppressed`

## Tests associés

- `tests/test_admin_mobile_cards.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_collect_clean.py`
- `tests/test_collect_cli.py`
- `tests/test_collect_dedup.py`
- `tests/test_collect_format.py`
- `tests/test_collect_timer.py`
- `tests/test_collect_tmux.py`
- `tests/test_collector.py`
- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_export.py`
- `tests/test_corpus_guard.py`
- `tests/test_corpus_mobile.py`
- `tests/test_corpus_overlay.py`
- `tests/test_corpus_push.py`
- `tests/test_corpus_render.py`
- `tests/test_corpus_store.py`
- `tests/test_corpus_sync.py`
- `tests/test_corpus_tool.py`
- `tests/test_corpus_ui.py`
- `tests/test_corpus_verify.py`
- `tests/test_corpus_warm.py`
- `tests/test_count_mojibake.py`
- `tests/test_dashboard_ui.py`
- `tests/test_deepsearch.py`
- `tests/test_feed_collector.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`
- `tests/test_fr_labels_index.py`
- `tests/test_import_livraisons.py`
- `tests/test_livraisons_timer.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_rag_contract.py`
- `tests/test_rag_routes.py`
- `tests/test_run_fr_labels.py`
- `tests/test_search_enrich.py`
- `tests/test_search_relevance.py`
- `tests/test_write_lock.py`

## Points de vigilance

- 13 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
