# sources/collect_clean.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Nettoyage du contenu collecte : retire navigation, pubs, pieds de page et images.
**Emplacement** : `sources/collect_clean.py`

## API publique

- `def clean_markdown_content(text: str)` — Retire les blocs de bruit Markdown et normalise le texte restant.
- `def extract_main_content(html_text: str)` — Extrait l'article principal depuis du HTML via trafilatura (markdown).
- `def is_noisy_content(text: str)` — Vrai si le contenu semble encore domine par menus/liens/publicites.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_clean.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
