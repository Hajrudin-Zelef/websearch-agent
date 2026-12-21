# SCRIPTS — Scripts d'exploitation et de maintenance

> Voir aussi : [DEPLOYMENT](./DEPLOYMENT.md), [CORPUS_ADMIN](./CORPUS_ADMIN.md), [TESTING](./TESTING.md)

---

## 1. Documentation

| Script | Rôle |
|---|---|
| `scripts/gen_docs.py` | Génère un Markdown par fichier source |
| `scripts/gen_api_docs.py` | Génère OpenAPI et la liste des endpoints |
| `scripts/gen_config_docs.py` | Génère la référence de configuration |

Commandes :

```bash
./venv/bin/python scripts/gen_docs.py --write
./venv/bin/python scripts/gen_api_docs.py
./venv/bin/python scripts/gen_config_docs.py
```

`gen_docs.py` accepte `--check` pour vérifier sans écrire.

---

## 2. Sources

```bash
./venv/bin/python scripts/check_sources.py --live
./venv/bin/python scripts/test_sources.py
```

- `check_sources.py --live` effectue de vrais appels et peut consommer du quota.
- `test_sources.py` vérifie les adaptateurs sans facturation lorsque c'est possible.

---

## 3. Corpus

```bash
./venv/bin/python sources/corpus.py
./venv/bin/python scripts/eval_rag.py --golden tests/fixtures/rag_golden.json --limit 5
./venv/bin/python scripts/corpus_repo_export.py --source /corpus --dry-run
./venv/bin/python scripts/corpus_sync.py --repo <repo> --corpus /corpus --apply
```

| Script | Rôle |
|---|---|
| `scripts/eval_rag.py` | Évalue un golden set RAG (recall@1/3/5, faux positifs/négatifs `quality`, métriques calibration/holdout) et enregistre l'identité de l'index |
| `scripts/propose_holdout_v4.py` | Propose les fiches EN candidates du holdout v4 (45 positives, 15 négatives) depuis une copie `.backup` de l'index, sans consulter la base de prod |
| `scripts/count_mojibake.py` | Compte les séquences de mojibake UTF-8 par collection sur une copie `.backup` de l'index |
| `scripts/run_fr_labels.py` | Pilote d'étiquetage FR (dry-run ou génération via OpenCode Go) sur une copie `.backup` de l'index |
| `scripts/auto_fr_labels.py` | Étiquetage FR automatique post-import (activation par `NWS_FR_LABELS_AUTO=1`) : fiches EN sans étiquette valide, plafond 500/nuit, arrêt si compteur hebdomadaire OpenCode > 60 %, JSONL persistant `data/fr-labels/labels.jsonl`, index incrémental et journal `corpus.fr_labels.auto` |

- `sources/corpus.py` reconstruit l'index.
- `corpus_repo_export.py` prépare une version exportable.
- `corpus_sync.py` synchronise une base depuis un dépôt, sans push.

---

## 4. Datasets

```bash
./venv/bin/python scripts/build_datasets_index.py
```

Réécrit `sources/datasets_index.json` à partir des annuaires publics.

---

## 5. Configuration

| Script | Rôle |
|---|---|
| `scripts/configure_mcporter.py` | Configure un client MCP local |
| `scripts/fix_frontmatter.py` | Corrige le frontmatter des chunks |
| `scripts/fix_frontmatter_local.py` | Variante locale |

Ces scripts modifient des fichiers : les exécuter après sauvegarde et vérifier le diff.

---

## 6. Import de collecte

```bash
./scripts/import-collect.sh
```

Importe une collecte dans le corpus. Vérifier les chemins et les permissions avant exécution.

### Collecte automatique (URLs et flux RSS)

