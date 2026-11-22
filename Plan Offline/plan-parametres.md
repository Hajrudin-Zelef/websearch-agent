# Refonte du module Paramètres — websearch-agent

Date : 2026-11-20
Commit : `e76a822` (branche `main`, poussé)
Périmètre : panneau `/admin` (dashboard `index.html`), pages Sources/Modèles,
API `/admin/*`, `/chat`, `/search`.

## Pourquoi

Le module Paramètres enregistrait des valeurs que personne ne lisait, et trois
bugs transverses faisaient échouer les sauvegardes sans explication. Environ la
moitié des contrôles étaient décoratifs ; `admin/app.html` était une maquette
statique (aucun JS chargé).

## Décisions prises (recommandations appliquées)

| Sujet | Décision |
|---|---|
| `app.html` | Supprimé/remplacé : redirection vers `/admin/index.html` |
| Email du compte | Champ retiré (aucun consommateur) |
| Streaming | Toggle retiré (le SSE existe côté API, mais sans UI dédiée) |
| RAG | Toggle retiré (aucun RAG dans ce service) |
| Modèle de chat | Choix libre dans le catalogue + budgets/timeouts exposés |
| Accès public | `ENVIRONMENT=production`, `PUBLIC_API_ANONYMOUS=false`, session admin acceptée |
| JWT | Secret persisté une fois, stable entre redémarrages |

## Lots exécutés

### Lot 0 — Socle

- **CSRF** : jeton HMAC dérivé de la session, stable et multi-usage
  (`routes/auth.py`). Fini les `403 CSRF token invalide` après un restart, une
  heure d'inactivité ou deux sauvegardes concurrentes.
- **`GET /admin/settings`** : ne renvoie plus `api_keys` (fuite de
  `OPENCODE_API_KEY`, `OPENROUTER_API_KEY`, `LINKEDIN_PASSWORD`, cookies…).
- **`POST /admin/settings`** : fusion **par clé** + schéma whitelist + types +
  bornes (`max_tokens`, timeouts, enums langue/thème/style/vitesse/log).
  Une section partielle ne détruit plus ses voisines.
- **Reset** : conserve `api_keys` et `security` (le bouton ne coupe plus le
  chat en supprimant la clé du modèle).
- **`data/.env`** : chargement générique au boot (prime sur le `.env` de
  déploiement) et application à chaud dans `_write_env` → mot de passe, 2FA et
  sources survivent au redémarrage.
- **`JWT_SECRET`** : généré et persisté au premier boot.

### Lot 1 — Général

`fullname`, `displayname`, `language`, `timezone` alimentent désormais
`## CONTEXTE UTILISATEUR` dans le prompt système
(`core/prompts.py:_user_context`) : nom de l'utilisateur, langue de réponse,
date du jour dans le fuseau configuré.

### Lot 2 — Apparence

`theme`, `font_size`, `wide_messages`, `animations` sont appliqués **au
chargement** du dashboard (`admin/js/init.js`), pas seulement en ouvrant
Paramètres. `no-animations` ajouté dans `styles.css`.

### Lot 3 — IA

- `ai.name` est injecté (« Ton nom est … ») : l'assistant se présente avec le
  nom configuré.
- Doublons `ai.system_prompt` / `ai.refusal_markers` supprimés (migration vers
  `agent.*`, seule section lue).
- Libellés de vitesse corrigés (1/2/3 modèles, plus de faux « 3/6/10 s max »).

### Lot 4 — Modèles

`GET /admin/models` renvoie le modèle courant, le catalogue OpenCode (prix,
raisonneur, outils) et les budgets réels. `POST /admin/models` valide le modèle
et borne les réglages (`max_tokens_tool_selection`, `max_tokens_synthesis`,
`reasoning_headroom`, `tool_timeout`, `synthesis_timeout`).
La page Modèles ne fait plus un simple toast.

### Lot 5 — Compte / Sécurité

- Mot de passe : hash écrit dans `data/.env` **et rechargé au boot** → survit
  au redémarrage.
- 2FA : état dérivé de `ADMIN_TOTP_SECRET` (source de vérité), secret et URI
  `otpauth` affichés ; un secret actif n'est plus régénéré.
- Email retiré.

### Lot 6 — Plugins / Sources

- Une seule vérité : `plugins.disabled_sources` (settings) **et**
  `DISABLED_SOURCES` (env runtime) sont synchronisés et unis à la lecture.
- Appliqué à chaud dans `sources.router._disabled_source_names`.
- Le prompt liste les outils coupés (« OUTILS DESACTIVES — ne les appelle
  pas »).
- Les deux UIs (Paramètres → Plugins et page Sources) écrivent la même chose.

### Lot 7 — Développeur

- `log_level` réappliqué au boot (`server.py`).
- `streaming` et `rag` retirés de l'API et de l'UI.

### Lot 8 — Tests / docs

- `tests/test_settings_contract.py` (11 tests) : CSRF, absence de secrets,
  fusion partielle, validation, reset non destructif, sources, prompt.
- `tests/test_csrf.py` réécrit pour le jeton stable.
- `docs/80-api/openapi.json` + `endpoints.md` régénérés.

## Vérifications live (103)

```
GET /admin/settings        → 200, api_keys absent
POST /admin/settings       → 200, ai.response_style conservé (fusion)
GET /admin/models          → current=deepseek-v4.1-flash, 24 modèles, budgets
POST /admin/models         → 200
deux POST même jeton CSRF  → 200 / 200
sources wikipedia on/off   → _is_tool_disabled suit immédiatement
POST /chat (cookie admin)  → 200, réponse non vide
prompt                     → "Ton nom est Neva. | Tu parles a Sam | Date du jour…"
                              (nom de test, remis ensuite a "WebSearch Agent")
/chat anonyme              → 401 en 3 ms
/search anonyme            → 401
```

Tests locaux (copie de staging) : 488 passés, 14 échecs hérités (argon2/logs),
aucune régression.

### Lot 9 — Finitions

- **chat.html** charge `admin/js/appearance.js` : thème (palette `--chat-*`
  complète, pas seulement le fond), taille, largeur et animations appliqués dès
  l'ouverture ; l'en-tête affiche le modèle de chat configuré (plus
  « OpenRouter » codé en dur). Le dashboard charge le même fichier et
  `settings.js` lui délègue `applyAppearance` (source unique).
- **Dernier modèle servi** : `GET /admin/models` lit la dernière entrée
  `llm.call.end` du journal JSONL (`last_served`), fiable après redémarrage ;
  la page Modèles l'affiche avec l'ancienneté.
- **Tests** : `conftest.py` force `ENVIRONMENT=development` (les tests ne
  subissent plus la production locale) + test explicite du 401 en production.

## Limites / suite

- `POST /admin/account/email` existe encore côté API alors que le champ UI a
  disparu (inoffensif).
- Si un client externe appelait `/chat` sans clé, il faut désormais une clé
  API ou `PUBLIC_API_ANONYMOUS=true`.
- `admin/app.html`, `test-pwa.html`, `diag-pwa.html` restent servis sans auth
  (pages statiques sans secret).

