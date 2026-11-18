# Runbook — Une source ne renvoie plus de resultats

## 1. Constater

```bash
cd /home/sam/websearch_agent
./venv/bin/python scripts/check_sources.py --live --min-ok 6
```

Le tableau donne l'etat par source : `OK`, `VIDE` ou `ERREUR`, avec la duree et
l'erreur classee (`auth`, `quota`, `network`, `parse`).

Sans reseau (verification du perimetre uniquement) :

```bash
./venv/bin/python scripts/check_sources.py --plan
```

## 2. Lire l'etat applicatif

- Admin → **Sources** → carte « Sante et budget ».
- API : `GET /admin/api/sources/health` (session admin).
- Logs : `data/logs/app.jsonl`, evenements `source.call.ok|empty|error`.

```bash
docker compose logs websearch-agent --since 15m | grep source.call
```

## 3. Diagnostiquer

| Erreur | Cause probable | Action |
|---|---|---|
| `auth` | cle absente, invalide, ou placeholder | Admin → cles API, ou `set_secret` ; verifier `has_secret` |
| `quota` | quota fournisseur atteint | attendre le lendemain, ou augmenter le quota dans le registre |
| `network` | DNS, proxy, coupure | tester `curl` vers l'API, verifier la connectivite du conteneur |
| `parse` | reponse non JSON / schema change | verifier la version du SDK, mettre a jour l'adaptateur |
| `empty` | source joignable mais muette | requete trop specifique, ou moteur amont bloque |

### SearXNG

```bash
docker compose ps searxng                       # doit etre healthy (port 8080)
curl -s "http://127.0.0.1:8080/search?q=test&format=json" | jq '.unresponsive_engines'
```
Si un moteur est en `CAPTCHA`/`403`, le desactiver dans `data/searxng-settings.yml`
puis `docker compose up -d searxng`.

### DuckDuckGo

Le backend par defaut est `html` (les backends `auto`/`lite` sont souvent
bloques). Forcer un autre backend : `DDG_BACKEND=html` dans `.env`, puis
redemarrer le conteneur.

## 4. Reparer et verifier

1. Corriger la cause (cle, moteur, reseau).
2. Forcer une reprise : la source repasse a `unknown` apres la fenetre de
   recuperation (300 s) et est retentee automatiquement.
3. Relancer `scripts/check_sources.py --live --min-ok 6` : code de sortie `0`
   attendu.

## 5. Escalade

Si une source payante reste en echec alors que la cle est valide, la desactiver
(`DISABLED_SOURCES` dans `.env`) pour eviter les appels inutiles, puis ouvrir un
incident avec les evenements `source.call.error` correspondants.
