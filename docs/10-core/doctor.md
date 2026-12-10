# core/doctor.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Diagnostic d'installation : vérifications lisibles, sans dépendance externe.
**Emplacement** : `core/doctor.py`

## API publique

- `class Check`
- `def check_python(minimum: tuple[int, int]=(3, 11))`
- `def check_env(path: Path)`
- `def check_private_file(path: Path, label: str)` — Fichier de configuration sensible : permissions attendues 600.
- `def security_warnings(root: Path)` — Avertissements de permissions à journaliser au démarrage.
- `def check_data_dir(path: Path)`
- `def check_disk(path: Path, min_free_mb: int=500)`
- `def check_sqlite(path: Path)`
- `def check_keys(env: dict)`
- `def check_searxng(url: str, timeout: float=2.0)`
- `def check_service(url: str, timeout: float=2.0)`
- `def read_env_file(path: Path)`
- `def run(root: Path, searxng_url: str | None=None, service_url: str | None=None)`
- `def report(checks: list[Check], as_json: bool=False)`
- `def exit_code(checks: list[Check])`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_doctor.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
