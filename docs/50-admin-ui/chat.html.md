# admin/chat.html

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/chat.html`

## API publique

- `appendMessage()`
- `autoResize()`
- `closeChatSidebar()`
- `copyMessage()`
- `deleteThread()`
- `handleKey()`
- `loadThreads()`
- `newThread()`
- `openThread()`
- `regenerateMessage()`
- `removeTyping()`
- `scrollToBottom()`
- `send()`
- `showTyping()`
- `toggleChatSidebar()`
- `useSuggestion()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#btn-send`
- Element DOM `#chat`
- Element DOM `#chat-inner`
- Element DOM `#chat-mobile-header`
- Element DOM `#chat-sidebar-backdrop`
- Element DOM `#chat-status`
- Element DOM `#chat-title`
- Element DOM `#input`
- Element DOM `#thread-list`
- Element DOM `#welcome`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_activity.py`
- `tests/test_admin_ia.py`
- `tests/test_chat_stream.py`
- `tests/test_completion_budget.py`
- `tests/test_corpus.py`
- `tests/test_corpus_tool.py`
- `tests/test_empty_completion.py`
- `tests/test_events.py`
- `tests/test_feedback.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`
- `tests/test_oauth.py`
- `tests/test_routes.py`
- `tests/test_secrets_resilience.py`
- `tests/test_settings_contract.py`
- `tests/test_settings_resilience.py`

## Points de vigilance

- Aucun point de vigilance automatique.