| Script | Rôle |
|---|---|
| `scripts/collect_urls.py` | Traite les URLs déposées dans `data/url_inbox.txt` : récupération (Wikipédia/API natives puis Jina Reader en repli), formatage frontmatter, dédup URL/hash/quasi-doublons + anti-doublon global, import et réindexation |
| `scripts/collect_feeds.py` | Collecte les nouveautés d'une sélection de flux RSS IA/tech (`sources/news_rss.py`), fenêtre 7 jours par défaut, plafonds par flux et par run |
| `scripts/install-collect-timer.sh` | Installe les timers systemd utilisateur (`nws-collect-urls.timer` toutes les 30 min, `nws-collect-feeds.timer` chaque jour à 05:15 UTC = 06:15 Paris en hiver / 07:15 en été) |
| `scripts/install-collect-tmux.sh` | Installe le pipeline URLs dans un tmux détaché `nws-collect` maintenu par `nws-collect-tmux.service` (activé au démarrage, `Restart=always`, linger) et désactive `nws-collect-urls.timer` |
| `scripts/collect_urls_daemon.sh` | Boucle persistante du pipeline URLs : exécute `collect_urls.py` puis attend le créneau :00/:30 UTC (log `data/logs/collect_urls_daemon.log`) |
| `scripts/collect_tmux_supervisor.sh` | Superviseur systemd qui recrée la session tmux `nws-collect` si elle disparaît |
| `scripts/import_livraisons.py` | Import régulier en lecture seule du dépôt `nws-livraisons` (pull, vérification `articles/*.md` + `manifest.json` sha256 par article ou archives `.tar` + `.sha256`, validation frontmatter, anti-doublon global, collection dédiée `livraison-YYMMDD[-suffixe]`, indexation, étiquetage FR automatique, état `data/livraisons-state.json`, log `corpus.livraisons.import`) |
| `scripts/install-livraisons-timer.sh` | Installe le timer systemd utilisateur `nws-livraisons.timer` (toutes les 2 heures de 08:30 à 22:30 UTC, heure d'Abidjan) |

**Fenêtre horaire** : la collecte ne s'exécute que de **22:00 à 08:00, heure `Europe/Paris`** (début inclus, fin exclue), pour les URLs comme pour les flux. Hors fenêtre, le script s'arrête immédiatement (`skipped: true, reason: hors_fenetre`) sans aucun appel réseau ni modification d'état/inbox. Réglages : `COLLECT_WINDOW_START`, `COLLECT_WINDOW_END`, `COLLECT_TIMEZONE`. Pour un run manuel de jour : `--ignore-window`.

**Inbox URLs** : `data/url_inbox.txt` (ou un `.md` avec `URL_INBOX_PATH`). Une URL par ligne ; les lignes `#` sont ignorées ; les listes Markdown `- https://...` sont acceptées. Les URLs traitées sont retirées du fichier ; les erreurs réseau temporaires restent dans l'inbox et sont retentées avec backoff (`data/url_errors.jsonl`). Les fichiers d'état et l'inbox ne sont jamais modifiés en `--dry-run`.

```bash
# Vérification sans import ni modification d'état (de jour : ajouter --ignore-window)
./venv/bin/python scripts/collect_urls.py --dry-run --ignore-window --limit 1

# Traitement normal (timer) ou immédiat
./venv/bin/python scripts/collect_urls.py
./venv/bin/python scripts/collect_urls.py --ignore-window --force --limit 10

# Flux RSS IA/tech (sélection par défaut)
./venv/bin/python scripts/collect_feeds.py --dry-run --ignore-window --limit 3
./venv/bin/python scripts/collect_feeds.py
./venv/bin/python scripts/collect_feeds.py --feeds openai,techcrunch --days 3
```

- **Anti-doublon global** : `data/collect_dedup.sqlite` contient les empreintes de tout le corpus. L'**ancien corpus est figé et jamais modifié** (lecture seule de l'index corpus) ; un nouveau chunk identique à un ancien ou à un autre nouveau est ignoré (`duplicated global`) avant import. Les quasi-doublons (titre + 400 caractères) restent filtrés par batch/collection.
- **Pages bloquées / CAPTCHA** : le lien est retiré de l'inbox, marqué `blocked` dans l'état, tracé dans `data/url_errors.jsonl` (`kind: blocked`), et le collecteur passe au lien suivant. Pas de retry automatique. Les erreurs réseau temporaires (timeout, 429, 5xx) gardent le backoff.
- **Nettoyage du contenu** : pour chaque page générique, Jina est interrogé avec `X-Target-Selector: article` puis `main`, puis markdown par défaut nettoyé, et **HTML + `trafilatura` en dernier recours** ; les menus, liens seuls, publicités, images isolées et pieds de page sont retirés (`sources/collect_clean.py`). Contrôle de pertinence par rapport au titre et rejet du bruit résiduel avant staging. Les flux RSS passent aussi par ce nettoyage.
- Chaque run validé crée une collection (`collect-YYMMDD-urls` ou `collect-YYMMDD-veille-ia`), commitée et taguée dans le dépôt corpus. Le **push reste manuel** par défaut : ajouter `--push` pour pousser le dépôt après import.
- Le frontmatter enrichi contient `fetched_at`, `content_hash`, `fetch_channel` (`native`/`rss`/`jina`) et `status` (`ok`).
- Sans clé `JINA_API_KEY`, Jina Reader reste disponible (20 req/min) ; avec clé il passe à 500 RPM. **Si le solde de la clé est épuisé (HTTP 402), le collecteur bascule automatiquement sur Jina sans clé** (limiteur 3 s/requête, 20 RPM). La clé se saisit dans **Paramètres → Clés API → Jina** (coffre `data/settings.json`), jamais dans le dépôt.
- Installation des timers (sans intervention) : `./scripts/install-collect-timer.sh --dry-run` puis `./scripts/install-collect-timer.sh --corpus-dir <chemin> --corpus-repo <dépôt>`.
- **Pipeline URLs dans tmux persistant** : `./scripts/install-collect-tmux.sh --corpus-dir <chemin> --corpus-repo <dépôt>` installe `nws-collect-tmux.service` (activé au démarrage, linger requis), qui maintient la session détachée `nws-collect` ; désactive `nws-collect-urls.timer` pour éviter les doublons. Suivi : `tmux attach -t nws-collect` et `tail -f data/logs/collect_urls_daemon.log`.
- Les erreurs réseau n'interrompent pas le run ; un fichier `data/url_errors.jsonl` / `data/feed_errors.jsonl` trace l'URL, l'erreur et la tentative (`kind: error` ou `blocked`).

