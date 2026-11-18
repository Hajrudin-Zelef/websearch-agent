# scripts/build_datasets_index.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Build datasets_index.json from two curated awesome-datasets repos:
**Emplacement** : `scripts/build_datasets_index.py`

## API publique

- `def fetch_text(url: str)` — Fetch raw text from a URL, raise on failure.
- `def clean_description(desc: str)` — Collapse whitespace and truncate long descriptions.
- `def parse_rst(text: str)` — Parse RST README into a list of dataset dicts.
- `def parse_realtime_md(text: str)` — Parse the real-time datasets README (Markdown).
- `def main()`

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

- Contient des marqueurs de travail inacheve.
- 1 bloc(s) `except Exception` (chacun est journalise).
