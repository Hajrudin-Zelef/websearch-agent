# scripts/eval_rag.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Evalue le golden set RAG (recall@k, quality) par groupe calibration/holdout/volatile.
**Emplacement** : `scripts/eval_rag.py`

## API publique

- `def verify_holdout_v4_integrity(golden_path: Path)` — Refuse tout lancement du holdout v4 fige si son SHA-256 diverge.
- `def load_cases(golden_path: Path)` — Charge les cas apres controle d'integrite du holdout v4 fige.
- `def evaluate_golden(cases: list[dict[str, Any]], search_fn: Callable[[str, int], dict[str, Any]], *, limit: int=5, identity: dict[str, Any] | None=None, phrase_hit_fn: Callable[[str], int] | None=None, exclude_holdout: bool=False, warm_up: bool=False)`
- `def default_phrase_hits(query: str)` — Nombre de chunks contenant la requete comme phrase exacte FTS5.
- `def default_search(query: str, limit: int)`
- `def main(argv: list[str] | None=None)`

## Dépendances

- `routes`
- `sources`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_rag_eval.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
