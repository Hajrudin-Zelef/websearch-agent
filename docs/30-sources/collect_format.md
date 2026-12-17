# sources/collect_format.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Formatage des chunks collectes : frontmatter enrichi, validation, dedup.
**Emplacement** : `sources/collect_format.py`

## API publique

- `def html_to_text(raw: str)` — Convertit du HTML (flux RSS) en texte lisible, paragraphes conserves.
- `def slugify(text: str, max_len: int=80)` — Slug ASCII stable (minuscules, tirets), jamais vide.
- `def canonical_url(url: str)` — Cle canonique d'URL : sans schema/www/port defaut/fragment/tracking.
- `def content_hash(text: str)` — SHA-256 du contenu normalise (espaces collapses).
- `def derive_keywords(title: str, content: str, limit: int=8)` — Mots-cles simples (frequence, accents retires), toujours au moins un.
- `def build_chunk_markdown(*, collection: str, title: str, content: str, source_url: str, channel: str, fetched_at: str | None=None, domain: str='', section: str='', keywords: list[str] | None=None)` — Genere un chunk Markdown complet (frontmatter + corps) au format corpus.
- `def validate_chunk_markdown(text: str)` — Valide un chunk avant import. Retourne (ok, raison).
- `def is_near_duplicate(left_title: str, left_content: str, right_title: str, right_content: str, threshold: float=NEAR_DUP_THRESHOLD)` — Quasi-doublon : Jaccard des tokens titre + 400 premiers caracteres.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_dedup.py`
- `tests/test_collect_format.py`
- `tests/test_collector.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
