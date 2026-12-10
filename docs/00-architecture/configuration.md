# Configuration

> Document généré par `scripts/gen_config_docs.py`. Ne pas éditer à la main.

## Variables applicatives (`.env.example`)

| Variable | Valeur par defaut | Description |
|---|---|---|
| `PROVIDER` | `deepseek` | Provider: "deepseek" ou "openrouter" |
| `DEEPSEEK_API_KEY` | `sk-your-deepseek-key-here` | Clé API DeepSeek (utilisée si PROVIDER=deepseek) |
| `OPENROUTER_API_KEY` | `sk-or-v1-your-openrouter-key-here` | Clé API OpenRouter (utilisée si PROVIDER=openrouter) |
| `GITHUB_TOKEN` | `ghp_your-github-token-here` | Token GitHub (optionnel mais recommandé : 5000 req/h au lieu de 60) |
| `TAVILY_API_KEY` | `your-tavily-key-here` | Clé API Tavily (optionnelle — pour l'outil tavily_search) |
| `BRAVE_API_KEY` | `your-brave-key-here` | Clé API Brave Search (optionnelle — pour l'outil brave_search) |
| `SEARXNG_URL` | `https://search.inetol.net` | URL SearXNG (optionnelle — pour l'outil searxng_search, defaut: https://search.inetol.net) |
| `SEARXNG_API_KEY` | `` | Clé API SearXNG (optionnelle — instance privee uniquement) |
| `ADMIN_USER` | `admin` | --- Admin --- Login admin (défaut: admin) |
| `YOUCOM_API_KEY` | `` | Mot de passe admin (legacy, sera automatiquement migré vers ADMIN_PASSWORD_HASH) ADMIN_PASSWORD=your-strong-password Hash du mot de passe admin (Argon2id, généré automatiquement lors de la première migration) ADMIN_PASSWORD_HASH=$argon2id$... Secret TOTP pour 2FA (optionnel mais recommandé en production) ADMIN_TOTP_SECRET=your-totp-secret Cookie de session admin Secure (défaut : true en production). Mettre false pour un accès HTTP direct sans TLS (réseau local uniquement). ADMIN_COOKIE_SECURE=true |
| `YOUCOM_API_KEY_2` | `` | Variable d'environnement. |
| `YOUCOM_API_KEY_3` | `` | Variable d'environnement. |
| `TAVILY_API_KEY_2` | `` | Variable d'environnement. |
| `PARALLEL_API_KEY` | `` | Variable d'environnement. |
| `OXYLABS_API_KEY` | `` | Variable d'environnement. |

## Variables injectees par compose

| Variable | Valeur par defaut | Description |
|---|---|---|
| `CORPUS_DIR` | `` | Definie dans `docker-compose.override.yml`. |
| `CORPUS_INDEX_PATH` | `` | Definie dans `docker-compose.override.yml`. |
| `CORPUS_OVERLAY_DIR` | `` | Definie dans `docker-compose.yml`. |
| `PROVIDER` | `` | Definie dans `docker-compose.yml`. |
| `RAG_CROSSLINGUAL` | `` | Definie dans `docker-compose.override.yml`. |
| `RAG_MIN_RATIO` | `` | Definie dans `docker-compose.override.yml`. |
| `SEARXNG_BASE_URL` | `` | Definie dans `docker-compose.yml`. |
| `SEARXNG_URL` | `` | Definie dans `docker-compose.yml`. |

## Regles

- Aucun secret ne doit etre commite : `.env` est ignore par git.
- Les valeurs sensibles sont redigees dans les logs (`core/logging_setup.py`).
- Toute nouvelle variable doit etre ajoutee a `.env.example` puis ce document regenere.
