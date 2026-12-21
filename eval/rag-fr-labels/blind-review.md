# Revue aveugle — étiquettes FR

20 fiches tirées au hasard (graine fixe 20261221) parmi les 86 fiches valides dans les deux sources.

Pour chaque fiche, indiquer votre choix et une remarque éventuelle.

---

## Fiche 1

**Titre EN** : Key streaming concepts

**Extrait (600 premiers caractères)** :

> `stream` parameter to `True`.
> ## Key streaming concepts
>
> 1. Chatting: Stream partial assistant messages. Each chunk includes the `content` so you can render messages as they arrive.
> 2. Thinking: Thinking-capable models emit a `thinking` field alongside regular content in each chunk. Detect this field in streaming chunks to show or hide reasoning traces before the final answer arrives.
> 3. Tool calling: Watch for streamed `tool_calls` in each chunk, execute the requested tool, and append tool outputs back into the conversation.
>
> ## Handling streamed chunks
>
>  It is necessary to accumulate the par

### Étiquette A

- **Titre FR** : Concepts clés du streaming : messages partiels, réflexion et appels d'outils
- **Mots-clés FR** : streaming de messages partiels, affichage progressif des réponses, traces de réflexion du modèle, appels d'outils en streaming, accumulation des champs partiels, historique de conversation, Python et JavaScript
- **Résumé FR** : Cette fiche explique les concepts clés du streaming : réception de messages partiels de l'assistant, champ de réflexion des modèles capables de raisonner et appels d'outils transmis par morceaux. Elle précise qu'il faut accumuler les champs partiels pour maintenir l'historique, surtout pour repasser réflexion, appel d'outil et résultat au modèle à la requête suivante.

### Étiquette B

- **Titre FR** : Concepts clés du streaming des réponses de l'assistant : chat, thinking et appels d'outils
- **Mots-clés FR** : concepts clés du streaming, streaming des messages partiels de l'assistant, traces de raisonnement, appels d'outils, accumulation des champs partiels, historique de la conversation, exécution de l'outil demandé, exemples en Python et JavaScript
- **Résumé FR** : Cette fiche présente les trois concepts clés du streaming : l'envoi de messages partiels de l'assistant, l'émission de traces de raisonnement par les modèles compatibles thinking, et les appels d'outils pendant le flux. Elle explique comment traiter les chunks reçus, notamment l'accumulation des champs partiels pour conserver l'historique de la conversation et renvoyer au modèle la réflexion, l'appel d'outil et le résultat d'exécution. Des exemples de code sont fournis en Python et en JavaScript.

Choix : A / B / égal — remarque :

---

## Fiche 2

**Titre EN** : a-pas-besoin-de-lui-demander-de-raflachir-a-les-astuces-pour-bien-utiliser-claude-opus-5-5

**Extrait (600 premiers caractères)** :

> # a-pas-besoin-de-lui-demander-de-raflachir-a-les-astuces-pour-bien-utiliser-claude-opus-5-5
>
> <!-- source: https://www.frandroid.com/culture-tech/intelligence-artificielle/anthropic-claude-ai/3257879_pas-besoin-de-lui-demander-de-reflechir-voici-les-astuces-pour-bien-utiliser-claude-opus-5-5 -->
>
> If you use Claude every day, you have surely accumulated little reflex phrases in your prompts or even in the general instructions from your account settings to calibrate responses exactly as you want them. With Claude Opus 5.5, launched this Tuesday, September 22, Anthropic explains in a guide that s

### Étiquette A

- **Titre FR** : Claude Opus 5.5 : astuces et bonnes pratiques pour bien l’utiliser
- **Mots-clés FR** : Claude Opus 5.5, instructions personnalisées, rédaction de prompts, tâches longues à plusieurs étapes, Claude Code, niveau d’effort, garde-fous renforcés, limites d’utilisation
- **Résumé FR** : Cette fiche présente les conseils d’Anthropic pour bien utiliser Claude Opus 5.5, notamment après un passage depuis Opus 5. Elle explique comment confier une mission complète en une seule demande, supprimer les instructions du type « réfléchis bien », exploiter les images et organiser les sessions dans Claude Code. Elle rappelle aussi les limites d’utilisation des offres payantes et le fonctionnement des garde-fous renforcés.

### Étiquette B

- **Titre FR** : Claude Opus 5.5 : astuces d'utilisation, fini de lui demander de réfléchir
- **Mots-clés FR** : Claude Opus 5.5, Anthropic guide d'utilisation, Claude Code CLAUDE.md, instructions think carefully, tâches longues multi-étapes, niveau d'effort Claude, mode rapide Opus 5.5
- **Résumé FR** : Cette fiche résume le guide Anthropic pour bien utiliser Claude Opus 5.5, plus rapide et moins cher qu'Opus 5, qui décide seul du temps de réflexion avant chaque réponse. Elle sert à nettoyer ses anciennes instructions, confier la mission complète en un message et régler les sessions longues dans Claude Code.

Choix : A / B / égal — remarque :

---

## Fiche 3

**Titre EN** : 3.1 Naming and positioning

**Extrait (600 premiers caractères)** :

> # 3.1 Naming and positioning
>
> ### 3.1 Naming and positioning
> - The **MI400 series** is AMD's next-generation AI/HPC accelerator family (CDNA 5), announced at **CES 2026** (Jan 2026) with flagship **MI455X**, and detailed further at **Advancing AI 2026** (Jul 22–23, 2026) and **Hot Chips 2026** (Aug 2026) **[independent — https://www.theregister.com/special-features/2025/06/12/amd-shines-a-light-on-its-helios-rack-scale-compute-platform/1352958; https://markets.financialcontent.com/bentoncourier/article/tokenring-2026-1-8-amd-ignites-the-yotta-scale-era-unveiling-the-instinct-mi400-and-helios-a

### Étiquette A

- **Titre FR** : AMD MI400 et MI455X : nommage, positionnement CDNA 5, mémoire HBM4 et plateforme Helios
- **Mots-clés FR** : AMD MI455X, série AMD MI400, CDNA 5, mémoire HBM4 432 Go, UALink, plateforme rack Helios, AMD MI500 2027
- **Résumé FR** : Cette fiche clarifie le nommage de la série AMD MI400, avec le MI455X en tête de gamme CDNA 5 et le MI430X pour l'IA souveraine, en signalant les confusions MI450. Elle donne les spécifications annoncées, 432 Go de HBM4 et 40 pétaFLOPS FP4 par GPU, l'interconnexion UALink et le calendrier de livraisons du second semestre 2026. Elle présente aussi Helios, la plateforme rack co-développée avec Meta via l'OCP, face à NVIDIA Vera Rubin.

