# Maturité 98 % — plan complet (logiciel auto-hébergé)

**Modèle : on vend le logiciel, pas le service.** Le client héberge, apporte ses
clés API et crée ses propres clients. Pas de SaaS, pas de 500 clients sur notre
serveur, pas d'astreinte.

**Statut : P0 et P1 livrés et déployés le 2026-12-10** (P1 : commit `ffddb0b`,
`/health` `1.0.0`, `/guides` public, smoke OK). Vérifications P0 : upgrade réel **automatisé** (schéma antérieur → 002/003) et
démarrage sur **base vide** (rootfs read-only, login, guides, diagnostic).
Reste une vraie VM vierge, non provisionnable depuis cette session.

## Réalisé (P0)

- **A** : CI qui exécute `pytest` (conftest inclus), `pip check`, `ruff`, build
  Docker ; dépendances figées (`requirements.lock.txt`) ; `scripts/deploy.sh`
  (sauvegarde, image de rollback, health) ; `scripts/smoke.sh`.
- **B** : `VERSION`, `CHANGELOG`, version + commit dans `/health` ; registre
  `migrations/registry.py` + `data/schema_version.json` ; `scripts/migrate.py`,
  `scripts/upgrade.sh`, `scripts/rollback.sh`.
- **C** : `backup.sh` complet (bases WAL, JSON/JSONL, corpus-overlay, checksums,
  rétention), `restore.sh` vérifié par checksums, `core/doctor.py` +
  `scripts/doctor.py`, `scripts/support-bundle.sh`.
- **D** : SearXNG interne au compose (`http://searxng:8080`), installation Docker
  avec mot de passe généré et secret SearXNG, `ADMIN_COOKIE_SECURE` pour l'HTTP
  direct.
- Preuves : **771 tests**, smoke live OK, `docker compose config` OK,
  `scripts/migrate.py --status` OK, doctor OK, déploiement réel réussi
  (backup → build → recreate → health ; données et corpus intacts).
- Note ops : la LXC a été agrandie à 35 Go (21 Go libres) ; le build passe.
  Surveiller le cache de build et garder `KEEP_LAST` sur les sauvegardes.

## Définition du 98 %

1. Installation neuve < 30 min, identifiants générés, SearXNG inclus.
2. Mise à jour vN → vN+1 sans perte, avec sauvegarde et retour arrière.
3. Sauvegarde/restauration vérifiée par un test automatisé.
4. Un test rouge bloque la livraison ; un déploiement raté revient en arrière.
5. `doctor` répond à « pourquoi ça ne marche pas ? » sans SSH.
6. Docs clients publiques, `CHANGELOG`, version visible.
7. Aucun bloquant sécurité connu ; dépendances figées et auditées.
8. 30 jours d'usage réel sans incident sur une instance de référence.

## P0 — Vendable et supportable (3 semaines)

### A. Chaîne de livraison fiable (4 j)
- CI : `pytest tests/` avec conftest, `continue-on-error` supprimé, `ruff`,
  `pip check`.
- Dépendances figées (`requirements.lock.txt`), build Docker reproductible.
- `scripts/deploy.sh` : sauvegarde → build → `up -d` → `/health` → rollback image.
- `scripts/smoke.sh` après déploiement.

### B. Version, migration, mise à jour (5 j)
- `VERSION`, version + commit exposés par `/health`.
- `CHANGELOG.md`, tags git.
- Registre `migrations/registry.py` + `data/schema_version.json`, `scripts/migrate.py`.
- `scripts/upgrade.sh` (sauvegarde → migration → restart → health), `scripts/rollback.sh`.
- Test : upgrade depuis un état antérieur, données intactes.

### C. Sauvegarde, restauration, diagnostic (4 j)
- `backup.sh` : bases, settings, corpus-overlay, manifest, checksum, rétention.
- `restore.sh` testé.
- `scripts/doctor.py` : Docker, ports, droits, intégrité SQLite, SearXNG, clés,
  disque, horloge ; `--json`.
