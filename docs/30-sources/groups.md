# sources/groups.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Groupes de sources + rotation ponderee par groupe.
**Emplacement** : `sources/groups.py`

## API publique

- `def group_of(tool: str)` — Groupe d'une source : override > BUILTIN > cout du registre.
- `def weight(tool: str)` — Nombre de tickets d'une source dans le sac (proportionnel a priority).
- `def usable(tool: str)`
- `def members(group: str)`
- `def active_group()`
- `def pick(group: str)` — Tire une source du groupe : cycle equitable, ordre pondere par `priority`.
- `def peek(group: str)` — Prochain tirage sans consommer la rotation.
- `def last_used(group: str)` — Dernier provider servi pour le groupe + horodatage.
- `def reset(seed: int | None=None)` — Vide l'etat de rotation (et fixe la graine pour des tests deterministes).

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
- `tests/test_corpus.py`
- `tests/test_corpus_dedup.py`
- `tests/test_groups.py`
- `tests/test_rag_eval.py`
- `tests/test_settings_modal.py`
- `tests/test_source_groups.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
