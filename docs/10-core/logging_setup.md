# core/logging_setup.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Socle de journalisation — JSONL structuré, request_id, redaction, rotation.
**Emplacement** : `core/logging_setup.py`

## API publique

- `def redact_text(value: str)`
- `def redact_value(key: str, value: Any)`
- `class JsonFormatter`
- `class TextFormatter`
- `class RequestIdFilter`
- `def log_event(logger: logging.Logger, event: str, level: int=logging.INFO, msg: str='', **fields: Any)`
- `def purge_old_logs(log_dir: Path | str | None=None, days: int | None=None)`
- `def configure_logging(log_dir: Path | str | None=None, level: str | int | None=None, module_levels: dict[str, str] | None=None, json_mode: bool | None=None, console: bool | None=None, force: bool=True)` — Configure les flux de logs et retourne les chemins ecrits.
- `def install_exception_hooks(app: Any)` — Toute erreur non gérée finit en log `error` avec stack.
- `class RequestContextMiddleware` — Middleware ASGI minimal : request_id, acces structure, header de reponse.

## Dépendances

- `core`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- `asyncio.exception`
- `exception.suppressed`
- `http.request.end`
- `http.request.error`
- `process.exception`
- `thread.exception`

## Tests associés

- `tests/test_feedback_contract.py`
- `tests/test_logging.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`
- `tests/test_version.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
