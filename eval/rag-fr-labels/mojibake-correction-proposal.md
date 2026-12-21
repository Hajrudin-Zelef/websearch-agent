# Étape 2 — proposition de correction du mojibake à l'indexation (non appliquée)

Statut : proposition à valider par Hajrudin après lecture de
`mojibake-report.json` (produit par `scripts/count_mojibake.py`, exécuté par
l'agent local sur une copie `.backup`). Aucune correction n'est appliquée par
ce document.

## Principe

Réparer le texte **dans le pipeline d'indexation uniquement** : les fichiers
`.md` du corpus ne sont jamais réécrits. Point d'insertion proposé :
`sources/corpus.py`, dans `_build_values()`, après `parse_chunk(raw)` —
réparation des champs indexés et affichés (`title`, `keywords`, `body`, et
métadonnées textuelles si le rapport en montre). Les requêtes utilisateur
arrivent en UTF-8 correct ; un index réparé les fait enfin correspondre aux
fiches touchées (aujourd'hui `café` ne matche pas `cafÃ©`, le tokenizer
`unicode61 remove_diacritics 2` ne rapproche pas ces formes). Bénéfice
secondaire : les extraits affichés redeviennent lisibles.

## Deux options

### A. Table de remplacement explicite (recommandée si le rapport est concentré)

- Remplacements ordonnés du plus long au plus court (`â€™` → `'` avant
  `â€` → `"`), limités aux séquences **effectivement observées** dans le
  rapport, chacune couverte par un test fixture.
- Avantages : zéro dépendance, comportement auditable ligne par ligne,
  aucun effet sur un texte qui ne contient pas ces séquences.
- Limites : ne répare que ce qui est listé ; une séquence rare absente du
  top restera cassée (acceptable si le rapport montre une longue traîne
  négligeable).

### B. ftfy (`ftfy.fix_text`)

- Bibliothèque spécialisée, gère les doubles encodages et les cas limites.
- Avantages : couverture large sans maintenir de table.
- Risques : nouvelle dépendance à épingler (la version fait partie du
  comportement) ; `fix_text` normalise aussi autre chose que le mojibake
  (guillemets, ligatures, entités HTML selon options) — il faudrait restreindre
  les options et vérifier sur les exemples du rapport qu'aucun texte sain
  n'est altéré. Moins prévisible qu'une table pour un corpus technique
  (code, commandes, chemins).

Recommandation : commencer par A, dimensionnée par le rapport. Ne passer à B
que si le rapport montre des centaines de séquences distinctes.

## Effet sur indexHash et scoringVersion

État actuel du code (`sources/corpus.py`) :

- `indexHash` = SHA-256 des couples `(path, sha256)` des chunks, où `sha256`
  est l'empreinte du **fichier source brut** (`_sha_text(raw)`).
- `scoringVersion` = empreinte de `{schema, ranking, tokenizer, weights,
  synonyms}` — le contenu des fiches n'y entre pas.
- Le build incrémental saute une fiche si `(sha256, layer, base_sha)` est
  inchangé.

Conséquences selon le choix d'implémentation :

1. **Réparation des champs parsés, digest inchangé (recommandé).**
   `indexHash` ne bouge pas : il reste l'identité du corpus source, ce qui
   préserve la comparabilité et le lien avec les étiquettes FR
   (`source_sha256` = fichier d'origine). En revanche le texte indexé change
   à `indexHash` constant : sans marqueur, deux index de même hash
   donneraient des résultats différents, indiscernables dans les rapports
   d'évaluation. Il faut donc faire entrer la réparation dans
   `scoringVersion` : ajouter une constante `TEXT_REPAIR_VERSION` au payload
   de `_scoring_version()` (ou bumper `RANKING_VERSION`). Toute mesure
   avant/après correction sera alors rattachée à une `scoringVersion`
   distincte. Dernier point : le build incrémental sauterait les fiches
   inchangées, donc la première application exige un **rebuild forcé**
   (`build_index(force=True)`) ; ensuite l'incrémental suffit.
2. **Digest calculé sur le texte réparé (déconseillé).**
   `indexHash` changerait pour chaque fiche touchée et l'incrémental
   réindexerait tout seul, mais `sha256` ne désignerait plus le fichier
   source : rupture avec l'overlay, les étiquettes FR et tout contrôle
   d'intégrité fichier ↔ index.

## Risques de faux positifs

Certaines séquences existent dans des textes sains :

- `Â¶` (¶, pied-de-mouche) dans des textes juridiques ou typographiques ;
- `Ã©`, `Ã¨`… dans des noms propres ou des textes portugais/espagnols où
  `Ã` est une vraie lettre suivie d'une autre ;
- `Â°`, `Â·`, `Â«`/`Â»` dans de la typographie volontaire ;
- `â€` dans du code ou de la documentation **parlant** du mojibake lui-même
  (y compris nos propres fiches sur l'encodage) ;
- exemples de code contenant ces octets à titre d'illustration.

Garde-fous proposés :

- ne remplacer que des séquences **complètes et spécifiques** (jamais `Ã`,
  `Â` ou `â` seuls) ;
- valider chaque séquence de la table sur les exemples du rapport
  (10 par collection) avant de l'activer ;
- exclure les collections dont les exemples montrent un usage légitime,
  plutôt que d'affaiblir la table globale ;
- test fixture par séquence + un test « texte sain inchangé » avec ¶, °, « »
  et noms en `Ã` légitimes ;
- mesure avant/après sur le golden de calibration (jamais le holdout v4,
  réservé à l'étape 7) : la correction ne doit dégrader aucun recall.

## Décision attendue

Après le rapport : (1) table A ou ftfy B, (2) liste des séquences retenues,
(3) collections éventuellement exclues, (4) feu vert pour implémenter avec
`TEXT_REPAIR_VERSION` + rebuild forcé. Rien n'est appliqué avant.
