# ADR 0009 — Journal d'appels : métadonnées uniquement

**Statut** : accepté (2026-11-22).

## Contexte

Le journal `data/api_calls.db` alimente l'onglet Activité et les alertes. Il ne
doit jamais devenir une copie des conversations : les questions, prompts,
réponses et pièces jointes sont des données sensibles dont la durée de vie et la
finalité diffèrent de celles des métriques.

## Décision

1. **Aucun contenu.** Le schéma n'a aucune colonne `prompt`, `response`,
   `content`, `message`, `question`, `body`, `answer` ou `query`. Les entrées LLM
   stockées dans `extra.llm` sont limitées à `kind`, `model`, `provider`,
   `duration_ms`, `prompt_tokens`, `completion_tokens`, `cost_usd`, `error`.
2. **IP anonymisées par défaut** (`privacy.anonymize_ip = true`) : IPv4 →
   dernier octet à `0`, IPv6 → `/48`, entrée non-IP → chaîne vide. La chaîne
   `x-forwarded-for` est masquée de la même façon.
3. **Empreintes autorisées.** Un hash non réversible (ex. `q_hash` du
   deepsearch, 16 caractères hex) est une métadonnée acceptable pour corréler
   des requêtes identiques ; il ne permet pas de reconstituer le texte.
4. **Rétention pilotée par les réglages** (`privacy.retention_days`, défaut
   30 j) ; purge au démarrage et au plus une fois par heure.
5. **Application** : tests `tests/test_activity.py` — allowlist du schéma,
   sentinelle jamais retrouvée dans les colonnes texte, allowlist des entrées
   LLM.

## Conséquences

- L'alerte `ip_max_5min` et le groupe `ip` portent sur des **/24**, pas des
  adresses individuelles : le seuil doit en tenir compte.
- Les logs détaillés (`logs`, `explore`, `export`) restent limités par la
  rétention brute ; les agrégats horaires ne permettent pas de reconstituer une
  requête.
- Un contenu ne peut être obtenu qu'en le redemandant au modèle, jamais depuis
  le journal.