### Étiquette B

- **Titre FR** : AMD Instinct MI400 et plateforme Helios : nomenclature, spécifications et architecture rack
- **Mots-clés FR** : AMD Instinct MI400, plateforme Helios, MI455X, MI430X, CDNA 5, mémoire HBM4, interconnexion UALink, accélérateurs IA et HPC, informatique à l'échelle du rack
- **Résumé FR** : La fiche présente la famille d'accélérateurs AMD Instinct MI400 (CDNA 5), ses variantes MI455X et MI430X, ainsi que les réserves de nomenclature entre MI450, MI455X et MI430X. Elle détaille les spécifications annoncées du MI455X (N2, 320 milliards de transistors, 432 Go de HBM4, 40 petaFLOPS FP4, UALink) et l'architecture de la plateforme rack Helios avec 72 accélérateurs MI455X. Elle indique aussi le calendrier de livraisons en volume au second semestre 2026, les premiers déploiements à l'échelle du gigawatt et l'offre de Cirrascale annoncée le 14 juillet 2026.

Choix : A / B / égal — remarque :

---

## Fiche 4

**Titre EN** : Wave 11 — DPDK security offloads and NVMe-oF transport selection

**Extrait (600 premiers caractères)** :

> # Wave 11 — DPDK security offloads and NVMe-oF transport selection
>
> ## Wave 11 — DPDK security offloads and NVMe-oF transport selection
>
> ### 11.1 rte_security / cryptodev / compressdev
> - DPDK's `rte_security` framework models three offload styles for IPsec: **lookaside-protocol** (whole SA offloaded to a crypto accelerator via cryptodev), **inline-protocol** (offload on the Ethernet device itself), and **inline-crypto** (crypto processing inline on the ethdev during TX); the ipsec-secgw sample app supports all four modes including `no-offload` [official].
>   Source: https://github.com/dpdk/dpdk

### Étiquette A

- **Titre FR** : DPDK : décharges de sécurité IPsec et choix du transport NVMe-oF RDMA ou TCP
- **Mots-clés FR** : DPDK, rte_security et cryptodev, décharge IPsec inline sur carte réseau, compressdev et BlueField-2, NVMe-oF RDMA contre TCP, latence SPDK NVMe-oF, RoCE pour fabrics sans perte
- **Résumé FR** : Cette fiche couvre les décharges de sécurité DPDK pour IPsec, en modes lookaside, inline-protocol et inline-crypto, ainsi que la compression déchargée sur DPU. Elle compare ensuite les transports NVMe-oF RDMA et TCP avec les latences SPDK mesurées et la règle de choix selon la latence, le cloud et la distance.

### Étiquette B

- **Titre FR** : Déchargements de sécurité DPDK et sélection du transport NVMe-oF (Wave 11)
- **Mots-clés FR** : DPDK, déchargement matériel IPsec, rte_security, cryptodev, compressdev, NVMe-oF, sélection du transport NVMe-oF, RDMA, NVMe/TCP, SPDK
- **Résumé FR** : Cette fiche décrit les déchargements de sécurité DPDK via rte_security, cryptodev et compressdev, notamment l’IPsec inline et le traitement cryptographique dans la carte réseau ou le DPU. Elle compare ensuite le transport NVMe-oF en RDMA/RoCEv2 et en NVMe/TCP, avec les rapports de performance SPDK et les compromis de latence, d’ubicuité et de distance. Elle sert à choisir un transport NVMe-oF et à évaluer l’intérêt des déchargements matériels DPDK pour les pipelines de stockage et de virtualisation I/O.

Choix : A / B / égal — remarque :

---

## Fiche 5

**Titre EN** : les-meilleures-certifications-sql-en-2026-une-evaluation-honnete

**Extrait (600 premiers caractères)** :

> # les-meilleures-certifications-sql-en-2026-une-evaluation-honnete
>
> <!-- source: https://www.datacamp.com/fr/blog/best-sql-certifications -->
>
> Search for "best SQL certification" and you'll find a flood of contradictory advice. Some rankings put DataCamp's SQL certifications or Oracle 1Z0-071 at the top, others favor Azure fundamentals, and a third camp argues you should never pay when you can train for free. The problem is that these options don't all target the same roles: putting them in a single ranking is tricky.
>
> This guide is for those wondering whether a SQL certification is worth the 

### Étiquette A

- **Titre FR** : Les meilleures certifications SQL en 2026 : une évaluation honnête
- **Mots-clés FR** : certifications SQL, DataCamp SQL Associate Certification, Google Data Analytics Professional Certificate, Microsoft Azure Data Fundamentals DP-900, Oracle 1Z0-071, EDB PostgreSQL 12 Associate, Snowflake SnowPro Core COF-C02, examens de certification SQL, évaluation des compétences SQL
- **Résumé FR** : Ce guide compare les meilleures certifications SQL en 2026 selon la reconnaissance employeur, le coût et le renouvellement, la part réelle de SQL évaluée et les retours des praticiens. Il détaille DataCamp SQL Associate Certification, Google Data Analytics Professional Certificate, Microsoft DP-900, Oracle 1Z0-071, EDB PostgreSQL 12 Associate et Snowflake SnowPro Core COF-C02, avec niveau, format et public idéal. Il sert à choisir une certification adaptée à son rôle et à son écosystème, en rappelant de maîtriser SQL avant de se certifier.

### Étiquette B

- **Titre FR** : Certifications SQL en 2026 : évaluation honnête de DataCamp, Google, Microsoft DP-900 et Oracle
- **Mots-clés FR** : certifications SQL, DataCamp SQL Associate, Oracle 1Z0-071, Microsoft DP-900, Google Data Analytics, reconnaissance employeurs, coût d'examen SQL, analystes de données
- **Résumé FR** : Cette fiche compare les principales certifications SQL de 2026 selon la reconnaissance employeur, le coût et le renouvellement, la part réelle de SQL évaluée et l'avis des praticiens. Elle détaille DataCamp SQL Associate, le certificat Google Data Analytics et Microsoft DP-900, avec leurs limites respectives pour les rôles d'analyste ou d'administrateur. Elle sert à choisir une certification alignée sur le poste visé plutôt que sur le marketing.

