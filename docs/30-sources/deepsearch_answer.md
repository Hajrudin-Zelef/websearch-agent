# sources/deepsearch_answer.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Synthese /deepsearch : sources corpus + web, reponse citee via OpenCode.
**Emplacement** : `sources/deepsearch_answer.py`

## API publique

- `def build_sources(corpus_hits: list[dict], web_results: list[dict], limit: int=12)`
- `async def synthesize(question: str, sources: list[dict], model_id: str | None=None, client_id: str='anon', thread_key: str='deepsearch')`

## Dépendances

- `core`
- `core.opencode`
- `core.secrets`
- `sources`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_rag_contract.py`
- `tests/test_search_enrich.py`

## Points de vigilance

- 3 bloc(s) `except Exception` (chacun est journalise).
