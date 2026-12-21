# WebSearch Agent

Agent IA de recherche web ultra-rapide avec function-calling. Routage intelligent par intention, 14 sources de données, authentification OAuth2/JWT avec scopes, rate limiting par client, RAG documentaire FTS5, étiquettes FR et panneau d'administration complet avec 2FA.

## Fonctionnalités principales

- **Recherche multi-sources** : 14 sources, routage par intention, groupes payant/gratuit et rotation équitable.
- **Agent conversationnel** : `/chat` JSON et SSE, outils, synthèse citée, threads persistants, feedback qualité.
- **Corpus RAG** : index SQLite FTS5 schéma v4, champ `labels_fr`, overlay add/override/tombstone, dédoublonnage global, préchauffage FTS au démarrage.
- **Étiquettes FR** : génération `fr-labels-v2` (Muse/OpenCode), stockage JSONL persistant et étiquetage automatique post-import.
- **Deepsearch** : recherche approfondie corpus + web avec budget et citations.
- **Collecte & livraisons** : collecte nocturne URLs/RSS, import automatique des livraisons Muse (manifest ou archive `.tar`), timers systemd.
- **API multi-tenant & administration** : clés API, OAuth2 JWT, scopes, plans, concurrence, rate limiting, 2FA, journal d'appels, métriques et alertes.

## Démarrage rapide

### Docker (recommandé)

```bash
git clone https://github.com/Hajrudin-Zelef/websearch_agent.git
cd websearch_agent
cp .env.example .env
nano .env  # Configurer les clés API
docker compose up -d
```

### Manuel

```bash
git clone https://github.com/Hajrudin-Zelef/websearch_agent.git
cd websearch_agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.lock.txt
cp .env.example .env
nano .env
uvicorn server:app --host 127.0.0.1 --port 4500 --loop uvloop --http httptools
```

### Installation automatique

```bash
chmod +x install.sh && ./install.sh
```

## Documentation

Index complet : [docs-users/README.md](docs-users/README.md).

| Document | Contenu |
|----------|---------|
| [docs-users/README.md](docs-users/README.md) | Présentation et index |
| [docs-users/ARCHITECTURE.md](docs-users/ARCHITECTURE.md) | Architecture technique |
| [docs-users/INSTALL.md](docs-users/INSTALL.md) | Guide d'installation |
| [docs-users/DEPLOYMENT.md](docs-users/DEPLOYMENT.md) | Déploiement et maintenance |
| [docs-users/CONFIGURATION.md](docs-users/CONFIGURATION.md) | Configuration |
| [docs-users/SECURITY.md](docs-users/SECURITY.md) | Sécurité |
| [docs-users/API.md](docs-users/API.md) | Guide d'intégration API |
| [docs-users/OAUTH.md](docs-users/OAUTH.md) | Authentification OAuth2 |
| [docs-users/SEARCH_SOURCES.md](docs-users/SEARCH_SOURCES.md) | Sources et routage |
| [docs-users/CORPUS.md](docs-users/CORPUS.md) | Corpus et RAG |
| [docs-users/RAG_API.md](docs-users/RAG_API.md) | API RAG (`/rag/search`) |
| [docs-users/CORPUS_ADMIN.md](docs-users/CORPUS_ADMIN.md) | Administration du corpus |
| [docs-users/DEEPSEARCH.md](docs-users/DEEPSEARCH.md) | Deepsearch |
| [docs-users/ADMIN_UI.md](docs-users/ADMIN_UI.md) | Interface d'administration |
| [docs-users/SCRIPTS.md](docs-users/SCRIPTS.md) | Scripts d'exploitation et collecte |
| [docs-users/TESTING.md](docs-users/TESTING.md) | Tests et garanties |
| [docs-users/TROUBLESHOOT.md](docs-users/TROUBLESHOOT.md) | Guide de dépannage |
| [CHANGELOG.md](CHANGELOG.md) | Évolutions notables |

## Endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/chat` | Recherche conversationnelle (JSON ou SSE) |
| GET | `/search` | Recherche web structurée |
| POST | `/rag/search` | Recherche dans le corpus local |
| GET | `/rag/status` | État de l'index RAG |
| POST | `/deepsearch` | Recherche approfondie corpus + web |
| GET/DELETE | `/threads`, `/threads/{id}` | Gestion des conversations |
| POST | `/feedback` | Vote qualité avec `request_id` |
| GET | `/health` | Health check |
| GET | `/admin` | Panneau d'administration |

## Nouveautés récentes

Voir [CHANGELOG.md](CHANGELOG.md) et [docs-users/SCRIPTS.md](docs-users/SCRIPTS.md) pour le détail des scripts d'exploitation. Les évolutions du 21/12/2026 couvrent les étiquettes FR et leur automatisation, l'import des livraisons Muse, le préchauffage FTS du corpus et la désactivation par configuration de la traduction crosslingue.

## Commandes utiles

```bash
# Health check
curl http://localhost:4500/health

# Recherche
curl -X POST http://localhost:4500/chat -H "Content-Type: application/json" -d '{"message":"test"}'

# Docker
docker compose up -d
docker compose logs -f
docker compose down

# Backup/Restore
./backup.sh /tmp/backup
./restore.sh /tmp/backup.tar.gz
```

## License

Privé — Usage interne uniquement.
