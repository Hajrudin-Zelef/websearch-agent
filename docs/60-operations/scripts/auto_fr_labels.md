# scripts/auto_fr_labels.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Etiquetage FR automatique apres collecte, fail-open et plafonne.
**Emplacement** : `scripts/auto_fr_labels.py`

## API publique

- `def night_key(now: datetime | None=None)` — Cle de nuit : une nuit 22h-08h Paris partage la date de son debut.
- `def fetch_weekly_usage_percent(api_key: str | None=None, *, transport: Callable[[str, dict[str, str], float], tuple[int, Any]] | None=None)` — Compteur hebdomadaire OpenCode en pourcentage, None si indisponible.
- `def load_label_shas()` — SHA des etiquettes valides connues (versionnees + dossier persistant).
- `def select_unlabeled_en(index_path: Path, label_shas: dict[str, Any] | None, *, limit: int=DEFAULT_MAX_PER_NIGHT, collection: str | None=None)` — Fiches EN sans etiquette valide pour leur SHA, plus recentes d'abord.
- `def append_labels_jsonl(persist_path: Path, labels: list[dict[str, Any]])` — Ajoute les etiquettes valides au JSONL persistant (jamais de .md).
- `def update_index_labels(index_path: Path, labels: list[dict[str, Any]])` — Met a jour uniquement les lignes etiquetees (FTS via triggers).
- `def default_runner(rows: list[dict[str, Any]], work_dir: Path, concurrency: int)` — Lance `scripts/run_fr_labels.py` sur une copie de travail .backup.
- `def run_auto_fr_labels(*, index_path: Path | None=None, persist_path: Path | None=None, state_path: Path | None=None, max_per_night: int=DEFAULT_MAX_PER_NIGHT, weekly_limit_percent: float=DEFAULT_WEEKLY_LIMIT_PERCENT, usage_getter: Callable[[], float | None] | None=None, runner: Callable[[list[dict[str, Any]], Path, int], dict[str, Any]] | None=None, indexer: Callable[[], Any] | None=None, batch_size: int=DEFAULT_BATCH_SIZE, now: datetime | None=None, concurrency: int=DEFAULT_CONCURRENCY, label_shas: dict[str, Any] | None=None, collection: str | None=None)` — Execute un passage nocturne d'etiquetage, sans jamais lever.
- `def after_import(**kwargs: Any)` — Accroche post-import fail-open : ne bloque jamais la collecte.
- `def build_parser()`
- `def main(argv: list[str] | None=None)`

## Dépendances

- `core.logging_setup`
- `core.secrets`
- `sources`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- `corpus.fr_labels.auto`

## Tests associés

- `tests/test_auto_fr_labels.py`
- `tests/test_collector.py`

## Points de vigilance

- 8 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