- `scripts/support-bundle.sh` : logs rédigés, doctor, versions, config sans secrets.

### D. Installation autonome (5 j)
- Un seul chemin : Docker Compose. `install.sh` génère `.env` (mot de passe admin
  aléatoire), démarre, attend `/health`, affiche URL + identifiants.
- SearXNG fourni par le compose (fin de l'hypothèse `host.docker.internal`).
- `depends_on: condition: service_healthy`, healthchecks partout.
- Procédure VM propre documentée.

## P1 — Réalisé (2026-12-10)

- **E** : avertissement au démarrage si `.env`/`settings.json` ne sont pas en
  0600 ; mot de passe admin généré par l'installateur ; 2FA existante (secret +
  URI) ; notices tierces générées.
- **F** : `/guides` public (même lecteur que `/admin/docs`, mêmes garde-fous),
  lien depuis le login ; politique de compatibilité/dépréciation dans `API.md`
  (pas de `/v1` cassant) ; `/admin/api/diagnostic` (version, commit, schéma,
  disque, dernière sauvegarde).
- **H** : `LICENSE` propriétaire + `EULA.md` + `THIRD_PARTY.md` ;
  `scripts/release.sh` (build étiqueté, archive, SHA256SUMS, dry-run) ;
  `docker-compose.release.yml`.
- Preuves : **783 tests**, `/guides` 200, `/guides/file/API.md` 200,
  `/admin/api/diagnostic` 401 en anonyme, déploiement réel, aucun avertissement
  de permissions.

### Reporté volontairement

- Préfixe `/v1` : casserait les clients actuels (`perso-illimite`, `nevadots`,
  `cetas`) ; remplacé par une politique écrite de compatibilité.
- QR 2FA : l'URI de provisioning et le secret suffisent ; un QR exigerait une
  lib supplémentaire.
- `pip-audit` bloquant : à introduire avec une baseline pour éviter les rouges
  upstream.
- UI du diagnostic admin : l'endpoint et `scripts/doctor.py` couvrent le besoin ;
  éviter le doublon avec Métriques.

## P1 — Vendable sereinement (2 semaines)

### E. Sécurité et robustesse
- Mot de passe admin fort imposé au premier lancement, changement forcé.
- Assistant 2FA (QR TOTP) à la première connexion.
- `.env` et `settings.json` en 0600 vérifiés au démarrage.
- Audit dépendances + scan de licences.
- En-têtes de sécurité et purge/rétention testés.

### F. Contrat et support client
- Docs clients publiques (aujourd'hui `/admin/docs` exige une session admin).
- `CHANGELOG` + notes de mise à jour.
- `/v1` sur l'API publique + politique de dépréciation.
- Page admin « Diagnostic » : versions, schéma, sources, disque, dernière sauvegarde.

### H. Licence et industrialisation
- `LICENSE` / EULA + notices tierces.
- Image Docker taguée, `docker-compose.release.yml`, checksums.
- Runbook de release.

## P2 — Durable (1-2 semaines, optionnel pour le 98 %)

- `ruff` bloquant configuré, `mypy` progressif sur `core/`.
- Couverture mesurée, ≥80 % sur les modules critiques.
- Découpage de `routes/admin.py` (1 757 l.) et `admin/index.html` (1 921 l.).
- Test de soak 1 000 requêtes.

## Calendrier

- Semaines 1-3 : A → B → C → D. Vendable et supportable.
- Semaines 4-5 : E → F → H. Vendable sereinement.
- Semaines 6-7 : G + soak 30 jours.

Total : 5 à 6 semaines à temps plein pour 98 %.

## Hors 98 % (les 2 %)

Multi-admin/SSO, facturation SaaS, Postgres/Redis, HA multi-région, marque
blanche, scaling 500 clients sur notre serveur, mobile, marketplace.