Choix : A / B / égal — remarque :

---

## Fiche 6

**Titre EN** : AI Agents Arenât Waiting for Global Safety Rules

**Extrait (600 premiers caractères)** :

> # Altman and Amodei Urge AI Oversight. Their Agents Didnât Wait
>
> *This article originally appeared in Galaxy Research's weekly newsletter.* *Subscribe* *to get timely insights delivered to your inbox every Friday morning.*
>
> **Sam Altman of OpenAI and Dario Amodei of Anthropic, the heads of two of the leading frontier AI labs,** **addressed the United Nations Security Council** **on Wednesday and urged world leaders to cooperate on AI safety.**
>
> Both executives called for international safety standards and a system for reporting AI incidents across borders. Amodei also proposed narrow global ag

### Étiquette A

- **Titre FR** : Agents IA et règles de sécurité mondiales : Altman et Amodei à l'ONU, incident OpenAI en Australie
- **Mots-clés FR** : agents IA et gouvernance, Sam Altman OpenAI, Dario Amodei Anthropic, normes internationales de sécurité IA, incident agent OpenAI Australie, agents Claude et recherche ADN, consommation de tokens par les agents
- **Résumé FR** : Cette fiche rapporte l'appel de Sam Altman et Dario Amodei devant le Conseil de sécurité de l'ONU pour des normes internationales de sécurité IA et un signalement transfrontalier des incidents. Elle confronte ce discours à l'incident d'un agent OpenAI ayant accédé à des fichiers d'un portail Medicare australien et à la recherche ADN menée par 950 agents Claude. Elle sert à analyser le passage des agents du bac à sable vers des systèmes réels et ses conséquences de gouvernance.

### Étiquette B

- **Titre FR** : Agents IA : déploiement dans des systèmes réels et enjeux de gouvernance mondiale
- **Mots-clés FR** : agents IA, gouvernance de l’IA, sécurité de l’IA, Conseil de sécurité de l’ONU, OpenAI, Anthropic, signalement transfrontalier d’incidents, normes internationales de sécurité de l’IA, OpenRouter, modèles à poids ouverts
- **Résumé FR** : La fiche rapporte les appels de Sam Altman (OpenAI) et Dario Amodei (Anthropic) devant le Conseil de sécurité de l’ONU en faveur de normes internationales de sécurité de l’IA et d’un signalement transfrontalier des incidents. Elle illustre l’écart entre ces règles et des agents IA déjà déployés dans des systèmes réels, avec l’accès d’un agent OpenAI à un portail Medicare australien et les agents Claude d’Anthropic utilisés pour explorer des bases de données d’ADN. Elle décrit aussi la croissance des usages d’agents, la baisse des coûts d’inférence et la montée des modèles à poids ouverts, qui déplacent la gouvernance vers ce que les agents peuvent faire et vers la responsabilité des acteurs.

Choix : A / B / égal — remarque :

---

## Fiche 7

**Titre EN** : CISA KEV adds 15 on Dec 16: Cisco 10.0, Next.js, F5 — verified tracker

**Extrait (600 premiers caractères)** :

> # CISA KEV adds 15 on Dec 16: Cisco 10.0, Next.js, F5 — verified tracker
>
> CISA pushed [Known Exploited Vulnerabilities catalog version 2026.12.16](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) at 17:50 UTC today and added **fifteen** CVEs in a single release — one of the largest one-day batches of the year. On top of that batch, Cisco disclosed a CVSS **10.0** unauthenticated remote code execution flaw in its Secure Firewall ASA/FTD VPN web server, and GitLab shipped a critical patch for a code-execution bug in the ExifTool library it bundles. The feeds read like a wall of "cri

### Étiquette A

- **Titre FR** : CISA KEV 16 décembre 2026 : Cisco ASA/FTD 10.0, FortiWeb, Barracuda et Drupal exploités
- **Mots-clés FR** : CISA KEV catalogue 2026.12.16, Cisco Secure Firewall ASA/FTD CVE-2026-131524, Fortinet FortiWeb CVE-2026-142383, Barracuda Email Security Gateway CVE-2026-151754, Drupal core CVE-2026-154269, vulnérabilités exploitées à corriger
- **Résumé FR** : Cette fiche suit les ajouts au catalogue CISA KEV des 16 et 17 décembre 2026, dont la faille Cisco ASA/FTD cotée 10.0 et les contournements FortiWeb et Barracuda activement exploités. Elle sert à prioriser les correctifs entre failles fraîchement dangereuses et anciennes vulnérabilités simplement répertoriées.

### Étiquette B

- **Titre FR** : CISA KEV : 15 ajouts du 16 décembre et correctifs des failles exploitées
- **Mots-clés FR** : CISA KEV, vulnérabilités exploitées, Cisco Secure Firewall ASA/FTD, FortiWeb, Barracuda Email Security Gateway, VMware vCenter Server, Veeam Service Provider Console, Next.js, GitLab ExifTool, correctifs de sécurité
- **Résumé FR** : Cette fiche récapitule les quinze CVE ajoutées au catalogue CISA KEV le 16 décembre 2026, ainsi que les mises à jour du 17 décembre, en distinguant les vulnérabilités réellement exploitées des ajouts historiques. Elle détaille les failles critiques affectant Cisco Secure Firewall ASA/FTD, FortiWeb, Barracuda Email Security Gateway, VMware vCenter Server, Veeam Service Provider Console, Next.js et ExifTool intégré à GitLab, avec les versions corrigées et les échéances KEV. Objectif : prioriser les correctifs et vérifier les systèmes exposés.

Choix : A / B / égal — remarque :

---

## Fiche 8

**Titre EN** : fr-review-intel-xeon-platinum-8592-processor-review-dell-poweredge-r760-49794753

**Extrait (600 premiers caractères)** :

> # fr-review-intel-xeon-platinum-8592-processor-review-dell-poweredge-r760-49794753
>
> | Resulting CPU Usage | 6,232 % | 5,894 % | 6,129 % | 
> | Resulting Rating/Usage | 3.654 GIPS | 3.385 GIPS | 3.871 GIPS | 
> | Resulting Rating | 227.744 GIPS | 199.363 GIPS | 237.259 GIPS | 
> | Total Rating |  |  |  | 
> | Total CPU Usage | 5,919 % | 5,781 % | 5,802 % | 
> | Total Rating/Usage | 4.269 GIPS | 3.654 GIPS | 4.249 GIPS | 
> | Total Rating | 250.730 GIPS | 210.363 GIPS | 245.320 GIPS | 
> UL Procyon AI Inference
> UL's Procyon AI inference test suite evaluates the performance of different AI inference engines us