---

## 7. Exploitation

| Script | Rôle |
|---|---|
| `install.sh` | Installation guidée (Docker, mot de passe généré, SearXNG) |
| `backup.sh` | Sauvegarde complète (bases WAL, JSON/JSONL, corpus-overlay, checksums) |
| `restore.sh` | Restauration vérifiée par checksums |
| `scripts/deploy.sh` | Déploiement avec sauvegarde et rollback automatique |
| `scripts/upgrade.sh` | Mise à jour : sauvegarde, migrations, redémarrage, health |
| `scripts/rollback.sh` | Retour arrière depuis une archive |
| `scripts/doctor.py` | Diagnostic (`.env`, disque, SQLite, SearXNG, clés) |
| `scripts/migrate.py` | État et application des migrations |
| `scripts/smoke.sh` | Vérification post-déploiement |
| `scripts/test-clean-boot.sh` | Démarrage sur base vide : login, guides, diagnostic |
| `scripts/licenses.py` | Génère `THIRD_PARTY.md` (composants tiers) |
| `scripts/release.sh` | Build étiqueté, archive source, `SHA256SUMS` |
| `scripts/publish.sh` | Copie propre vers un dépôt public (sans secrets ni plans) |
| `scripts/coverage.sh` | Suite de tests avec couverture (`core`, `routes`, `sources`) |
| `scripts/typecheck.sh` | `mypy` progressif sur `core/` |
| `scripts/soak.py` | Charge légère : latence p50/p95 et erreurs sur `/health`, `/api` |
| `scripts/support-bundle.sh` | Archive de diagnostic sans secret |
| `scripts/setup-ssl.sh` | Préparation TLS |
| `scripts/ssl-wait.sh` | Attente de disponibilité TLS |

---

## 8. Bonnes pratiques

1. Lire l'aide (`--help`) avant un script destructif.
2. Sauvegarder `data/` et `data/corpus-overlay/`.
3. Tester avec `--dry-run` lorsque l'option existe.
4. Vérifier le diff après une correction automatique.
5. Ne pas lancer `check_sources.py --live` en production sans accord.
6. Ne pas exposer les sorties contenant des secrets.
