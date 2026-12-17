# sources/collect_window.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fenetre horaire de collecte (par defaut nuit 22:00-08:00 Europe/Paris).
**Emplacement** : `sources/collect_window.py`

## API publique

- `def parse_hhmm(value: str)` — Convertit 'HH:MM' en minutes depuis minuit, ou leve ValueError.
- `def window_from_env()` — Lit COLLECT_WINDOW_START/END/TIMEZONE ; config invalide -> defauts.
- `def is_within_window(now: datetime | None=None, *, start: str | None=None, end: str | None=None, tz_name: str | None=None)` — Vrai si l'instant tombe dans la fenetre (debut inclus, fin exclue).
- `def window_status(now: datetime | None=None)` — Etat detaille de la fenetre courante (pour le resume des collecteurs).

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_window.py`

## Points de vigilance

- 3 bloc(s) `except Exception` (chacun est journalise).
