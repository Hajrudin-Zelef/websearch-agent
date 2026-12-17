# core/ssrf.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Protection SSRF centralisee.
**Emplacement** : `core/ssrf.py`

## API publique

- `def is_safe_ip(ip_str: str)` — Verifie qu'une IP n'appartient a aucune plage privee/reservee.
- `def is_safe_url(url: str)` — Verifie qu'une URL a un schema autorise.
- `def validate_url_for_fetch(url: str)` — Validation complete d'une URL avant fetch.
- `def resolve_and_validate(url: str)` — Resolution DNS + validation IP pour une URL.
- `class PinnedResolver` — Resolver aiohttp qui retourne des IPs pre-validées (pas de re-resolution).

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_collect_fetch.py`
- `tests/test_ssrf.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
