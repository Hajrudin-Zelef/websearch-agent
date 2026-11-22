# sources/groups.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Groupes de sources + rotation aleatoire par groupe.
**Emplacement** : `sources/groups.py`

## API publique

- `def group_of(tool: str)`
- `def usable(tool: str)`
- `def members(group: str)`
- `def active_group()`
- `def pick(group: str)` — Tire une source du groupe (rotation sans repetition) ou None.
- `def peek(group: str)` — Prochain tirage sans consommer la rotation (None si sac vide).
- `def last_used(group: str)` — Dernier provider servi pour le groupe + horodatage.
- `def reset()`

## Dépendances

- `core.circuit_breaker`
- `core.secrets`
- `core.settings`
- `core.source_health`
- `sources`
- `sources.registry`
- `sources.router`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_admin_sources.py`
- `tests/test_corpus_dedup.py`
- `tests/test_groups.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