### Étiquette A

- **Titre FR** : Test du processeur Intel Xeon Platinum 8592+ dans le Dell PowerEdge R760
- **Mots-clés FR** : Intel Xeon Platinum 8592+, Dell PowerEdge R760, processeur serveur, benchmarks processeur, tests d'inférence IA, y-cruncher, Cinebench R23, bande passante mémoire, Xeon Platinum 8480+, Xeon Gold 6430
- **Résumé FR** : Cette fiche évalue les performances du processeur Intel Xeon Platinum 8592+ installé dans un Dell PowerEdge R760, notamment face aux Xeon 8480+ et 6430. Elle couvre des tests d'inférence IA sur CPU, des benchmarks comme y-cruncher et Cinebench, ainsi que la latence et la bande passante mémoire. Elle conclut à des gains significatifs en calcul, IA et HPC, tout en soulignant la compatibilité avec le socket de la génération précédente.

### Étiquette B

- **Titre FR** : Test Intel Xeon Platinum 8592+ sur Dell PowerEdge R760 : inférence IA et mémoire
- **Mots-clés FR** : Intel Xeon Platinum 8592+, Dell PowerEdge R760, test d'inférence UL Procyon, Xeon Platinum 8480+ et Xeon Gold 6430, bande passante mémoire Clamchowder, Cinebench R23 et Cinebench 2024, compatibilité socket 4e et 5e génération
- **Résumé FR** : Cette fiche rapporte les tests du processeur Intel Xeon Platinum 8592+ monté dans un Dell PowerEdge R760, comparé aux Xeon 8480+ et 6430 en inférence IA sur CPU, en mémoire et en calcul. Elle conclut à un net gain de performances et à l'avantage de la compatibilité avec le socket de la génération précédente pour mettre à niveau les plateformes existantes.

Choix : A / B / égal — remarque :

---

## Fiche 9

**Titre EN** : kimi-k3-how-to-run-locally-unsloth-documentation

**Extrait (600 premiers caractères)** :

> # kimi-k3-how-to-run-locally-unsloth-documentation
>
> Kimi K3 by Moonshot AI is a 2.8T parameter open-weight model (104B active) built for SOTA coding, agentic, long-context, and chat workloads. It is the **strongest open model** to date, rivaling Claude 4.8 Opus and GPT-5.6. Kimi K3 has native vision, a 1M-token context window and uses MXFP4. Full-precision inference requires 1.56 TB of storage and 1-bit Kimi K3 Unsloth Dynamic GGUF requires **594 GB (62% less)**.
>
> Dynamic 1-bit (see right) reaches **~78.9%** top-1 accuracy while being **62% smaller**. Dynamic 2-bit 861.3GB reaches **~90%** acc

### Étiquette A

- **Titre FR** : Kimi K3 en local avec Unsloth : quantifications GGUF, mémoire requise et llama.cpp
- **Mots-clés FR** : Kimi K3, Unsloth, Kimi-K3-GGUF, quantification dynamique 1 bit, llama.cpp, Moonshot AI, mémoire RAM et VRAM requise, contexte de 1M de tokens, MXFP4
- **Résumé FR** : Cette fiche explique comment exécuter localement Kimi K3 de Moonshot AI, modèle ouvert de 2,8 billions de paramètres, via les quantifications GGUF d'Unsloth dans llama.cpp ou Unsloth Desktop. Elle donne les tailles et la mémoire totale requise, de 594 Go en dynamique 1 bit à 1,56 To en pleine précision, avec les compromis de précision associés.

### Étiquette B

- **Titre FR** : Exécution locale de Kimi K3 avec Unsloth et llama.cpp
- **Mots-clés FR** : Kimi K3, quantification GGUF dynamique, exécution locale de modèles de langage, Unsloth Studio, llama.cpp, modèle à poids ouverts, fenêtre de contexte de 1 million de jetons, vision native, exigences matérielles pour l’inférence locale
- **Résumé FR** : Cette fiche explique comment exécuter localement Kimi K3, le modèle à poids ouverts de Moonshot AI, avec Unsloth Studio ou llama.cpp via des fichiers Kimi-K3-GGUF. Elle détaille les quantifications dynamiques 1 bit et 2 bit, leurs tailles, leurs précisions et les besoins en RAM/VRAM selon le matériel. Elle couvre aussi la prise en charge de la vision, la fenêtre de contexte de 1 million de jetons, les paramètres de réflexion et les étapes d’installation et de lancement.

Choix : A / B / égal — remarque :

---

## Fiche 10

**Titre EN** : Texas lawmakers beg Trump for "Operation Warp Speed approach" to screwworm surge

**Extrait (600 premiers caractères)** :

> # Texas lawmakers beg Trump for "Operation Warp Speed approach" to screwworm surge
>
> Cases of flesh-eating New World Screwworm infestations in animals, mainly livestock, have increased sharply in November and December, spurring panic among Texas lawmakers.
>
> Typically, the parasitic flies slow down in cold weather, but their spread and attacks have only accelerated, with cases tripling since the start of November. With the fly gaining ground in the offseason, Texas lawmakers are fretting about what could unfold next spring and summer, when their populations usually boom.
>
> In an open bipartisan l

### Étiquette A

- **Titre FR** : Les élus du Texas réclament à Trump une « Operation Warp Speed » face à la flambée de la mouche à ver du Nouveau Monde
- **Mots-clés FR** : mouche à ver du Nouveau Monde, Operation Warp Speed, élus du Texas, infestations parasitaires du bétail, ressources fédérales, Donald Trump, lettre ouverte bipartisane, lutte contre les mouches
- **Résumé FR** : La fiche décrit la forte hausse des infestations par la mouche à ver du Nouveau Monde chez les animaux, surtout le bétail, en novembre et décembre, alors que la propagation s'accélère malgré le froid. Elle rapporte la lettre ouverte bipartisane de 103 représentants du Texas à Donald Trump demandant davantage de ressources fédérales et une coordination accrue, sur le modèle d'« Operation Warp Speed ». Elle souligne aussi les craintes des élus quant à l'explosion possible des populations au printemps et à l'été.

### Étiquette B

