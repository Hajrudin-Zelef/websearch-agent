# Politique d'erreurs

## Regle

Un bloc `except` doit **journaliser** ou **relancer**. Le test
`tests/test_no_silent_errors.py` echoue sinon.

- `debug` : valeur optionnelle ignoree (parse, conversion, fichier absent).
- `warning` : fail-open attendu (source indisponible, fallback).
- `error` : inattendu, avec pile (`exc_info=True`).
- `# silent-ok: <raison>` : exception benigne documentee (rare).

## Hooks globaux

`core/logging_setup.install_exception_hooks` couvre FastAPI, asyncio,
`sys.excepthook` et `threading.excepthook`.

## Fail-open

Les sources, le corpus et le rerank renvoient un resultat vide en cas d'erreur ;
l'incident est trace (`source.call.error`, `corpus.index.error`, etc.) sans
interrompre la reponse.

## Verification

```bash
pytest tests/test_no_silent_errors.py tests/test_no_prints.py -q
```
