# ADR 0001 — Base immuable + overlay

**Statut** : accepte (2026-11-18).

## Contexte
Le corpus doit etre mis a jour par remplacement, sans perdre les corrections locales.

## Decision
Base `/corpus` en lecture seule ; ecritures dans `data/corpus-overlay` ; fusion a
l'indexation (`base`/`add`/`override`, tombstones).

## Consequences
- Les mises a jour de base ne detruisent pas les corrections.
- Deux couches a expliquer et a diagnostiquer (`base_sha`, `stale_override`).
- Toute suppression est reversible.
