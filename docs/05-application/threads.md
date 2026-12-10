# threads.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Threads de conversation — SQLite pour persister l'historique.
**Emplacement** : `threads.py`

## API publique

- `def get_thread_summary(thread_id: str)`
- `def set_thread_summary(thread_id: str, summary: str)`
- `def get_thread_context_tokens(thread_id: str, max_tokens: int=16000, client_id: str='')` — Retourne (resume, messages) en respectant un budget de tokens.
- `def create_thread(first_question: str, client_id: str='')` — Cree un nouveau thread avec la premiere question. Retourne le thread_id.
- `def add_message(thread_id: str, role: str, content: str, metadata: dict | None=None)` — Ajoute un message a un thread existant. Retourne le message_id.
- `def get_thread(thread_id: str, client_id: str='')` — Retourne un thread avec tous ses messages. Filtre par client_id si fourni.
- `def list_threads(limit: int=50, client_id: str='')` — Liste les threads tries par derniere activite. Filtre par client_id si fourni.
- `def delete_thread(thread_id: str, client_id: str='')` — Supprime un thread et ses messages. Filtre par client_id si fourni. Retourne True si supprime.
- `def get_thread_context(thread_id: str, max_messages: int=10, client_id: str='')` — Retourne les derniers messages d'un thread pour le contexte LLM. Filtre par client_id si fourni.

## Dépendances

- `core.tokens`

## Données et effets de bord

- Acces a une base SQLite locale.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_admin_ia.py`
- `tests/test_backup_restore.py`
- `tests/test_client_plans.py`
- `tests/test_integration.py`
- `tests/test_memory_tokens.py`
- `tests/test_no_prints.py`
- `tests/test_observability_ui.py`
- `tests/test_routes.py`
- `tests/test_system_health.py`
- `tests/test_upgrade.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
