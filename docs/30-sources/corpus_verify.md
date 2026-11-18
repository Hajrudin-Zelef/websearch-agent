# sources/corpus_verify.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Verification / qualite du corpus.
**Emplacement** : `sources/corpus_verify.py`

## API publique

- `def verify(fix: bool=False)` — Rapport de qualite du corpus. Fail-open : jamais d'exception remontee.

## Dépendances

- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_corpus_verify.py`

## Points de vigilance

- 7 bloc(s) `except Exception` (chacun est journalise).
