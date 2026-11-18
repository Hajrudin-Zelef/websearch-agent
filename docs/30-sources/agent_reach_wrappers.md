# sources/agent_reach_wrappers.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Wrappers pour yt-dlp et xreach avec credentials depuis settings.json.
**Emplacement** : `sources/agent_reach_wrappers.py`

## API publique

- `def yt_dlp_command(args: list[str])` — Wrapper yt-dlp qui injecte --cookies si YT_DLP_COOKIES_FILE est defini.
- `def xreach_command(args: list[str])` — Wrapper xreach qui injecte --cookies si TWITTER_COOKIES_FILE est defini.
- `def run_command(cmd: list[str], timeout: int=30)` — Execute une commande et retourne (returncode, stdout, stderr).

## Dépendances

- `core.settings`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `exception.suppressed`

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
