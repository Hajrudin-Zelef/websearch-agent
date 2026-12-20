# scripts/eval_rag.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Evalue le golden set RAG (recall@k, quality) separement calibration/holdout.
**Emplacement** : `scripts/eval_rag.py`

## API publique

- `def evaluate_golden(cases: list[dict[str, Any]], search_fn: Callable[[str, int], dict[str, Any]], *, limit: int=5, identity: dict[str, Any] | None=None)`
- `def default_search(query: str, limit: int)`
- `def main(argv: list[str] | None=None)`

## Dépendances

- `routes`
- `sources`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_rag_eval.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
