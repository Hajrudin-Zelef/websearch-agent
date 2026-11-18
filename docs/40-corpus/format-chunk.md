# Format d'un chunk

Un chunk est un fichier Markdown avec frontmatter YAML :

```markdown
---
id: collection/dossier/article
title: "Titre lisible"
domain: reseau
role: reference
task: guide
section: "Configuration"
actors: ["Cisco"]
dates: ["2026-09-22"]
keywords: ["vlan", "trunk"]
source: docs/RAG/source.md
source_anchor: "vlan"
source_lines: [12, 48]
---

# Titre

Corps du document...
```

## Regles d'indexation

- Chemin relatif : `<collection>/.../<fichier>.md`.
- Fichiers ignores : `INDEX.md`, `NOTES.md`, racine du corpus.
- Corps minimum : 200 caracteres ; artefacts de collecte ignores.
- Tous les champs du frontmatter sont conserves dans l'index (schema v3).
