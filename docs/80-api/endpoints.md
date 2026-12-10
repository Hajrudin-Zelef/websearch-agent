# Endpoints HTTP

> Document généré par `scripts/gen_api_docs.py`. Ne pas éditer à la main.

118 operations.

| Methode | Chemin | Resume | Tags |
|---|---|---|---|
| GET | `/` | Root |  |
| GET | `/admin` | Admin Ui | Admin |
| GET | `/admin/` | Admin Root |  |
| GET | `/admin/account` | Get Account | Admin |
| POST | `/admin/account/email` | Update Account Email | Admin |
| POST | `/admin/account/password` | Update Account Password | Admin |
| GET | `/admin/account/sessions` | Get Sessions | Admin |
| DELETE | `/admin/account/sessions/{token_prefix}` | Disconnect Session | Admin |
| POST | `/admin/api-keys` | Update Api Keys | Admin |
| GET | `/admin/api/2fa/setup` | Setup 2Fa | Admin |
| GET | `/admin/api/activity/alerts` | Alerts View |  |
| POST | `/admin/api/activity/anonymize-ips` | Anonymiser les IP stockees |  |
| GET | `/admin/api/activity/budget` | Budget |  |
| GET | `/admin/api/activity/call/{call_id}` | Call Detail |  |
| GET | `/admin/api/activity/explore` | Explore |  |
| GET | `/admin/api/activity/export` | Export |  |
| GET | `/admin/api/activity/logs` | Logs |  |
| GET | `/admin/api/activity/overview` | Overview |  |
| GET | `/admin/api/activity/recent-errors` | Recent Errors |  |
| GET | `/admin/api/activity/slow` | Slow |  |
| GET | `/admin/api/activity/sources` | Sources View |  |
| GET | `/admin/api/activity/trends` | Trends |  |
| GET | `/admin/api/auth/check` | Verifier authentification | Admin |
| GET | `/admin/api/corpus/chunks` | Lister les chunks | Corpus admin |
| POST | `/admin/api/corpus/chunks` | Creer ou surcharger un chunk | Corpus admin |
| DELETE | `/admin/api/corpus/chunks/{rel}` | Supprimer un chunk | Corpus admin |
| GET | `/admin/api/corpus/chunks/{rel}` | Lire un chunk | Corpus admin |
| POST | `/admin/api/corpus/chunks/{rel}/restore` | Restaurer un chunk | Corpus admin |
| GET | `/admin/api/corpus/collections` | Collections du corpus | Corpus admin |
| GET | `/admin/api/corpus/collections/{name}` | Detail d'une collection | Corpus admin |
| POST | `/admin/api/corpus/dedup/apply` | Supprimer les doublons exacts | Corpus admin |
| GET | `/admin/api/corpus/duplicates` | Rapport de doublons (lecture seule) | Corpus admin |
| GET | `/admin/api/corpus/history` | Historique de l'overlay | Corpus admin |
| POST | `/admin/api/corpus/history/{entry_id}/restore` | Restaurer un etat precedent | Corpus admin |
| POST | `/admin/api/corpus/reindex` | Reindexer le corpus | Corpus admin |
| GET | `/admin/api/corpus/search` | Recherche dans le corpus | Corpus admin |
| GET | `/admin/api/corpus/stats` | Etat de l'index corpus | Corpus admin |
| GET | `/admin/api/corpus/verify` | Verifier la qualite du corpus | Corpus admin |
| POST | `/admin/api/corpus/verify` | Verifier et corriger | Corpus admin |
| POST | `/admin/api/deepsearch/run` | Deepsearch depuis l'interface admin | Deepsearch |
| GET | `/admin/api/deepsearch/settings` | Reglages deepsearch | Deepsearch |
| POST | `/admin/api/deepsearch/settings` | Mettre a jour les reglages deepsearch | Deepsearch |
| GET | `/admin/api/deepsearch/usage` | Usage et couts deepsearch | Deepsearch |
| GET | `/admin/api/diagnostic` | Diagnostic de l'installation | Admin |
| GET | `/admin/api/feedback` | Lister les votes feedback | Feedback |
| POST | `/admin/api/feedback/{item_id}/resolve` | Marquer un vote traité | Feedback |
| POST | `/admin/api/login` | Connexion admin | Admin |
| GET | `/admin/api/login-info` | Infos de connexion | Admin |
| POST | `/admin/api/logout` | Deconnexion admin | Admin |
| GET | `/admin/api/models/catalog` | Catalogue des modeles OpenCode | Deepsearch |
| GET | `/admin/api/sources/health` | Sante et budget des sources | admin-sources |
| GET | `/admin/api/system/health` | Santé système du conteneur | Admin |
| POST | `/admin/cache/clear` | Clear Cache | Admin |
| GET | `/admin/clients` | Lister les clients API | Admin |
| POST | `/admin/clients` | Creer un client API | Admin |
| DELETE | `/admin/clients/{client_id}` | Remove Client | Admin |
| GET | `/admin/clients/{client_id}` | Get Client Detail | Admin |
| POST | `/admin/clients/{client_id}/activate` | Activate | Admin |
| POST | `/admin/clients/{client_id}/deactivate` | Deactivate | Admin |
| POST | `/admin/clients/{client_id}/enrich` | Regler l'enrichissement corpus du /search d'un client | Admin |
| GET | `/admin/clients/{client_id}/logs` | Get Client Logs | Admin |
| POST | `/admin/clients/{client_id}/plan` | Set Client Plan | Admin |
| PUT | `/admin/clients/{client_id}/rate-limit` | Update Rate Limit | Admin |
| POST | `/admin/clients/{client_id}/regenerate` | Regenerate | Admin |
| PUT | `/admin/clients/{client_id}/scopes` | Update Scopes | Admin |
| GET | `/admin/clients/{client_id}/stats` | Get Single Client Stats | Admin |
| POST | `/admin/danger/disconnect-all` | Disconnect All | Admin |
| POST | `/admin/danger/reset` | Reset Settings | Admin |
| GET | `/admin/data/export` | Exporter les conversations | Admin |
| DELETE | `/admin/data/history` | Delete History | Admin |
| GET | `/admin/developer` | Settings developpeur | Admin |
| POST | `/admin/developer` | Mettre a jour les settings developpeur | Admin |
| GET | `/admin/docs` | Documentation interactive | Admin |
| GET | `/admin/docs/file/{filename}` | Document public de documentation | Admin |
| GET | `/admin/env` | Variables d'environnement | Admin |
| POST | `/admin/env` | Mettre a jour l'environnement | Admin |
| GET | `/admin/env/{key}/reveal` | Reveal Env Key | Admin |
| GET | `/admin/logs` | Logs du serveur | Admin |
| GET | `/admin/logs/v2` | Logs structures | Admin |
| GET | `/admin/metrics/history` | Historique des metriques | Admin |
| GET | `/admin/models` | Get Models | Admin |
| POST | `/admin/models` | Update Models | Admin |
| GET | `/admin/plugins` | Lister les plugins | Admin |
| POST | `/admin/plugins/{name}/toggle` | Activer/Desactiver un plugin | Admin |
| GET | `/admin/router` | Get Router | Admin |
| GET | `/admin/scopes` | List Scopes | Admin |
| GET | `/admin/security` | Get Security | Admin |
| POST | `/admin/security/2fa` | Toggle 2Fa | Admin |
| POST | `/admin/service/restart` | Service Restart | Admin |
| GET | `/admin/service/status` | Service Status | Admin |
| POST | `/admin/service/stop` | Service Stop | Admin |
| GET | `/admin/settings` | Lire les settings | Admin |
| POST | `/admin/settings` | Mettre a jour les settings | Admin |
| GET | `/admin/sources` | Get Sources | Admin |
| GET | `/admin/sources/pools` | Pools de cles par provider | Admin |
| POST | `/admin/sources/{name}` | Toggle Source | Admin |
| POST | `/admin/sources/{tool}/test` | Tester une source (1 appel reel) | Admin |
| GET | `/admin/{filename}` | Serve Admin Static | Admin |
| GET | `/api` | Index public de l'API | meta |
| GET | `/c/{token}` | Consulter un chunk du corpus via un lien signe | Chunk |
| POST | `/chat` | Envoyer un message | API |
| GET | `/datasets` | Rechercher des datasets | API |
| POST | `/deepsearch` | Recherche consolidee corpus + web avec synthese citee | Deepsearch |
| POST | `/feedback` | Noter une réponse (👍/👎) | Feedback |
| GET | `/guides` | Documentation client | Documentation |
| GET | `/guides/file/{filename}` | Document client | Documentation |
| GET | `/health` | Health check | API |
| GET | `/metrics` | Metriques detaillees | API |
| POST | `/oauth/token` | Obtenir un access token | OAuth2 |
| POST | `/oauth/token/refresh` | Rafraichir un access token | OAuth2 |
| GET | `/rag/corpora` | Liste des corpus indexes | RAG |
| POST | `/rag/search` | Recherche dans le corpus local | RAG |
| GET | `/rag/status` | Etat de l'index corpus | RAG |
| GET | `/search` | Recherche web | API |
| GET | `/threads` | Lister les threads | API |
| DELETE | `/threads/{thread_id}` | Supprimer un thread | API |
| GET | `/threads/{thread_id}` | Detail d'un thread | API |
| GET | `/threads/{thread_id}/context` | Contexte d'un thread | API |
