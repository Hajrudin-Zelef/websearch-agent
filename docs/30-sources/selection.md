# sources/selection.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Politique de selection des sources.
**Emplacement** : `sources/selection.py`

## API publique

- `def select(tools: Iterable[str], level: int, max_n: int, *, key_ok: Callable[[str], bool], disabled: Callable[[str], bool], circuit_open: Callable[[str], bool], health: Callable[[str], str], budget_left: Callable[[str], bool], slow: Callable[[str], bool], paid: Callable[[str], bool] | None=None, max_paid: int | None=MAX_PAID_PER_QUERY)`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_health_selection.py`
- `tests/test_router.py`
- `tests/test_settings.py`
- `tests/test_settings_contract.py`

## Points de vigilance

- Aucun point de vigilance automatique.
