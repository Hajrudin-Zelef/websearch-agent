# sources/clean.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Nettoyage commun des resultats de recherche (search, agent, deepsearch).
**Emplacement** : `sources/clean.py`

## API publique

- `def norm_url(url: str)`
- `def clean_text(text: str, limit: int=500, strip_urls: bool=False)` — Nettoie un texte court. `strip_urls` ne vaut que pour les extraits.
- `def relevance_terms(query: str)` — Termes significatifs normalises (sans accents, stopwords/mots news).
- `def text_matches_terms(text: str, terms: list[str])`
- `def filter_relevant_results(rows: list[dict], query: str)` — Ne garde que les resultats contenant tous les termes significatifs.
- `def clean_results(rows: list[dict], snippet_limit: int=500, content_limit: int=3000, drop_duplicates: bool=True)` — Nettoie title/snippet/content de chaque resultat (copie, l'entree n'est pas modifiee).
- `def clean_tool_result(result)` — Nettoie le retour d'un outil de recherche si c'est une liste de resultats ; sinon inchange.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_auth.py`
- `tests/test_collect_clean.py`
- `tests/test_corpus.py`
- `tests/test_corpus_verify.py`
- `tests/test_crosslingual.py`
- `tests/test_fr_labeling.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_provider_breaker.py`
- `tests/test_rate_limit.py`
- `tests/test_search_relevance.py`
- `tests/test_source_groups.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
