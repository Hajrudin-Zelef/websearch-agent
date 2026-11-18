# ADR 0004 — Politique de dedup

**Statut** : accepte (2026-11-18).

## Contexte
965 chunks exactement dupliques ; les archives anciennes ne sont pas des doublons.

## Decision
- Exact (sha) : suppression automatique sur token explicite.
- Proche (simhash+Jaccard) : rapport seulement, revue manuelle.
- Archives uniques conservees.

## Consequences
- Gain de 5,7 Mo et d'index sans perte d'information.
- Les quasi-doublons restent un chantier manuel.
