# scripts/count_mojibake.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Compte le mojibake UTF-8 (decode en cp1252/latin-1) par collection.
**Emplacement** : `scripts/count_mojibake.py`

## API publique

- `def count_mojibake(db_path: Path)` — Rapport mojibake d'une copie .backup (lecture seule, refus sinon).
- `def main(argv: list[str] | None=None)`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_count_mojibake.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
