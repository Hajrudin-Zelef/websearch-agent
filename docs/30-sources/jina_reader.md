# sources/jina_reader.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Jina Reader — lecture d'une page en markdown (r.jina.ai). Pas un moteur.
**Emplacement** : `sources/jina_reader.py`

## API publique

- `def jina_read(url: str, max_chars: int=3000, *, target_selector: str | None=None, return_format: str | None=None, timeout: float=15.0)`

## Dépendances

- `core.secrets`
- `core.ssrf`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_fetch.py`
- `tests/test_jina_reader.py`

## Points de vigilance

- Aucun point de vigilance automatique.
