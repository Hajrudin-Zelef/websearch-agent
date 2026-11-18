# scripts/gen_docs.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Genere la documentation technique, un fichier Markdown par fichier source.
**Emplacement** : `scripts/gen_docs.py`

## API publique

- `def doc_path(source: Path)`
- `def catalog()`
- `def write()`
- `def check()`
- `def main()`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_docs_coverage.py`

## Points de vigilance

- Contient des marqueurs de travail inacheve.
- 3 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
