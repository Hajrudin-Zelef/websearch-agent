# Modele de donnees

## SQLite

| Base | Contenu |
|---|---|
| `data/threads.db` | Fils de conversation et messages |
| `data/metrics.db` | Metriques et snapshots de monitoring |
| `data/corpus.sqlite` | Index corpus (schema v3) |

### Index corpus

- `chunks` : `path`, `corpus`, `doc_id`, metadonnees (`title`, `keywords`, `domain`,
  `task`, `role`, `section`, `actors`, `dates`, `source`, `source_anchor`,
  `source_lines`), `sha256`, `base_sha`, `layer`, `body`, `body_len`, `tokens_est`.
- `chunks_fts` : FTS5 (titre, mots-cles, corps, domaine, acteurs, section).
- `collections` : manifeste (titre, version, relation base/delta, tags, compteurs).
- `index_runs` : historique des reconstructions.
- `chunk_issues` : dernier rapport de verification.

## Fichiers

- `data/settings.json` : parametres applicatifs (sans secrets).
- `data/custom_domains.json` : domaines personnalises.
- `data/corpus-overlay/` : ajouts, surcharges, tombstones, historique, git local.
- `data/logs/` : `app.jsonl`, `access.jsonl`, `audit.jsonl`, `corpus.jsonl`.

## Immutabilite

La base `/corpus` n'est jamais ecrite. La fusion base + overlay est calculee a
l'indexation et a la lecture (`sources/corpus.py`).
