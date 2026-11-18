# ADR 0002 — Historique natif plutot que git seul

**Statut** : accepte (2026-11-18).

## Contexte
`git` etait absent de l'image `python:3.13-slim` ; l'historique ne fonctionnait que
sur l'hote.

## Decision
Journal + snapshots natifs (`_overlay/history/`) comme source de verite ; git
best-effort en complement (installe depuis dans l'image).

## Consequences
- Rollback disponible partout, sans dependance externe.
- Double mecanisme a documenter ; l'historique natif prime.
