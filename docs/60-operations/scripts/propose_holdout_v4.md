# scripts/propose_holdout_v4.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Propose les fiches EN candidates du holdout v4 (45 positives + 15 negatives).
**Emplacement** : `scripts/propose_holdout_v4.py`

## API publique

- `def clean_excerpt(body: str, limit: int=EXCERPT_CHARS)` — Corps nettoye (Markdown retire, espaces normalises), tronque a `limit`.
- `def language_scores(title: str, body: str)` — Comptages de mots-outils EN/FR sur le titre et le debut du corps.
- `def is_english(title: str, body: str)`
- `def load_used_paths(path: Path)` — Chemins deja utilises par les golden v1/v2/v3 (un par ligne).
- `def load_candidate_paths(path: Path)` — Chemins des candidates deja tirees, a exclure d'un retirage.
- `def propose_candidates(db_path: Path, *, used_paths: set[str], positives: int=45, negatives: int=15, seed: int=DEFAULT_SEED)` — Selectionne les candidates depuis une copie .backup ouverte en lecture seule.
- `def main(argv: list[str] | None=None)`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_propose_holdout_v4.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
