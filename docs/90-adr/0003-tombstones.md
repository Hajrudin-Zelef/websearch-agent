# ADR 0003 — Suppression par tombstones

**Statut** : accepte (2026-11-18).

## Contexte
Le dedup et les suppressions manuelles doivent etre reversibles et ne jamais
modifier la base.

## Decision
Un marqueur dans `deletions.json` masque le chunk ; l'index l'exclut.

## Consequences
- Aucune perte de donnee ; restauration en un appel.
- Les tombstones doivent etre purges/verifies (orphelins signales).
