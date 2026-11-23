# ADR 0010 — Groupes de sources dérivés du registre

**Statut** : accepté (2026-11-23).

## Contexte

Le groupe `payant` était **vide** : `sources/groups.py` renvoyait `gratuit` par
défaut pour toute source absente de `BUILTIN`, sans consulter `SourceMeta.cost`.
Résultat : les 8 providers facturés (`brave`, `exa`, `langsearch`, `oxylabs`,
`parallel`, `querit`, `tavily`, `youcom`) étaient classés « Gratuit » dans
l'API et l'interface, et `active_group()` valait toujours `gratuit` — la règle
« payant prioritaire s'il a une source utilisable » ne s'appliquait jamais.

Par ailleurs, `SourceMeta.priority` n'avait **aucun consommateur** : les
priorités déclarées (95 pour Tavily, 65 pour Oxylabs) n'influençaient rien.

## Décision

1. **Dérivation** : `group_of(tool)` suit l'ordre override manuel > `BUILTIN` >
   `SourceMeta.cost`. Aucune liste de providers payants n'est maintenue à la
   main ; ajouter une source `cost="paid"` au registre suffit à la ranger dans
   `payant`.
2. **Rotation équitable** : un cycle sert chaque source utilisable exactement
   une fois (un appel par cycle). L'ordre du cycle est **pondéré par
   `priority`** (tirage sans remise d'Efraimidis-Spirakis) : les prioritaires
   passent en moyenne plus tôt, sans jamais être servis deux fois plus souvent.
   Ce compromis conserve la garantie historique « pas de répétition avant
   épuisement du pool » (`tests/test_groups.py`).
3. **Plafond global** : `sources.paid_daily_cap` (Paramètres, 0 = illimité,
   bornes 0–100 000). Atteint, les sources payantes deviennent inutilisables et
   `active_group()` retombe sur `gratuit` : le service continue, sans surcoût.
   Le compteur est la somme des quotas consommés (`sources/budget.py`).

## Conséquences

- Dès qu'une clé payante est valide, `/search` utilise le groupe `payant` par
  défaut (1 appel facturé par requête) ; `searxng`/`wikipedia` deviennent le
  secours. Pour rester gratuit, vider les clés ou poser `paid_daily_cap=1`.
- Le groupe payant peut être vidé sans redéploiement : désactiver les clés,
  ou passer chaque source en `gratuit` via `settings.source_groups`.
- Les tests n'utilisent plus les vraies clés du développeur : `conftest.py`
  vide les secrets connus, donc le groupe payant est vide en test (routage
  déterministe vers `gratuit`).

## Références

- `sources/groups.py`, `sources/budget.py`, `sources/registry.py`
- `tests/test_source_groups.py`, `tests/test_groups.py`
- `routes/admin.py` (`/admin/router` expose `paid_used` / `paid_cap`)