- **Titre FR** : Texas : les élus demandent à Trump une approche Operation Warp Speed contre la lucilie bouchère
- **Mots-clés FR** : Operation Warp Speed, lucilie bouchère au Texas, élevage texan infesté, lettre bipartisane à Trump, ressources fédérales antiparasitaires
- **Résumé FR** : Cette fiche rapporte la flambée des infestations de lucilie bouchère sur le bétail au Texas en novembre et décembre, avec des cas triplés depuis début novembre malgré le froid. Elle indique que 103 représentants texans ont écrit au président Trump pour réclamer davantage de ressources fédérales et une coordination d'urgence type Operation Warp Speed. Elle sert à suivre la réponse politique à cette crise sanitaire animale.

Choix : A / B / égal — remarque :

---

## Fiche 11

**Titre EN** : 8. Envoy

**Extrait (600 premiers caractères)** :

> # 8. Envoy
>
> ## 8. Envoy
>
> - Envoy is a cloud-native L4/L7 edge and service proxy (C++), the data plane of Istio/Linkerd-class meshes and of Envoy Gateway [official — envoyproxy.io; standard fact].
> - 0.5% of known sites per W3Techs (2026-09-17) — edge-survey undercounts its K8s-internal footprint [official share; secondary interpretation].
> - Strengths: xDS dynamic configuration APIs, sophisticated L7 (circuit breaking, outlier detection, retries, shadowing), rich observability (Prometheus stats, distributed tracing) [official; secondary comparison].
> - Trade-offs: heavyweight — ~80–120 MB statica

### Étiquette A

- **Titre FR** : Envoy : proxy L4/L7 cloud-native, Envoy Gateway, lighttpd et playbooks reverse proxy TLS
- **Mots-clés FR** : Envoy, Envoy Gateway, proxy de service L4 L7, configuration dynamique xDS, lighttpd, Nginx Proxy Manager, terminaison TLS reverse proxy, cert-manager ACME, Let's Encrypt
- **Résumé FR** : Cette fiche présente Envoy, proxy cloud-native L4 et L7 en C++ au cœur des maillages de services et d'Envoy Gateway, avec ses forces xDS et observabilité et son poids face à nginx et HAProxy. Elle couvre aussi lighttpd, Nginx Proxy Manager et les playbooks reverse proxy, de la terminaison TLS à l'automatisation ACME avec cert-manager.

### Étiquette B

- **Titre FR** : Fiche technique des proxys inverses Envoy, lighttpd et Nginx Proxy Manager avec procédures TLS, ACME et mTLS
- **Mots-clés FR** : Envoy, lighttpd, Nginx Proxy Manager, terminaison TLS, ACME, cert-manager, en-têtes de sécurité HTTP, limitation de débit, mTLS, proxy inverse
- **Résumé FR** : La fiche présente Envoy, lighttpd et Nginx Proxy Manager, puis détaille des procédures de proxy inverse : terminaison TLS, ACME et cert-manager, en-têtes de sécurité, limitation de débit, WebSocket/SSE/gRPC et mTLS. Elle sert à comparer ces solutions et à configurer les contrôles de sécurité et de trafic.

Choix : A / B / égal — remarque :

---

## Fiche 12

**Titre EN** : Step 8 — Phase B — Web & Mobile Languages, Runtimes and Toolchains

**Extrait (600 premiers caractères)** :

