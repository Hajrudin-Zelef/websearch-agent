# Cycle d'une requete

## Chaine HTTP

```
client -> Nginx -> uvicorn -> ProxyHeaders -> GZip -> CORS
       -> RequestContextMiddleware (request_id)
       -> auth admin (si /admin) -> CSRF (mutations /admin)
       -> routeur FastAPI -> handler
```

`RequestContextMiddleware` pose un `request_id` (ou reprend `X-Request-ID`), l'ajoute
en en-tete de reponse et emet `http.request.end` (methode, route, statut, duree, client).

## Recherche et corpus

- `/search` : routage d'intention, appels paralleles aux sources (`source.call.end|error`),
  puis synthese LLM (`llm.call.end|error`).
- `/rag/search` : FTS5 + porte d'ancrage/ratio + rerank optionnel, reponse fail-open.
- `POST /admin/api/corpus/*` : ecriture dans l'overlay, mise a jour d'index par chunk,
  evenements `corpus.mutation.*`.

## Erreurs

Toute exception non geree traverse `install_exception_hooks` (FastAPI, asyncio,
`sys.excepthook`, `threading.excepthook`) et produit un evenement `*.exception`
avec pile, sans secret.
