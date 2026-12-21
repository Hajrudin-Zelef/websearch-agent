# agent.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Agent IA ultra-rapide avec function-calling via OpenRouter.
**Emplacement** : `agent.py`

## API publique

- `def run_agent(user_message: str, request_id: str='')` — Version synchrone — selection aleatoire + fallback rapide.
- `async def run_agent_async(user_message: str, thread_id: str=None, request_id: str='', model_override: str | None=None, session: str | None=None)` — Version async — fast path (1 appel LLM) + fallback agent complet (2 appels).
- `async def run_agent_stream(user_message: str, thread_id: str | None=None, request_id: str='', model_override: str | None=None, session: str | None=None)` — Genere la reponse en flux : events `meta`, `delta`, `done`, `error`.

## Dépendances

- `core`
- `core.cache`
- `core.logging_setup`
- `core.models`
- `core.monitoring`
- `core.opencode`
- `core.parser`
- `core.prompts`
- `core.settings`
- `core.tools`
- `sources`
- `sources.clean`
- `sources.router`
- `threads`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_chat_stream.py`
- `tests/test_collector.py`
- `tests/test_corpus.py`
- `tests/test_corpus_tool.py`
- `tests/test_empty_completion.py`
- `tests/test_feedback_contract.py`
- `tests/test_fr_labeling.py`
- `tests/test_integration.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`
- `tests/test_no_prints.py`
- `tests/test_no_silent_errors.py`
- `tests/test_oauth.py`
- `tests/test_plans_concurrency.py`
- `tests/test_provider_breaker.py`
- `tests/test_rag_contract.py`
- `tests/test_release_hygiene.py`
- `tests/test_settings.py`
- `tests/test_settings_contract.py`

## Points de vigilance

- 13 bloc(s) `except Exception` (chacun est journalise).
