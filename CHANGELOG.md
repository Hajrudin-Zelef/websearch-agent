# Changelog

Toutes les évolutions notables du logiciel. Format inspiré de
[Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versionnage
[SemVer](https://semver.org/lang/fr/).

## [Unreleased] - 2026-12-21

### Ajouté

- Étiquettes FR du corpus : prompt/validateur `fr-labels-v2`, génération
  Muse/OpenCode, champ FTS `labels_fr` (schéma v4), 22 644 fiches étiquetées.
- Étiquetage FR automatique post-import (`scripts/auto_fr_labels.py`,
  `NWS_FR_LABELS_AUTO=1`) : plafond 500/nuit, arrêt quota OpenCode weekly
  > 60 %, JSONL persistant `data/fr-labels/`, fail-open.
- Import automatique des livraisons Muse (`scripts/import_livraisons.py`,
  timer `nws-livraisons.timer` toutes les 2h UTC) : manifest
  `articles/*.md` + `manifest.json` et archives `.tar` legacy, collections
  `livraison-YYMMDD[-suffixe]`, état `data/livraisons-state.json`.
- Préchauffage FTS `corpus.warm_search()` au démarrage du serveur ; premier
  `/rag/search` mesuré à 388,6 ms après redémarrage.

### Modifié

- Collecte : dossiers livraisons suffixés, nettoyage/validation renforcés.
- Configuration : `RAG_CROSSLINGUAL=0` par défaut dans `.env`,
  `docker-compose.override.yml` et `.env.example` (code conservé).
- Documentation générée et guides mis à jour (186 documents).

### Corrigé

- Latence du premier appel `/rag/search` (6,2 s → 0,39 s) à l'origine d'un
  timeout client NevaDots/LEO.
- Filtre d'étiquetage FR limité à la collection importée (les anciens rejets
  ne sont pas rejoués).
- Validation des rejets/labels FR (IP privées masquées, noms distinctifs).

## [1.0.0] - 2026-12-10

Première version distribuable.

### Inclus

- Recherche web multi-sources avec rotation équitable et groupes payant/gratuit.
- Chat agentique (JSON et SSE), threads persistants, résumés glissants.
- RAG sur corpus versionné : base lecture seule, overlay add/override/tombstone,
  déduplication, historique et export.
- Deepsearch corpus + web avec synthèse citée, budget LLM et repli extractif.
- API multi-tenant : clés, scopes, plans (`basic`, `standard`, `unlimited`),
  concurrence, quotas, OAuth2, `request_id`, webhooks.
- Admin : Dashboard, Activité, Métriques, Logs, Service, Corpus, Deepsearch,
  Sources, Clients, Paramètres, Feedback qualité.
- Feedback 👍/👎 avec journal sans contenu et file de correction.
- Observabilité : journal d'appels, spans, rollup horaire, alertes, santé
  serveur.
- Sécurité : secrets en coffre 0600, argon2, 2FA, CSRF, SSRF, rédaction des
  logs, anonymisation IP, rétention.
- Exploitation : Docker Compose, sauvegarde/restauration, `doctor`, smoke test,
  déploiement avec rollback.

### Notes de mise à jour

Aucune migration manuelle : les migrations 002 et 003 s'appliquent au démarrage
et sont enregistrées dans `data/schema_version.json`.
