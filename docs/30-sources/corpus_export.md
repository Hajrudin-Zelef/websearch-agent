# sources/corpus_export.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Export du corpus vers un depot versionne.
**Emplacement** : `sources/corpus_export.py`

## API publique

- `def plan(source: Path)` — Fichiers a exporter, tries par chemin relatif.
- `def dry_run(source: Path)`
- `def export(source: Path, out: Path, version: str | None=None, force: bool=False)` — Copie l'actif du corpus vers `out` et ecrit VERSION/CHANGELOG/MANIFEST.
- `def dry_run_effective()`
- `def export_effective(out: Path, version: str | None=None, force: bool=False)` — Exporte la vue effective (surcharges appliquees, tombstones exclus).

## Dépendances

- `sources`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit/ecrit l'index corpus et/ou la couche overlay.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_corpus_export.py`

## Points de vigilance

- Aucun point de vigilance automatique.
