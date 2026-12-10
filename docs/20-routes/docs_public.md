# routes/docs_public.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Documentation client publique (`/guides`), accessible sans session admin.
**Emplacement** : `routes/docs_public.py`

## API publique

- `def guides()` — Page de documentation publique.
- `def guide_file(filename: str)` — Sert un Markdown de docs-users/ (lecture seule, sans authentification).

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_public_docs.py`

## Points de vigilance

- Aucun point de vigilance automatique.
