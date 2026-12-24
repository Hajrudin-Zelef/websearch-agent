# admin/install.html

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/install.html`

## API publique

- `check()`
- `checkInstallReady()`
- `installApp()`
- `setDot()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#hint-text`
- Element DOM `#installBtn`
- Element DOM `#manual-hint`
- Element DOM `#s-https`
- Element DOM `#s-manifest`
- Element DOM `#s-ready`
- Element DOM `#s-sw`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_auth_security.py`
- `tests/test_collect_timer.py`
- `tests/test_collect_tmux.py`
- `tests/test_corpus.py`
- `tests/test_doctor.py`
- `tests/test_livraisons_timer.py`
- `tests/test_logging.py`
- `tests/test_model_catalog_fallback.py`
- `tests/test_router.py`

## Points de vigilance

- Aucun point de vigilance automatique.
