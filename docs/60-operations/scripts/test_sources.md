# scripts/test_sources.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Teste chaque source de recherche une par une et rapporte son etat.
**Emplacement** : `scripts/test_sources.py`

## API publique

- `def run_source(name: str, query: str, timeout: int)`
- `def main()`

## Dépendances

- `core.settings`
- `sources`
- `sources.router`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus_ui.py`

## Points de vigilance

- 6 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
