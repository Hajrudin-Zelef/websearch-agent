# scripts/collect_urls.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Collecte les URLs deposees dans l'inbox et met a jour le corpus.
**Emplacement** : `scripts/collect_urls.py`

## API publique

- `def build_parser()`
- `def main(argv: list[str] | None=None)`

## Dépendances

- `sources`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_cli.py`
- `tests/test_collect_dedup.py`
- `tests/test_collector.py`
- `tests/test_corpus_push.py`
- `tests/test_write_lock.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
