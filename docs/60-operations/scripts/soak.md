# scripts/soak.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Charge légère : N requêtes sur des endpoints publics, latence et erreurs.
**Emplacement** : `scripts/soak.py`

## API publique

- `def percentile(values: list[float], p: float)`
- `def hit(url: str, timeout: float)`
- `def summarize(results: list[dict], elapsed: float)`
- `def run(base: str, paths: list[str], count: int, timeout: float)`
- `def main()`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_soak.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
