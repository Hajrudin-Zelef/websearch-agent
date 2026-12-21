# core/settings.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Settings runtime — lecture/écriture de settings.json avec cache TTL.
**Emplacement** : `core/settings.py`

## API publique

- Aucune API publique (module interne).

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_admin_keys.py`
- `tests/test_admin_sources.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_backup_restore.py`
- `tests/test_doctor.py`
- `tests/test_fr_labeling.py`
- `tests/test_import_livraisons.py`
- `tests/test_integration.py`
- `tests/test_observability_ui.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_rag_contract.py`
- `tests/test_run_fr_labels.py`
- `tests/test_search_enrich.py`
- `tests/test_secrets.py`
- `tests/test_secrets_resilience.py`
- `tests/test_settings.py`
- `tests/test_settings_contract.py`
- `tests/test_settings_modal.py`
- `tests/test_settings_resilience.py`
- `tests/test_source_groups.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
