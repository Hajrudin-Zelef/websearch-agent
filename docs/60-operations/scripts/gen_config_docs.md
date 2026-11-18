# scripts/gen_config_docs.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Genere la reference de configuration dans `docs/00-architecture/configuration.md`.
**Emplacement** : `scripts/gen_config_docs.py`

## API publique

- `def build()`
- `def main()`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_docs_coverage.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
