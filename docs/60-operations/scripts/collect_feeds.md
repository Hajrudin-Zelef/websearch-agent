# scripts/collect_feeds.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Collecte les nouveautes des flux RSS IA/tech et met a jour le corpus.
**Emplacement** : `scripts/collect_feeds.py`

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
- `tests/test_corpus_push.py`
- `tests/test_feed_collector.py`
- `tests/test_write_lock.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
