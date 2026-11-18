# Configuration

> Document généré par `scripts/gen_config_docs.py`. Ne pas éditer à la main.

## Variables applicatives (`.env.example`)

| Variable | Valeur par defaut | Description |
|---|---|---|
| `PROVIDER` | `deepseek` | Provider: "deepseek" ou "openrouter" |
| `DEEPSEEK_API_KEY` | `sk-your-deepseek-key-here` | Clé API DeepSeek (utilisée si PROVIDER=deepseek) |
| `OPENROUTER_API_KEY` | `sk-or-v1-your-openrouter-key-here` | Clé API OpenRouter (utilisée si PROVIDER=openrouter) |
| `GITHUB_TOKEN` | `ghp_your-github-token-here` | Token GitHub (optionnel mais recommandé : 5000 req/h au lieu de 60) |
| `PERPLEXITY_API_KEY` | `your-perplexity-key-here` | Clé API Perplexity (optionnelle — pour l'outil perplexity_search) |
| `TAVILY_API_KEY` | `your-tavily-key-here` | Clé API Tavily (optionnelle — pour l'outil tavily_search) |
| `BRAVE_API_KEY` | `your-brave-key-here` | Clé API Brave Search (optionnelle — pour l'outil brave_search) |
| `SEARXNG_URL` | `https://search.inetol.net` | URL SearXNG (optionnelle — pour l'outil searxng_search, defaut: https://search.inetol.net) |
| `SEARXNG_API_KEY` | `` | Clé API SearXNG (optionnelle — instance privee uniquement) |
| `FIRECRAWL_API_KEY` | `your-firecrawl-key-here` | Clé API Firecrawl (optionnelle — pour l'outil firecrawl_search) |
| `SGAI_API_KEY` | `your-scrapegraph-key-here` | Clé API ScrapeGraph AI (optionnelle — pour l'outil just_scrape_search) |
| `ADMIN_USER` | `admin` | --- Admin --- Login admin (défaut: admin) |

## Variables injectees par compose

| Variable | Valeur par defaut | Description |
|---|---|---|
| `CORPUS_DIR` | `` | Definie dans `docker-compose.override.yml`. |
| `CORPUS_INDEX_PATH` | `` | Definie dans `docker-compose.override.yml`. |
| `CORPUS_OVERLAY_DIR` | `` | Definie dans `docker-compose.yml`. |
| `PROVIDER` | `` | Definie dans `docker-compose.yml`. |
| `RAG_MIN_RATIO` | `` | Definie dans `docker-compose.override.yml`. |
| `SEARXNG_BASE_URL` | `` | Definie dans `docker-compose.yml`. |
| `SEARXNG_URL` | `` | Definie dans `docker-compose.yml`. |

## Regles

- Aucun secret ne doit etre commite : `.env` est ignore par git.
- Les valeurs sensibles sont redigees dans les logs (`core/logging_setup.py`).
- Toute nouvelle variable doit etre ajoutee a `.env.example` puis ce document regenere.
