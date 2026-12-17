# sources/collect_dedup.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Index global anti-doublon pour les nouveaux chunks collectes.
**Emplacement** : `sources/collect_dedup.py`

## API publique

- `def content_fingerprint(body: str)` — Empreinte exacte d'un corps de chunk (titre d'en-tete et espaces ignores).
- `class GlobalDedupIndex` — Base SQLite separee des empreintes de chunks (lecture seule sur l'ancien).

## Dépendances

- `sources`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_dedup.py`

## Points de vigilance

- Aucun point de vigilance automatique.
