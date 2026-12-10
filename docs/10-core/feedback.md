# core/feedback.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Journal de feedback qualité : votes 👍/👎 sur les réponses.
**Emplacement** : `core/feedback.py`

## API publique

- `def configure(path: str | Path)` — Bascule le journal sur un autre fichier (tests, déploiement).
- `def record_vote(*, request_id: str, message_id: str='', rating: str, reason: str='', comment: str='', client_id: str='', route: str='', model: str='', sources=None)` — Enregistre un vote. Un seul vote par appel (request_id/message_id).
- `def resolve(item_id: str, status: str, note: str='')` — Marque un vote comme corrigé ou ignoré (ligne ajoutée, jamais réécrite).
- `def list_items(rng: str='7d', rating: str='')`
- `def summary(rng: str='7d')`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_backup_restore.py`
- `tests/test_corpus_ui.py`
- `tests/test_feedback.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`

## Points de vigilance

- Aucun point de vigilance automatique.
