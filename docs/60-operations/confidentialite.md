# Confidentialité du journal d'appels

Le journal (`data/api_calls.db`) alimente Activité, les alertes et le budget. Il
ne contient **jamais** de prompt ni de réponse (voir ADR 0009) : seulement des
métadonnées (route, durée, statut, modèle, tokens, coût, outils, titres/URLs de
sources tronqués).

## Réglages (Paramètres → Données)

| Réglage | Effet | Défaut |
|---|---|---|
| Anonymiser les IP | IPv4 → dernier octet `0` ; IPv6 → préfixe `/48` ; `x-forwarded-for` masqué de la même façon | **activé** |
| Rétention (jours) | supprime `api_calls` et `api_spans` plus anciens | 30 |

- Les valeurs sont validées par `POST /admin/settings` (section `privacy`) :
  `anonymize_ip` booléen, `retention_days` borné à **1–365**.
- La purge s'exécute au démarrage, au plus une fois par heure à l'écriture, et
  après une modification des réglages.

## Lignes antérieures

Au premier démarrage après activation, `maybe_backfill()` anonymise une seule
fois les lignes existantes (marqueur `api_meta.privacy_backfill`). Le bouton
**Anonymiser les IP existantes** relance l'opération manuellement
(`POST /admin/api/activity/anonymize-ips`, idempotent, retourne le nombre de
lignes modifiées).

## Conséquences à connaître

- `ip_max_5min` et le groupe `ip` de l'onglet Explorer portent sur des **/24** :
  augmenter le seuil si plusieurs clients partagent un réseau.
- Un hash de question (`deepsearch`) reste stocké : il sert à corréler des
  requêtes identiques et n'est pas réversible.
- Les erreurs journalisées contiennent le type d'exception, jamais le texte
  utilisateur.
- Au-delà du seuil d'agrégation (> 1 M de lignes), `overview` et `budget`
  peuvent lire `api_hourly` ; la réponse porte alors `approx: true` et
  `truncated_fields` (pas de top/modèles/erreurs détaillées).

## Vérification

```bash
pytest tests/test_activity.py -v
```

Les tests couvrent : isolation par `API_CALLS_DB`, masquage IPv4/IPv6/invalide,
backfill unique, rétention, purge, absence de contenu (sentinelle) et agrégation
horaire.
