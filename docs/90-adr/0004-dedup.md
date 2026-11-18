# ADR 0004 — Politique de dedup

**Statut** : accepte (2026-11-18), amende le 2026-11-18 (volet quasi-doublons).

## Contexte
965 chunks exactement dupliques ; les archives anciennes ne sont pas des doublons.
Apres revue, les quasi-doublons (pages scrapees proches, versions multiples) ont
ete juges suffisamment surs pour etre retires.

## Decision
- Exact (sha) : suppression automatique sur `token` explicite.
- Proche (simhash + Jaccard) : rapport, **revue**, puis application par
  **tombstones** (decision du 2026-11-18). Chaque retrait porte un motif
  (`quasi-doublon path_duplicate` ou `cross_collection`).
- Archives uniques conservees ; un exemplaire par groupe est garde.

## Consequences
- Exact : 965 fiches retirees (5,7 Mo), 0 groupe restant.
- Proche : **2 072 fiches retirees** apres revue (1 587 `path_duplicate`,
  485 `cross_collection`) ; 246 groupes / 307 fiches encore detectes.
- Toutes les suppressions sont des tombstones **reversibles** via l'historique.
- L'application par lot des quasi-doublons a ete faite hors de l'endpoint
  `dedup/apply` (qui ne couvre que l'exact) ; l'historique en garde la trace.
  Integrer ce mode au tooling reste un chantier.
