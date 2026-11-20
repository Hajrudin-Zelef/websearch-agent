# scripts/fix_frontmatter.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Module `fix_frontmatter`.
**Emplacement** : `scripts/fix_frontmatter.py`

## API publique

- `def call(method, url, body=None)`
- `def find_base()`
- `def build(rel, content)`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
