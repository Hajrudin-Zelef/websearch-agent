# agent.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Agent IA ultra-rapide avec function-calling via OpenRouter.
**Emplacement** : `agent.py`

## API publique

- `def run_agent(user_message: str, request_id: str='')` — Version synchrone — selection aleatoire + fallback rapide.
- `async def run_agent_async(user_message: str, thread_id: str=None, request_id: str='')` — Version async — fast path (1 appel LLM) + fallback agent complet (2 appels).

## Dépendances

- `core.cache`
- `core.logging_setup`
- `core.models`
- `core.monitoring`
- `core.parser`
- `core.prompts`
- `core.settings`
- `core.tools`
- `sources.router`
- `threads`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_health_selection.py`
- `tests/test_integration.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`
- `tests/test_no_prints.py`
- `tests/test_no_silent_errors.py`
- `tests/test_oauth.py`
- `tests/test_router.py`
- `tests/test_settings.py`
- `tests/test_sources_registry.py`
- `tests/test_ssrf.py`

## Points de vigilance

- 9 bloc(s) `except Exception` (chacun est journalise).