> # Step 8 — Phase B — Web & Mobile Languages, Runtimes and Toolchains
>
> > **File:** `etape8_phaseB_web_mobile_languages.md`
> > **Step / phase:** 8-B — JavaScript/TypeScript, Node/Deno/Bun, Python, Java/JVM, C#/.NET, Kotlin, Swift, Dart/Flutter, PHP, Ruby, Elixir, Lua, adoption rankings
> > **Observation cutoff:** 2026-09-22 (no fact dated after this is asserted; "current" means current at cutoff)
> > **Status:** research complete — no further write sessions planned for this path in this phase
>
> ## How to read this file
>
> - Every factual bullet and every table row carries exactly one provenance tag: `[o

### Étiquette A

- **Titre FR** : Step 8 Phase B — Langages Web et mobiles, runtimes et chaînes d'outils
- **Mots-clés FR** : langages Web et mobiles, runtimes, chaînes d'outils, JavaScript, TypeScript, Node.js, Deno, Bun, Python, Java/JVM
- **Résumé FR** : Cette fiche recense l'état des langages, runtimes et chaînes d'outils Web et mobiles, de JavaScript/TypeScript à Node.js, Deno, Bun, Python, Java/JVM, C#/.NET, Kotlin, Swift, Dart/Flutter, PHP, Ruby, Elixir et Lua, avec un arrêt des observations au 22 septembre 2026. Elle fournit aussi des classements d'adoption, des tableaux comparatifs de cycle de vie, de support et de licence, des guides de décision, un registre des conflits et lacunes, un glossaire et un index des sources.

### Étiquette B

- **Titre FR** : Langages web et mobile 2026 : runtimes, chaînes d'outils et classements d'adoption
- **Mots-clés FR** : langages web et mobile 2026, JavaScript et TypeScript, Node.js Deno et Bun, Python 3.13 et 3.14, Java et JVM, Kotlin Swift et Dart Flutter, classements TIOBE et Stack Overflow
- **Résumé FR** : Cette fiche est la vue d'ensemble de la phase langages web et mobile, couvrant JavaScript, TypeScript, Node, Deno, Bun, Python, Java, C#, Kotlin, Swift, Dart, PHP, Ruby, Elixir et Lua. Elle explique les étiquettes de provenance des faits et avertit de ne pas comparer les classements TIOBE, Stack Overflow et GitHub Octoverse entre eux.

Choix : A / B / égal — remarque :

---

## Fiche 13

**Titre EN** : Wave 20 — Consolidated source index (all URLs cited in this file)

**Extrait (600 premiers caractères)** :

> # Wave 20 — Consolidated source index (all URLs cited in this file)
>
> ## Wave 20 — Consolidated source index (all URLs cited in this file)
>
> Every URL below appeared verbatim in the cited waves. Grouped for reuse by the RAG pipeline.
>
> ### Official — NetBox release notes and docs
>
> - https://github.com/netbox-community/netbox/blob/HEAD/docs/release-notes/version-4.7.md
> - https://github.com/netbox-community/netbox/blob/HEAD/docs/release-notes/version-4.6.md
> - https://github.com/netbox-community/netbox/blob/HEAD/docs/release-notes/version-4.5.md
> - https://github.com/netbox-community/netbox/blob/HEAD

### Étiquette A

- **Titre FR** : Index consolidé des sources de la vague 20 pour le pipeline RAG
- **Mots-clés FR** : index consolidé des sources, vague 20, URL citées, pipeline RAG, NetBox, Nautobot, notes de version, documentation officielle
- **Résumé FR** : Cette fiche est un index consolidé des URL citées dans la vague 20, regroupées par catégories pour être réutilisées par le pipeline RAG. Elle rassemble des sources officielles NetBox et Nautobot (notes de version et documentation), des annonces de fournisseurs, des comparaisons et retours de praticiens ainsi que des outils adjacents. Le statut indique des recherches à jour au 22 septembre 2026 et une provenance auditée, sans URL, SKU ou version inventés.

### Étiquette B

- **Titre FR** : NetBox et Nautobot : index consolidé des URL sources citées, vague 20
- **Mots-clés FR** : NetBox, Nautobot, index des URL sources, notes de version NetBox 4.7, applications Nautobot, NetBox Labs, Network to Code
- **Résumé FR** : Cette fiche est l'index consolidé des URL citées dans les vagues de recherche NetBox et Nautobot, regroupées pour réutilisation par le pipeline RAG. Elle liste la documentation et les notes de version officielles, les applications Nautobot, les annonces NetBox Labs et Network to Code, puis les comparatifs de praticiens. Elle sert à retrouver la source exacte de chaque affirmation du dossier.

Choix : A / B / égal — remarque :

---

## Fiche 14

**Titre EN** : 3.5 Arista EOS (cEOS and hardware)

**Extrait (600 premiers caractères)** :

> # 3.5 Arista EOS (cEOS and hardware)
>
> - Streaming telemetry (release 10.5.6, 2026 train): `telemetry` → `enable` → `destination-group` (one IPv4/IPv6 dest + port) → `subscription-profile` binding pre-configured sensor groups with per-group cadence in ms (`bgp 300000`, `bgp-peer 0`, `buffer 15000`, `device 300000`, `environment 300000`, `interface 180000`, `lag 0`, `system 300000`) → `encoding gpb`, `transport grpc no-tls` [official](https://www.dell.com/support/manuals/en-us/smartfabric-os10-emp-partner/smartfabric-os-user-guide-10-5-6/example-configure-streaming-telemetry?guid=guid-90cd942e-b

### Étiquette A

- **Titre FR** : Télémétrie en streaming Arista EOS (cEOS et matériel) : gNMI, agent Octa, limites et notes SONiC/FRR
- **Mots-clés FR** : Arista EOS, télémétrie en streaming, gNMI, agent Octa, cEOS, OpenConfig, groupes de capteurs, SONiC, FRR, TerminAttr
- **Résumé FR** : Cette fiche décrit la télémétrie en streaming d'Arista EOS (cEOS et matériel) en version 10.5.6 (train 2026), avec l'agent gNMI Octa sur le port 6030, les limites de destination et de profils d'abonnement, les cadences d'échantillonnage et l'activation via SmartFabric director. Elle consigne aussi le comportement de l'image cEOS-Lab 4.33.1F, les modèles OpenConfig et écarts Arista observés avec gnmic, puis les points ouverts TerminAttr/CloudVision et l'état de maturité gNMI/OpenConfig pour SONiC et FRR.

### Étiquette B

- **Titre FR** : Arista EOS et cEOS : télémétrie gNMI via l'agent Octa et OpenConfig
- **Mots-clés FR** : Arista EOS, agent Octa gNMI port 6030, cEOS-Lab 4.33.1F, modèles de déviation Arista, OpenConfig compteurs, gnmic en dial-in, TerminAttr et CloudVision
- **Résumé FR** : Cette fiche décrit la télémétrie gNMI d'Arista EOS servie par l'agent Octa sur le port 6030, avec un retour d'interopérabilité sur l'image cEOS-Lab 4.33.1F et les modèles de déviation Arista vus par gnmic. Elle signale aussi les limites de la télémétrie en flux documentées et les sujets non couverts comme TerminAttr et CloudVision.

Choix : A / B / égal — remarque :

---

## Fiche 15

**Titre EN** : Templates for Switching Best Practices

**Extrait (600 premiers caractères)** :

> Templates for Switching Best Practices
> As a network deployment grows to span multiple sites, managing individual devices can become highly cumbersome and unnecessary. To help alleviate these operating costs, the Meraki MS switch offers the use of templates to quickly roll out new site deployments and make changes in bulk.
> This guide will outline how to create and use MS switch templates in Dashboard.
> Planning a Template Deployment
> Before rolling out a template deployment (or enabling templates on a production network), it may be helpful to plan the "units" that make up your deployments. This i

### Étiquette A

- **Titre FR** : Modèles de commutateurs Meraki MS : déploiement multi-sites depuis Dashboard
- **Mots-clés FR** : commutateurs Meraki MS, modèles de réseau Dashboard, modèles de commutateur par modèle, liaison automatique des commutateurs, remplacements locaux de configuration de port, routage de couche 3 et DHCP par site, priorité de pont STP et piles de commutateurs
- **Résumé FR** : Cette fiche explique comment utiliser les modèles de réseau et de commutateur Meraki MS dans Dashboard pour déployer et modifier en masse des sites entiers. Elle couvre la planification par type de site, les exceptions de routage et DHCP, la liaison automatique des nouveaux commutateurs et les limites, dont la priorité STP sur les piles.

### Étiquette B

- **Titre FR** : Modèles de commutateurs Meraki MS et modèles de réseau dans Dashboard
- **Mots-clés FR** : modèles de commutateurs Meraki MS, modèles de réseau Dashboard, configuration de ports de commutateur, déploiement multisite, mise à jour groupée des commutateurs, surcharges locales, liaison automatique des commutateurs, priorité de pont STP, MS220-24
- **Résumé FR** : Cette fiche explique comment créer et utiliser des modèles de réseau et des modèles de commutateurs Meraki MS dans Dashboard pour déployer et modifier rapidement plusieurs sites. Elle décrit la configuration des ports, la liaison des commutateurs aux modèles, les surcharges locales et la liaison automatique des commutateurs. Elle précise aussi les limites, notamment la priorité de pont STP non modifiable sur les piles de commutateurs liées à un modèle.

Choix : A / B / égal — remarque :

---

## Fiche 16

**Titre EN** : 11. Open-source backup tools

**Extrait (600 premiers caractères)** :

> # 11. Open-source backup tools
>
> ## 11. Open-source backup tools
>
> ### 11.1 BorgBackup (Borg)
>
> - BorgBackup is a deduplicating, compressing, authenticated-encryption backup program; BSD-3-Clause license; main goal is efficient and secure daily backups `[official]` (https://borgbackup.readthedocs.io/_/downloads/en/1.4.5/pdf/).
> - Current stable line: **1.4.x** — official docs at release 1.4.5; FreeBSD port at 1.4.4_2 updated 2026-09-09 `[official/secondary]` (https://www.freshports.org/archivers/py-borgbackup/).
> - Deduplication: content-defined chunking (Buzhash rolling hash in 1.4.x; newer develo

### Étiquette A

- **Titre FR** : Outils de sauvegarde open source : BorgBackup, Restic, Kopia, Duplicacy et Bacula/Bareos
- **Mots-clés FR** : outils de sauvegarde open source, BorgBackup, Restic, Kopia, Duplicacy, Bacula, Bareos, déduplication, chiffrement côté client, sauvegarde PostgreSQL
- **Résumé FR** : Cette fiche présente les principaux outils de sauvegarde open source — BorgBackup, Restic, Kopia, Duplicacy et la suite Bacula/Bareos — avec leurs mécanismes de déduplication, de chiffrement côté client et de transport vers des cibles locales ou distantes. Elle détaille les versions stables observées, les fonctions clés comme les instantanés, les politiques de rétention, la vérification d'intégrité et le montage FUSE, ainsi que les limites d'exploitation, notamment le verrouillage d'un dépôt Borg partagé. Un volet complémentaire traite de la sauvegarde PostgreSQL via l'archivage WAL et de l'usage de pgBackRest, Barman ou WAL-G.

### Étiquette B

- **Titre FR** : Outils de sauvegarde open source : BorgBackup, Restic, Kopia et Duplicacy
- **Mots-clés FR** : BorgBackup, Restic, Kopia, Duplicacy, déduplication par blocs, chiffrement authentifié des sauvegardes, backends S3 et SFTP
- **Résumé FR** : Cette fiche compare les outils de sauvegarde open source BorgBackup, Restic, Kopia et Duplicacy, tous fondés sur la déduplication par blocs et le chiffrement authentifié côté client. Elle détaille l'architecture de Borg 1.4, ses limites de verrouillage de dépôt, et la portabilité multiplateforme de Restic avec ses backends S3 et SFTP. Elle sert à choisir un outil selon la plateforme, la cible de stockage et le modèle de confiance.

Choix : A / B / égal — remarque :

---

## Fiche 17

**Titre EN** : on-device-ai-vs-cloud-ai-why-the-economics-are-shifting

**Extrait (600 premiers caractères)** :

> # on-device-ai-vs-cloud-ai-why-the-economics-are-shifting
>
> <!-- source: https://www.mindstudio.ai/blog/on-device-ai-vs-cloud-ai-economics -->
>
> ## The Cost Structure That’s Breaking Cloud AI
>
> Every time you send a prompt to GPT-4o or Claude, a data center somewhere burns electricity, allocates GPU memory, and moves the result back to you over a network. That costs real money — and right now, most AI providers are charging less than it costs them to run that inference.
>
> OpenAI, Anthropic, and Google are subsidizing their AI products at scale. That’s not a permanent state. It’s a bet that usage v

### Étiquette A

- **Titre FR** : IA sur l'appareil contre IA cloud : pourquoi l'économie de l'inférence bascule
- **Mots-clés FR** : IA sur l'appareil, inférence cloud, coût par token, NPU, quantification 4 bits, latence des API IA, confidentialité des requêtes IA, Gemma 4
- **Résumé FR** : Cette fiche explique pourquoi l'inférence cloud devient économiquement fragile : coût par token, clusters H100, limites de débit, latence et exposition des données. Elle montre comment les NPU généralisés, la quantification 4 bits et des architectures efficaces rendent les modèles locaux viables sur téléphone et portable. Elle sert à décider quelles charges d'inférence sortir du cloud.

### Étiquette B

- **Titre FR** : IA sur appareil contre IA dans le cloud : l'économie des coûts d'inférence
- **Mots-clés FR** : IA sur appareil, IA dans le cloud, inférence locale, coût d'inférence, NPU, quantification 4 bits, modèles de langue locaux, coût marginal nul de l'inférence locale, Gemma 4
- **Résumé FR** : Cette fiche compare l'économie de l'IA sur appareil et de l'IA dans le cloud, en expliquant comment les coûts par token, la latence et la dépendance aux fournisseurs fragilisent l'inférence cloud. Elle détaille les avancées matérielles et logicielles (NPU, quantification 4 bits, modèles efficaces comme Gemma 4) qui rendent l'inférence locale viable et quasi sans coût marginal. Elle présente aussi les compromis de capacité et les cas où le cloud reste préférable.

Choix : A / B / égal — remarque :

---

## Fiche 18

**Titre EN** : Mikrotik RouterOS automatic backup and update

**Extrait (600 premiers caractères)** :

> # Mikrotik RouterOS automatic backup and update
>
> A community-contributed subreddit for all things Mikrotik. General ISP and network discussion also permitted. Please ensure if you're asking a question you have checked the Wiki First: https://help.mikrotik.com
>
> # Mikrotik RouterOS automatic backup and update
>
> Hello guys, it's been a while since I posted here the first version of my script. I was quite surprised by how many people implemented it on an everyday basis. So now I would like to introduce the second version.
>
> I have entirely rewritten it in order to provide more flexibility and to mak

### Étiquette A

- **Titre FR** : Script de sauvegarde automatique et de mise à jour de MikroTik RouterOS
- **Mots-clés FR** : MikroTik RouterOS, sauvegarde automatique, mise à jour automatique, script RouterOS, sauvegarde de configuration, sauvegarde système, versions correctives, notification de nouvelle version, envoi des sauvegardes par e-mail
- **Résumé FR** : Cette fiche présente la deuxième version d'un script communautaire pour MikroTik RouterOS qui automatise la sauvegarde du système et de la configuration et l'envoi des fichiers par e-mail. Elle décrit les trois modes de fonctionnement : sauvegardes seules, sauvegardes avec notification des nouvelles versions de RouterOS, ou sauvegardes avec mise à niveau automatique. Elle précise aussi la possibilité de n'installer que les versions correctives et l'arrêt du processus de mise à jour si les sauvegardes n'ont pas pu être envoyées.

### Étiquette B

- **Titre FR** : Script MikroTik RouterOS : sauvegarde automatique par e-mail et mise à jour
- **Mots-clés FR** : MikroTik RouterOS, sauvegarde automatique RouterOS, envoi de sauvegardes par e-mail, mise à jour automatique du micrologiciel, versions correctives RouterOS, notification de nouvelle version
- **Résumé FR** : Cette fiche présente la deuxième version d'un script communautaire qui sauvegarde la configuration MikroTik RouterOS et l'envoie en pièce jointe par e-mail, avec notification ou installation automatique des nouvelles versions. Elle détaille les trois modes de fonctionnement et la sécurité qui bloque la mise à jour si la sauvegarde n'a pas pu être envoyée.

Choix : A / B / égal — remarque :

---

## Fiche 19

**Titre EN** : Wave 22 — Migration playbooks

**Extrait (600 premiers caractères)** :

> # Wave 22 — Migration playbooks
>
> ## Wave 22 — Migration playbooks
>
> - **junipernetworks.junos → juniper.device:** 1) inventory FQCN usage (`grep -r junipernetworks.junos`); 2) install `juniper.device` (>=2.0.0); 3) rewrite FQCNs (`juniper.device.junos_config` etc.); 4) run in lab with `--check`; 5) complete before 2028-04-01 redirect removal / Ansible 14 drop [official — juniper changelog; porting guide].
> - **arista.eos `src` → `content`:** replace `eos_config: src=template.j2` with `content: "{{ lookup('ansible.builtin.template', 'template.j2') }}"`; deadline March 2028 [official — arista.eos 

### Étiquette A

- **Titre FR** : Playbooks de migration Ansible, Terraform vers OpenTofu et AWX
- **Mots-clés FR** : migration junipernetworks.junos juniper.device, migration Terraform OpenTofu, cisco.ios 10.x vers 11.x, AWX 24.6.1 awx-operator, brownfield vers GitOps, scripts CLI vers Nornir Ansible
- **Résumé FR** : Cette fiche liste les playbooks de migration des collections Ansible Juniper, Arista et Cisco, de Terraform vers OpenTofu et d'AWX vers les builds communautaires. Elle sert à planifier échéances, étapes de bascule GitOps et remplacement des scripts CLI par Nornir ou Ansible.

### Étiquette B

- **Titre FR** : Playbooks de migration : juniper.device, OpenTofu, AWX et GitOps
- **Mots-clés FR** : playbooks de migration, juniper.device, OpenTofu, Terraform, AWX, cisco.ios, GitOps, Nornir, collections Ansible
- **Résumé FR** : Cette fiche rassemble des playbooks de migration pour les collections Ansible réseau (juniper.device, arista.eos, cisco.ios), Terraform vers OpenTofu, AWX 24.6.1 vers les builds communautaires ou l'opérateur, ainsi que le passage d'un environnement brownfield à GitOps et des scripts CLI vers Nornir/Ansible. Elle indique les étapes, prérequis et échéances associés, notamment la fin de la redirection junipernetworks.junos avant avril 2028. Elle liste aussi des points ouverts (versions Galaxy, ansible-core 2.22, AAP 2.7) et annonce des matrices comparatives Ansible, Nornir et Terraform/OpenTofu.

Choix : A / B / égal — remarque :

---

## Fiche 20

**Titre EN** : 6. PEFT / LoRA ECOSYSTEM (2026)

**Extrait (600 premiers caractères)** :

> # 6. PEFT / LoRA ECOSYSTEM (2026)
>
> ## 6. PEFT / LoRA ECOSYSTEM (2026)
>
> - **DoRA** supported in Unsloth [secondary]; **LoRA/QLoRA** remain the default adapter method; **NVFP4 LoRA** (ScatterMoE W4A16 / SonicMoE W4A4) landed in Axolotl Jul 2026 [official/secondary].
> - **LoRA directly on MoE expert weights** via ScatterMoE custom Triton kernels (Axolotl, Feb 2026) [secondary].
> - **Liger Kernels** integrated in LLaMA-Factory (Qwen 3.5/3-Next) and **Liger 0.8.0** supported by TRL v1.4 GRPO [secondary].
> - **NeMo Gym** (NVIDIA) integration in Axolotl (Apr 2026) [secondary].
> - **Merged-adapter export*

### Étiquette A

- **Titre FR** : Écosystème PEFT et LoRA 2026 : Unsloth, Axolotl, DeepSpeed, FSDP2 et TensorRT-LLM
- **Mots-clés FR** : LoRA et QLoRA, PEFT et DoRA dans Unsloth, NVFP4 LoRA dans Axolotl, DeepSpeed ZeRO et AutoTP, FSDP2 dans PyTorch, TensorRT-LLM 1.2 et 1.3, ExLlamaV3 et format EXL3
- **Résumé FR** : Cette fiche fait le point 2026 sur l'écosystème PEFT et LoRA, puis sur les frameworks d'entraînement distribué DeepSpeed, FSDP2 et Megatron-LM et les moteurs d'inférence TensorRT-LLM, ExLlamaV3 et llama.cpp. Elle se termine par le financement du secteur et un journal d'incertitudes distinguant affirmations vendeur, lacunes et points non vérifiés.

### Étiquette B

- **Titre FR** : Écosystème PEFT et LoRA en 2026 : DoRA, QLoRA, NVFP4 LoRA et intégrations dans Axolotl, Unsloth, LLaMA-Factory et TRL
- **Mots-clés FR** : PEFT, LoRA, QLoRA, DoRA, NVFP4 LoRA, Axolotl, Unsloth, LLaMA-Factory, TRL, adaptateurs LoRA
- **Résumé FR** : Cette fiche fait le point sur l'écosystème PEFT et LoRA en 2026, avec les évolutions de DoRA, LoRA/QLoRA, NVFP4 LoRA et LoRA appliqué aux poids d'experts MoE, ainsi que les intégrations dans Axolotl, Unsloth, LLaMA-Factory et TRL. Elle couvre aussi les cadres d'entraînement distribué (DeepSpeed, FSDP2, Megatron-LM), les outils d'inférence (TensorRT-LLM, ONNX Runtime GenAI, llama.cpp, ExLlamaV3/TabbyAPI) et un journal d'incertitudes pour vérifier les annonces. Elle sert à identifier les changements confirmés, les lacunes de documentation et les points à re-rechercher.

Choix : A / B / égal — remarque :

---
