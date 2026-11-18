# ADR 0006 — Limites memoire du conteneur

**Statut** : accepte (2026-11-18).

## Contexte
Le conteneur etait limite a 512 Mo ; la reconstruction de l'index (286 Mo) pouvait
declencher un OOM.

## Decision
`memory: 1G` et reservation `256M` dans `docker-compose.yml`.

## Consequences
- Marge pour la reconstruction et les pics.
- Surveiller `docker stats` ; ajuster si le corpus double.
