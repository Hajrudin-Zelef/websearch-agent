# sources/fr_labeling.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Etiquettes FR pour fiches EN : prompt, selection, generation, validation.
**Emplacement** : `sources/fr_labeling.py`

## API publique

- `def repair_mojibake(text: str)` — Repare le mojibake pour le texte envoye a l'IA (jamais l'index).
- `def clean_body(body: str, max_chars: int=MAX_BODY_CHARS)` — Corps nettoye pour le prompt : sans frontmatter, code ni tableaux.
- `def build_prompt(title: str, body: str)` — Prompt versionne, temperature 0, entree titre + corps nettoye.
- `def language_hits(text: str)` — (hits EN, hits FR) sur mots-outils, accents replies.
- `def is_english_text(body: str)` — Langue du TEXTE de la fiche (pas du titre ni de la langue d'origine).
- `def load_holdout_exclusions(holdout_path: Path)` — expected_paths + acceptable_paths du holdout v4 fige : a ne pas etiqueter.
- `def select_candidates(rows: list[dict[str, Any]], excluded_paths: set[str], *, exclude_holdout: bool=True)` — Fiches a etiqueter : texte EN.
- `def validate_label(label: Any, title: str)` — Erreurs de validation (liste vide = etiquette acceptee).
- `def generate_label(client: Callable[[dict[str, Any]], str], fiche: dict[str, Any], *, model: str)` — Genere et valide une etiquette via le client injecte (aucun reseau ici).

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_fr_labeling.py`
- `tests/test_run_fr_labels.py`

## Points de vigilance

- Aucun point de vigilance automatique.
