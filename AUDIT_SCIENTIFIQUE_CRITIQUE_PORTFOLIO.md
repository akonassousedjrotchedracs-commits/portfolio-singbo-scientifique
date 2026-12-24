# Audit scientifique critique du portfolio

> **Document historique — audit scientifique critique.** Porte sur les neuf projets d'alors.
>
> **Les constats ci-dessous décrivent un état antérieur du dépôt et ne valent pas description de son état actuel.** Le projet consacré à la disponibilité réglementaire des antibiotiques a depuis été retiré et les fiches ont été renumérotées de 01 à 08, en quatre travaux de recherche et quatre démonstrations techniques. État actuel : `ETAT_ACTUEL.md`, document daté qui fait référence, puis `README.md` et `REFERENTIEL_SCIENTIFIQUE.md`. Les erreurs que ce document relève ont été corrigées ; il les cite pour les commenter et son texte est conservé tel quel.
>
> Dernière vérification de cet avertissement : 24 décembre 2026.

**Objet** : évaluation de la qualité scientifique réelle des neuf projets, selon dix-sept critères, avec reconstitution indépendante des calculs partout où les données le permettent.
**Date** : 24 décembre 2026.
**Nature** : audit de lecture et de recalcul. **Aucun fichier du portfolio n'a été modifié au cours de cet audit.**
**Principe** : aucune hypothèse n'est convertie en résultat, aucune référence n'est créée, aucun chiffre n'est modifié.

---

## Avertissement liminaire : une rétractation

L'audit technique de la phase 1 signalait, sous la référence **A09**, que le projet 05 annonçait une « figure recalculée par script » sans qu'aucun script ne figure au dépôt. **Ce constat était faux.**

Le script existe : `tools/make_figures.py`, fonction `project_05()`, lignes 145 à 176. Il produit `project_05_memoire_soutenance_prostate/figure_marqueurs.png` à partir des valeurs agrégées du mémoire, codées en clair dans le script — leucocytes 5,39 ± 0,46 contre 5,61 ± 0,92 ; neutrophiles 2,73 ± 0,25 contre 2,94 ± 0,67 ; lymphocytes 1,87 ± 0,09 contre 2,12 ± 0,17 ; CRP 4,61 ± 0,63 contre 4,48 ± 1,50 ; effectifs 69 et 12.

Mon erreur venait d'une recherche limitée au dossier du projet, alors que les figures des projets 01 à 05 sont produites par un script central. **L'affirmation de la fiche est exacte.** Il subsiste seulement un défaut de découvrabilité, traité plus bas en priorité faible.

---

# Évaluation projet par projet

---

## Projet 01 — Résistance aux antimicrobiens : chaîne traçable de l'antibiogramme à la proportion

### A. Évaluation scientifique générale
Démonstration méthodologique honnête, correctement bornée. Ce n'est pas une étude : c'est l'exposé d'une chaîne de traitement, et la fiche ne prétend jamais autre chose. Le niveau scientifique est celui d'un exercice pédagogique bien conduit, non d'une contribution originale.

### B. Points scientifiquement solides
- Les dénominateurs accompagnent chaque proportion, ce qui est la condition élémentaire de lisibilité d'un taux de résistance.
- La nature synthétique des données est déclarée sans ambiguïté, avec la mention qu'elles ne décrivent ni patient, ni le CHU-MEL.
- Les cinq décisions méthodologiques sont énoncées explicitement, y compris les abstentions : aucun seuil de signalement, aucun test statistique, aucune déduplication patient, aucune recommandation thérapeutique.
- Recalcul indépendant confirmé : 100 observations, 10 couples, 10 enregistrements par couple, proportions de résistance de 10 % à 50 %.
- La référence citée (PMID 38428376, sur la qualité des disques d'antibiogramme) est pertinente au propos.

### C. Faiblesses méthodologiques
- **Aucune lacune scientifique n'est identifiée**, et il n'y en a pas à identifier : le projet ne pose pas de question de recherche. Le critère 4 est sans objet, mais la fiche ne le dit pas.
- Trois registres sont mêlés sans séparation explicite : le rappel scientifique sur la résistance, la démonstration informatique, et les résultats sur données artificielles.
- Les trois niveaux de preuve ne sont pas distingués.

### D. Formulations imprécises ou excessives
- Le terme « objectif » est employé pour ce qui est une finalité pédagogique, non un objectif de recherche.
- Les sigles CMI, EUCAST, CLSI, ATCC et GLASS apparaissent sans être développés.

### E. Corrections scientifiques nécessaires
1. Déclarer en ouverture que la fiche est une démonstration de chaîne de traitement et non une étude, et que la question de recherche est donc sans objet.
2. Séparer les trois registres en sections distinctes.
3. Développer les cinq sigles à leur première occurrence.

### F. Éléments impossibles à vérifier
Aucun. Tout est recalculable depuis le dépôt.

### G. Amélioration des objectifs et de la structure
Remplacer « Objectif » par « Finalité de la démonstration », et ajouter une section « Ce que cette démonstration ne permet pas de conclure », qui existe déjà en substance mais dispersée.

### H. Priorité : **faible**

---

## Projet 02 — Contrôle qualité de séquences bactériennes

### A. Évaluation scientifique générale
Même nature que le projet 01, même honnêteté de cadrage. La simulation de 5 000 lectures à graine fixe est un bon réflexe de reproductibilité.

### B. Points scientifiquement solides
- Recalcul confirmé : 3 séquences, 191 bases, 8 bases ambiguës — les trois valeurs concordent exactement avec le FASTA versionné.
- Graine fixée pour la simulation, scripts publiés, tests automatiques.
- La fiche énonce que les indicateurs produits « ne sont pas une identification bactérienne, ni une annotation de gène ».

### C. Faiblesses méthodologiques
- **Quatre opérations de nature différente sont présentées sur le même plan** : contrôle qualité FASTA, contrôle qualité FASTQ, recherche de cadres de lecture ouverts, annotation fonctionnelle. Les deux premières sont des contrôles de format ; la troisième est une prédiction ; la quatrième est une inférence. Le lecteur ne voit pas ce saut.
- Le cadre de lecture ouvert est présenté comme « indicateur exploratoire » sans que soit énoncé qu'**un ORF n'est pas une preuve de fonction**.
- Double numérotation corrigée depuis : la conclusion portait le numéro 8, déjà pris.

### D. Formulations imprécises ou excessives
- « Indicateur exploratoire » est juste mais trop discret pour porter la réserve qui s'impose.
- ORF employé sans développement.

### E. Corrections scientifiques nécessaires
1. Séparer les quatre opérations et nommer la nature de chacune : contrôle de format, contrôle de qualité, prédiction, inférence.
2. Énoncer explicitement qu'un cadre de lecture ouvert ne démontre aucune fonction.

### F. Éléments impossibles à vérifier
Aucun.

### G. Amélioration des objectifs et de la structure
Scinder l'objectif unique en deux : « contrôler la conformité de format » et « produire des indicateurs exploratoires de composition », le second portant sa réserve.

### H. Priorité : **moyenne**

---

## Projet 03 — Pipeline de gestion, validation et analyse par Python et SQL

### A. Évaluation scientifique générale
Le mieux construit des quatre démonstrations techniques. La comparaison des volumes à chaque étape — lignes reçues, transformées, acceptées, rejetées — est une pratique d'audit de données que peu de travaux de ce niveau mettent en œuvre.

### B. Points scientifiquement solides
- **Le principe « une ligne rejetée n'est pas effacée : elle est comptée et décrite »** est énoncé et appliqué. C'est la bonne doctrine.
- Recalcul confirmé : 191 observations, 6 lignes d'agrégation dans chacune des trois sorties SQL.
- Le manifeste de provenance porte une empreinte SHA-256 de la fixture.
- SQLite lancé en mémoire, donc sans base locale persistante : la fiche le dit, ce qui évite une illusion de déploiement.
- Les abstentions sont déclarées : aucun référentiel clinique appliqué, aucune déduplication au niveau du patient.

### C. Faiblesses méthodologiques
- **Le journal des anomalies publié est vide** (`results/data_quality_issues.csv`, zéro ligne de données), parce que le jeu publié est propre. Les anomalies sont portées par une fixture séparée de 5 observations, exercée par la suite de tests. La fiche ne l'explique pas, si bien que la démonstration la plus intéressante du projet — la capture des anomalies — est invisible pour le lecteur.
- Double numérotation corrigée depuis.

### D. Formulations imprécises ou excessives
- Rien de notable. Le registre est juste.

### E. Corrections scientifiques nécessaires
1. Expliquer pourquoi le journal publié est vide, et afficher la sortie obtenue sur la fixture d'anomalies, qui est la véritable démonstration.

### F. Éléments impossibles à vérifier
Aucun.

### G. Amélioration des objectifs et de la structure
Ajouter un objectif spécifique : « démontrer la capture et la description des anomalies », avec la fixture correspondante comme pièce justificative.

### H. Priorité : **moyenne**

---

## Projet 04 — Estimation des proportions et quantification de l'incertitude

### A. Évaluation scientifique générale
Démonstration statistique correcte et utile. Le choix de l'intervalle de Wilson plutôt que de l'approximation normale est justifié et bien exposé.

### B. Points scientifiquement solides
- Recalcul confirmé : 300 enregistrements, 6 couples, 50 par couple ; 6 × 50 = 300.
- Le résultat mis en avant est le bon : « des pourcentages différents peuvent avoir des intervalles qui se recouvrent largement ». C'est précisément ce qu'un lecteur doit retenir.
- La référence (PMID 30154010, sur le report des intervalles de confiance) est pertinente.
- Il est dit explicitement que le projet n'est pas une réanalyse des 81 patients du mémoire.

### C. Faiblesses méthodologiques
- **L'intervalle de Wilson ne corrige ni le biais de sélection ni la dépendance des observations.** Cette limite, décisive pour quiconque transposerait la méthode à des données réelles, n'est pas énoncée.
- Les trois niveaux de preuve ne sont pas distingués.

### D. Formulations imprécises ou excessives
- Le titre de section interrogatif « Pourquoi quantifier l'incertitude ? » relevait d'un registre de vulgarisation. Corrigé depuis.

### E. Corrections scientifiques nécessaires
1. Ajouter la limite : Wilson quantifie l'incertitude d'échantillonnage sous hypothèse d'indépendance et de tirage non biaisé, et rien d'autre.

### F. Éléments impossibles à vérifier
Aucun.

### G. Amélioration des objectifs et de la structure
Objectif reformulé : « Estimer une proportion de résistance et quantifier l'incertitude d'échantillonnage qui lui est associée, sous hypothèse d'indépendance ». La subordonnée n'est pas une précaution oratoire : elle est la condition de validité.

### H. Priorité : **moyenne**

---

## Projet 05 — Inflammation et dysfonctionnements de la prostate (mémoire de licence)

### A. Évaluation scientifique générale
Travail réel, sur patients réels, correctement rapporté. Le cadrage est prudent : la fiche déclare que les données individuelles ne sont pas publiées et que les résultats sont présentés « comme ils figurent dans le mémoire ». C'est la bonne posture pour un travail non reproductible par un tiers.

### B. Points scientifiquement solides
- Cohérence interne vérifiée : 69 + 12 = 81 ; 69/81 = 85,2 % ; 12/81 = 14,8 %.
- La figure est bien produite par script (`tools/make_figures.py`), à partir des valeurs agrégées. **Voir la rétractation liminaire.**
- Les quatre références PubMed citées (33076397, 34357131, 36776544, 36817592) portent toutes sur l'inflammation, la CRP et le cancer de la prostate : elles sont exactes et pertinentes.
- La fiche renvoie à la déclaration STROBE et aux recommandations de l'EAU.
- Il est écrit que le PSA « n'est pas spécifique du cancer ».

### C. Faiblesses méthodologiques
- **L'étude ne distingue pas hypertrophie bénigne, prostatite et cancer de la prostate.** Les trois entités sont citées dans le contexte, mais la fiche n'énonce pas que la population analysée les confond. C'est la limite la plus lourde du travail, et elle est absente de la section Limites.
- **La présentation en moyenne ± erreur standard associée à un test de Mann–Whitney est discordante.** L'erreur standard est une statistique paramétrique, le test de Mann–Whitney est non paramétrique et porte sur les rangs. Rapporter l'une et conclure par l'autre n'est pas faux, mais demande une justification : si la distribution motive le test non paramétrique, la médiane et l'intervalle interquartile seraient plus cohérents.
- Aucune correction pour comparaisons multiples : quatre marqueurs sont comparés, un seul ressort à p < 0,05. Avec quatre tests, la probabilité d'au moins un faux positif au seuil de 5 % approche 18 %. La fiche ne le mentionne pas.
- Effectif très déséquilibré : 69 contre 12. La puissance de détection dans le groupe à PSA élevé est faible.
- Échantillon de commodité, monocentrique, sans calcul d'effectif a priori.

### D. Formulations imprécises ou excessives
- « Évaluer l'implication de l'inflammation » suggère une visée causale que le plan transversal ne permet pas. Un plan transversal met en évidence une association, pas une implication.
- Le résultat sur les lymphocytes est le seul significatif parmi quatre comparaisons ; il mériterait d'être présenté comme un signal à confirmer plutôt que comme un résultat établi.

### E. Corrections scientifiques nécessaires
1. Ajouter en Limites : l'étude ne distingue pas les trois pathologies prostatiques.
2. Ajouter en Limites : quatre comparaisons sans correction pour multiplicité.
3. Reformuler l'objectif général : « Étudier les variations de certains marqueurs biologiques associés à l'inflammation selon le niveau de PSA total chez des patients présentant des troubles prostatiques. »
4. Justifier le couple erreur standard / Mann–Whitney, ou présenter médianes et intervalles interquartiles.
5. Relier la fiche au script `tools/make_figures.py` dans la section Données et code.

### F. Éléments impossibles à vérifier
- Les moyennes, erreurs standards et la valeur de p ne sont pas recalculables : les données individuelles sont confidentielles, ce que la fiche déclare.
- La note de 17,67 / 20 est déclarative.
- La figure reproduit fidèlement les valeurs codées dans le script, mais la conformité de ces valeurs au mémoire ne peut être contrôlée depuis le dépôt.

### G. Amélioration des objectifs et de la structure
Numéroter les sections comme les huit autres fiches. Introduire un objectif général descriptif et trois objectifs spécifiques : décrire la répartition du PSA, comparer les marqueurs entre les deux groupes, discuter la portée du signal lymphocytaire.

### H. Priorité : **élevée** — c'est le seul travail du portfolio portant sur des patients, donc celui où une imprécision de cadrage coûte le plus cher.

---

## Projet 06 — Paludisme, mortalité infanto-juvénile et couverture vaccinale au Bénin, 2000–2024

### A. Évaluation scientifique générale
Analyse descriptive comparative correctement conduite, sur données publiques vérifiables. Le résultat principal est réel et notable.

### B. Points scientifiquement solides
- **Résultat phare recalculé et confirmé** : la couverture rougeole au Bénin passe de 68 % en 2016 à 44 % en 2024, avec une trajectoire continue (68 → 58 en 2019 → 54 en 2020 → 52 en 2022 et 2023 → 44 en 2024). Le maximum de la série est 74 % en 2012.
- Périmètre vérifié : 6 zones — Bénin, Burkina Faso, Niger, Nigeria, Togo et Afrique subsaharienne —, 4 indicateurs, 25 années, 600 valeurs.
- **L'attribution des sources est exacte, contrairement à ce que laissait craindre l'audit technique.** La page écrit « 600 valeurs publiques (OMS, UNICEF, IGME via la Banque mondiale) » et précise que les séries reprennent le Rapport mondial sur le paludisme de l'OMS, les estimations de l'IGME et les estimations OMS/UNICEF de couverture vaccinale (WUENIC). Le script `fetch_data.py` le déclare dès sa première ligne et n'interroge que `api.worldbank.org`. **La Banque mondiale est correctement présentée comme diffuseur, non comme producteur.**
- La fiche énonce que l'incidence du paludisme est modélisée par l'OMS à partir des cas notifiés et d'enquêtes, et que son incertitude n'est pas fournie par l'interface.

### C. Faiblesses méthodologiques
- **La couverture vaccinale est une estimation, non un décompte.** WUENIC est un modèle d'estimation nationale. La fiche cite WUENIC mais n'énonce pas cette nature, qui conditionne toute lecture d'une baisse de 24 points.
- **L'écart entre couverture DTC3 et couverture rougeole est un signal descriptif, non une mesure d'abandon individuel.** Deux indicateurs de couverture agrégés ne permettent pas de suivre des enfants. La confusion est facile et n'est pas prévenue.
- **Aucun appel bibliographique dans le texte**, alors qu'une liste de références existe en fin de fiche. Le lecteur ne peut relier aucune affirmation à sa source.
- Aucune mesure d'incertitude n'accompagne les séries, ce qui est une limite des données plus que de l'analyse, mais devrait être dit à chaque graphique.

### D. Formulations imprécises ou excessives
- Le sous-titre « analyse de données publiques OMS, UNICEF et Banque mondiale » pouvait se lire comme trois sources interrogées séparément. Corrigé depuis en « OMS, UNICEF et IGME diffusées par la Banque mondiale ».
- DTC3 employé sans développement.

### E. Corrections scientifiques nécessaires
1. Énoncer que la couverture vaccinale est une estimation modélisée (WUENIC), non un dénombrement administratif.
2. Énoncer que l'écart DTC3 / rougeole est un signal descriptif agrégé et ne mesure aucun abandon individuel.
3. Introduire les appels bibliographiques dans le corps du texte.

### F. Éléments impossibles à vérifier
- La validité des estimations elles-mêmes, qui relève des producteurs.
- La stabilité des séries dans le temps : une révision rétrospective par l'OMS ou l'UNICEF modifierait les valeurs sans que le dépôt en porte trace. La date d'extraction du 27 octobre 2026 est heureusement consignée.

### G. Amélioration des objectifs et de la structure
Scinder l'objectif en trois objectifs spécifiques, un par indicateur, et ajouter un quatrième portant sur la comparaison régionale, qui est faite mais n'est pas annoncée comme un objectif.

### H. Priorité : **élevée** — les deux précautions manquantes touchent l'interprétation du résultat central.

---

## Projet 07 — Collaboration en génomique évolutive

### A. Évaluation scientifique générale
Fiche de collaboration, non fiche de résultats. L'exercice le plus difficile du portfolio sur le plan de l'intégrité — décrire un travail en cours sans rien revendiquer — et il est réussi.

### B. Points scientifiquement solides
- **Aucun résultat n'est annoncé, et la section 8 le déclare explicitement** : rien n'est rapporté aux niveaux « observé » et « interprété ». C'est la formulation exacte.
- Le tableau « ce que cette collaboration est, et ce qu'elle n'est pas » tranche les trois ambiguïtés qui comptent : emploi, non ; inscription universitaire, non ; affiliation institutionnelle, non.
- Les 9 références citées sont exactes et pertinentes : AlphaFold (34265844), ColabFold (35637307), IQ-TREE 2 (32011700), HMMER (22039361), immunité nutritionnelle (22796883), homéostasie du manganèse (25898914), réduction de génome (11893328), taxonomie des lactobacilles (32293557), consensus ISAPP (24912386). Toutes ont été contrôlées une à une auprès du NCBI.
- L'objectif général est correctement formulé et distingue les deux volets, évolutif et structural.

### C. Faiblesses méthodologiques
- **Aucun script ni jeu de données n'accompagne la fiche.** C'est cohérent avec un travail en cours sous collaboration, mais la fiche ne dit pas si les productions seront versées, ni sous quelles conditions.
- Les méthodes sont décrites au futur ou à l'inaccompli sans jalons datés ; le tableau d'avancement par volet pallie partiellement ce point.

### D. Formulations imprécises ou excessives
- Aucune. Le registre est précisément celui qu'exige la situation.

### E. Corrections scientifiques nécessaires
Aucune correction d'intégrité. Une seule addition utile : préciser si et quand des productions pourront être versées au dépôt.

### F. Éléments impossibles à vérifier
- L'état réel d'avancement de la collaboration. Rien dans le dépôt ne permet de le contrôler — mais rien non plus n'est revendiqué, de sorte qu'il n'y a pas d'écart entre ce qui est affirmé et ce qui est vérifiable.

### G. Amélioration des objectifs et de la structure
La structure est celle que les autres fiches devraient adopter. Rien à y changer.

### H. Priorité : **faible**

---

## Projet 08 — Épidémiologie génomique des carbapénémases NDM et OXA-48-like

### A. Évaluation scientifique générale
**C'est le travail le plus abouti du portfolio, et son traitement de la non-indépendance des observations est d'un niveau que l'on attend d'une publication.** La reconstitution indépendante des effectifs confirme l'ensemble de la chaîne. Ma lecture initiale avait cru déceler des incohérences entre les valeurs de p : vérification faite, il n'y en a aucune.

### B. Points scientifiquement solides

**Chaîne de données reconstituée et vérifiée pas à pas :**

| Étape | Effectif | Vérification |
|---|---|---|
| Deux requêtes NCBI bornées par la longueur attendue de la séquence codante | 1 797 enregistrements | déclaré, accessions conservées |
| Filtre : séquence codante unique de 700 à 900 pb | 1 138 sur 1 797 | ✓ |
| Attribution de famille par identité protéique | **747** (NDM 533 + OXA-48-like 214) | ✓ 533 + 214 = 747 |
| Hors périmètre, documenté par fichier | 391 | ✓ 1 138 − 747 = 391 |
| Enregistrements génomiques longs | **955** (NDM 885 + OXA 70) | ✓ 885 + 70 = 955 |
| Supports NDM | 707 plasmides + 178 contigs non attribués | ✓ somme = 885 |
| Supports OXA-48-like | 52 plasmides + 1 chromosome + 17 contigs | ✓ somme = 70 |

**Les deux taux de nomenclature, examinés comme demandé :**
Les 92,0 % et les 92,5 % ne mesurent pas la même chose, et les deux sont exacts.
- 687 / 747 = 91,97 %, arrondi à **92,0 %** : l'annotation du déposant était elle-même exacte.
- 691 / 747 = 92,50 %, soit **92,5 %** : le nom de variante est établi avec exactitude, en comptant 687 annotations justes, 2 séquences nommées par le catalogue alors que leur déposant les avait laissées sans nom, et 2 séquences corrigées.
Les catégories sont définies dans `scripts/nomenclature.py` lignes 161 à 163 : *concordant* si l'annotation égale le nom du catalogue ; *nommée par le catalogue* si l'annotation était « non annotée » ; *corrigée* sinon. Les définitions sont nettes et le code les applique sans ambiguïté. Le seul défaut était que le fichier de résultats nommait le premier taux `part_concordante_pct`, nom qui laissait croire à un indicateur unique ; les deux champs sont désormais nommés distinctement.

**Les tests statistiques, examinés comme demandé :**
Quatre traitements sont conduits et tous les quatre sont publiés dans `results/tests_par_unite.csv` et `results/robustesse_lots.json` :

| Traitement | Unité | Séquences | χ² | p | V de Cramér |
|---|---|---|---|---|---|
| Sans correction | la séquence | 371 | 73,68 | 3,8 × 10⁻¹⁵ | 0,446 |
| Regroupement protéotype × pays × année | le protéotype | 34 | 2,78 | 0,249 | 0,286 |
| Une séquence par lot de soumission | le lot | 69 | 7,91 | 0,048 | 0,338 |
| **Permutation du label de région entre lots** | le lot, données conservées | **371** | 73,68 | **0,011** | 0,446 |

Le quatrième est le bon, et c'est celui que la fiche retient. Il permute l'étiquette de région entre les 60 lots de soumission au lieu de la permuter entre les séquences, ce qui préserve exactement la structure de grappe sans écarter aucune observation. 20 000 tirages, graine fixée à 2027. La fiche explique pourquoi les deux premiers traitements sont invalides et pourquoi le troisième, en écartant 81 % des données (69 séquences conservées sur 371), perd la puissance nécessaire — et elle écrit que « la valeur p = 0,048 reflète la perte de puissance due à l'élimination de 80 % des observations, non une association plus faible ». L'argument est juste.

La dépendance est en outre **mesurée** et non seulement invoquée : corrélation intra-lot de 0,505 et effet de grappe de 2,43 pour NDM, soit 219 observations effectives pour 533 séquences ; corrélation de 0,975 et effet de grappe de 2,73 pour OXA-48-like, soit 78 observations effectives pour 214 séquences. Référence méthodologique citée à l'appui : PMID 15209195, sur le coefficient de corrélation intra-grappe.

**Pour OXA-48-like, la fiche conclut explicitement qu'aucune association n'est établie** : p = 0,082 sur 105 séquences et 9 lots, « n'autorise aucune conclusion, dans un sens ou dans l'autre ». Reconnaître un résultat non concluant est le marqueur le plus fiable d'un travail honnête.

**Les modèles phylogénétiques, examinés comme demandé :**
LG + Γ sur les protéines et GTR + Γ sur l'ADN avec alignement guidé par codons, sous FastTree 2, avec 100 rééchantillonnages — 200 pour les arbres de variantes récurrentes. Les choix sont standards et appropriés aux données. Chaque outil est cité par sa publication de référence, toutes vérifiées : MAFFT (23329690), FastTree 2 (20224823), matrice LG (18367465), neighbor-joining (3447015), AMRFinderPlus et Reference Gene Catalog (34135355). **Les méthodes citées sont exactement les méthodes employées.**

**Autres points solides :**
- Le support des branches est publié par groupe et par membre, dans six fichiers séparés.
- La densité de dépôt est rapportée à la population : 23,78 séquences par 100 millions d'habitants pour la Méditerranée orientale contre 0,15 pour la région africaine, soit un rapport de 158 pour 1.
- Les 28 références sont toutes appelées dans le texte et aucune n'est orpheline.
- La réserve sur les 178 contigs non attribués est chiffrée et non reléguée en note : médiane de 15 667 pb, aucun n'atteignant le million, donc aucun n'étant un chromosome assemblé. **La fiche formule l'énoncé exact** : « parmi les enregistrements où le réplicon est déclaré, blaNDM est toujours plasmidique », assorti de « l'absence de preuve n'est pas une preuve d'absence ».

### C. Faiblesses méthodologiques
- **Deux générations de résultats coexistent dans les fichiers publiés.** `results/tests_association.csv` et `results/synthese.json` portent un test dégroupé sur 35 séquences avec p = 0,206, tandis que `results/tests_par_unite.csv` et `results/synthese_approfondie.json` portent le test courant sur 34 séquences avec p = 0,249. La fiche ne cite que le second. Un lecteur qui ouvre le premier fichier trouve une valeur dont la page ne parle pas. Ce n'est pas une affirmation fausse, c'est un reliquat.
- L'année de prélèvement n'est renseignée que pour 20,3 % des séquences de NDM et 22,0 % de celles d'OXA-48-like. La fiche publie ces taux, mais toute lecture temporelle en est privée de fait, ce qui n'est pas dit.
- Le périmètre géographique dépend des régions de l'OMS, dont l'hétérogénéité interne n'est pas discutée : « autres régions » agrège des situations épidémiologiques très différentes.

### D. Formulations imprécises ou excessives
- Le bandeau de résumé écrit « 707 enregistrements localisent blaNDM : tous sur un plasmide, aucun sur un chromosome », sans la restriction aux réplicons déclarés que le corps de la fiche énonce pourtant avec soin. Le bandeau devrait porter la même restriction que le texte.
- Le bandeau écrit « p = 0,011 pour l'association variante–région de NDM, toutes séquences conservées ». La mention est exacte pour le test de permutation, mais « toutes séquences conservées » désigne les 371 séquences du test, non les 533 de la famille. La nuance mérite un mot.
- NCBI employé sans développement à sa première occurrence.

### E. Corrections scientifiques nécessaires
1. Retirer ou régénérer `results/tests_association.csv` et la section correspondante de `results/synthese.json`, afin qu'un seul jeu de tests soit publié.
2. Porter dans le bandeau la restriction « parmi les réplicons déclarés ».
3. Préciser dans le bandeau que les 371 séquences sont celles retenues pour le test.
4. Énoncer que la faible complétude de l'année interdit toute lecture temporelle.

### F. Éléments impossibles à vérifier
- La fraîcheur des enregistrements NCBI : les accessions et les requêtes sont consignées, mais le contenu de la base a pu évoluer depuis l'extraction.
- L'exactitude des métadonnées de dépôt elles-mêmes, qui relève des déposants — c'est d'ailleurs l'objet du travail.

### G. Amélioration des objectifs et de la structure
L'objectif général est déjà bien construit, en deux volets. Un troisième objectif spécifique gagnerait à être explicite : produire un protocole de contrôle réutilisable, ce que le travail fait réellement et que la section 8 mentionne sans l'avoir annoncé comme objectif.

### H. Priorité : **moyenne** — aucune correction d'intégrité ; des mises au net.

---

## Projet 09 — Besoin thérapeutique et disponibilité réglementaire des antibiotiques de recours

### A. Évaluation scientifique générale
Travail original, sur une question réelle et peu traitée, avec un appariement besoin / offre construit à partir de la littérature et référencé ligne à ligne. **Mais il porte dans son titre une imprécision de dénombrement qui doit être corrigée en priorité.**

### B. Points scientifiquement solides
- **L'appariement phénotype → molécules requises et molécules d'appoint est construit à partir de la littérature, chaque ligne portant les identifiants PubMed des travaux qui la fondent** (`scripts/panel.py`). C'est la pièce maîtresse du projet et elle est traçable.
- Les sept phénotypes sont définis en toutes lettres dans le texte, et retenus parmi ceux que la littérature documente en Afrique de l'Ouest.
- Le critère d'inscription est opérationnalisé sans ambiguïté : une occurrence n'est comptée que si une forme galénique et un dosage figurent dans une fenêtre de deux lignes.
- Recalcul confirmé : 14 pays analysés, Togo sans liste retrouvée, Mauritanie écartée, 40 molécules, année médiane des listes 2021, 7 phénotypes × 14 pays = 98 lignes de couverture.
- Contraste d'usage confirmé : 85,7 % pour la première ligne, 72,4 % pour le large spectre, 27,6 % pour les recours contre les BLSE, 5,4 % pour les recours contre les carbapénémases.
- **Les sources écartées sont déclarées et motivées** : le registre ghanéen a été sollicité deux fois et s'est révélé injoignable, et la fiche le signale « plutôt que passé sous silence ».
- Le code ATC est utilisé en vérification *a posteriori*, avec un commentaire de code expliquant honnêtement pourquoi la classe ne peut pas être énumérée : le moteur de recherche du registre n'interroge que le nom du produit.
- Le caveat nigérian figure en section 9 : un seul registre a pu être interrogé, la lecture « ne vaut donc, strictement, que pour un pays ».
- Les 15 références citées sont exactes et parfaitement ajustées au sujet — AWaRe (31782385), disponibilité des antibiotiques dans 20 pays à revenu faible ou intermédiaire (32132752), liens entre registres et listes de médicaments essentiels (39780996), accès communautaire dans six pays (33713630).

### C. Faiblesses méthodologiques

**Le point obligatoire de cet audit. Les 8 884 ne sont pas ce que le titre affirme.**

Reconstitution indépendante à partir de `data/nafdac_brut.json` et de `scripts/fetch_data.py` :

| Niveau | Effectif | Ce que c'est |
|---|---|---|
| `recordsTotal` de l'interface NAFDAC, identique pour les 67 termes interrogés | **8 884** | le nombre total d'enregistrements de la base Greenbook, **toutes classes thérapeutiques confondues** |
| Somme des `recordsFiltered` sur les 67 termes | 1 411 | occurrences renvoyées par les requêtes, un produit pouvant être compté sous plusieurs termes |
| Produits distincts renvoyés par au moins un terme | **1 132** | dont 278 renvoyés par plusieurs termes |
| Produits retenus par molécule après filtres de catégorie, de voie systémique et d'exigence des composants | **1 029** | somme des comptages par molécule du panel |
| Dont actifs | 604 | statut `Active` |
| Dont portant un code ATC d'anti-infectieux | 980 | contrôle *a posteriori* |

Le script lui-même nomme correctement la grandeur : `produits_dans_la_base`. La fiche l'énonce correctement une fois, en section Méthodes : « Il recense 8 884 produits ». **Mais le titre, le sous-titre du bandeau, les métadonnées structurées et le bloc de citation écrivent tous « analyse transversale de 14 listes nationales de médicaments essentiels et de 8 884 autorisations de mise sur le marché ».** Le travail n'a pas analysé 8 884 autorisations : il a interrogé un registre qui en compte 8 884, en a extrait 1 132 produits distincts et en a retenu 1 029 pour le panel. L'écart est d'un facteur neuf, et il est dans le titre.

**Autres faiblesses :**
- Les 1 029 produits sont une **somme de comptages par molécule**, non un nombre de produits distincts : une association comme l'amoxicilline-clavulanate peut être comptée sous deux molécules du panel. La fiche ne le précise pas.
- **Les absences reposent sur l'exhaustivité des 67 termes de recherche.** Les neuf molécules déclarées introuvables le sont parce qu'aucun des termes ne les a retrouvées ; un nom de marque non prévu produirait un faux négatif. La limite n'est pas énoncée.
- Une incohérence mineure : le titre annonce 14 listes, la métadonnée de description en annonce 15. Le texte dit « 15 listes (14 exploitables) », ce qui est la formulation juste.
- Le caveat nigérian est en section 9 mais absent du résumé et de la conclusion, là où il conditionne pourtant la lecture.
- L'inscription, l'autorisation de mise sur le marché et la disponibilité physique et financière sont trois notions distinctes. Le travail les manipule correctement mais l'objectif général ne les distingue pas.

### D. Formulations imprécises ou excessives
- « analyse transversale de … 8 884 autorisations de mise sur le marché » : à corriger, voir ci-dessus.
- « Les résultats ont été confrontés aux 8 884 produits du registre nigérian » : la confrontation s'est faite au registre par requêtes, non aux 8 884 enregistrements un à un.
- « Un antibiogramme n'a de valeur que s'il existe une molécule à prescrire derrière » : sentence rhétorique, à reformuler en énoncé vérifiable.
- Les sigles SARM, ERV, ABRC et PADR apparaissent d'abord dans des tableaux, avant d'avoir été reliés aux dénominations complètes données en section 5.

### E. Corrections scientifiques nécessaires
1. **Réécrire le titre, le bandeau, les métadonnées et le bloc de citation** pour qu'ils portent le dénombrement exact. Proposition : « … analyse transversale de 14 listes nationales de médicaments essentiels et d'un registre national de 8 884 autorisations de mise sur le marché ». La formule décrit le registre interrogé sans prétendre avoir analysé chaque enregistrement.
2. Publier la chaîne 8 884 → 1 132 → 1 029 en section Méthodes, sous forme de tableau.
3. Préciser que les 1 029 sont une somme par molécule, avec double comptage possible des associations.
4. Ajouter en Limites que les absences dépendent de l'exhaustivité des 67 termes de recherche.
5. Harmoniser 14 / 15 listes entre le titre et les métadonnées.
6. Porter le caveat nigérian au résumé et à la conclusion.
7. Distinguer les trois notions dans l'objectif général.
8. Relier les quatre sigles de phénotypes à leur dénomination complète avant le premier tableau.

### F. Éléments impossibles à vérifier
- L'exhaustivité et la mise à jour du registre NAFDAC lui-même.
- L'exactitude des listes nationales transcrites par reconnaissance optique : la fiche distingue l'origine « texte » de l'origine « ocr » dans ses données, et enregistre des témoins retrouvés par liste, ce qui est le bon dispositif de contrôle, mais la transcription reste perfectible.
- La disponibilité physique et financière réelle, que ni une liste ni un registre ne mesurent — la fiche le dit.

### G. Amélioration des objectifs et de la structure
Objectif général proposé : « Mesurer l'écart entre le besoin thérapeutique documenté pour sept phénotypes de résistance et l'offre que rendent possible deux instruments réglementaires distincts — l'inscription aux listes nationales de médicaments essentiels et l'autorisation de mise sur le marché —, en distinguant ces deux notions de la disponibilité physique et financière, qui n'est pas mesurée ici. »

### H. Priorité : **critique** sur le dénombrement du titre, **élevée** sur le reste.

---

# Synthèse transversale

## Classement par maturité scientifique

| Rang | Projet | Maturité | Justification |
|---|---|---|---|
| 1 | **08 — Carbapénémases** | **Publiable après mises au net** | Chaîne de données intégralement reconstituée et exacte. Traitement de la non-indépendance de niveau professionnel : quatre traitements comparés, effet de grappe mesuré, test valide identifié et justifié. Un résultat non concluant assumé. Méthodes citées = méthodes employées. |
| 2 | **09 — Accès aux antibiotiques** | **Solide, titre à corriger** | Question originale, appariement besoin/offre référencé ligne à ligne, sources écartées déclarées. Mais un dénombrement d'un facteur neuf dans le titre. |
| 3 | **07 — Génomique évolutive** | **Irréprochable dans son registre** | Ne revendique rien, donc ne surévalue rien. Le cadrage « ce que cette collaboration n'est pas » est exemplaire. Rien à vérifier, car rien n'est affirmé. |
| 4 | **06 — Santé publique** | **Correct, deux précautions manquantes** | Résultat phare recalculé et confirmé. Attribution des sources exacte. Manquent la nature estimée de la couverture et la portée de l'écart DTC3/rougeole. |
| 5 | **05 — Mémoire de licence** | **Travail réel, cadrage à resserrer** | Seul travail sur patients. Cohérence interne vérifiée, figure bien scriptée. Mais trois pathologies confondues sans le dire, multiplicité non corrigée, visée causale suggérée par un plan transversal. |
| 6 | **03 — Pipeline Python/SQL** | **Bonne démonstration** | Doctrine d'audit de données juste et appliquée. Sa meilleure démonstration reste invisible. |
| 7 | **04 — Intervalles de Wilson** | **Bonne démonstration** | Choix méthodologique justifié, message pédagogique juste. Limite de validité non énoncée. |
| 8 | **02 — Contrôle qualité de séquences** | **Démonstration correcte** | Reproductibilité soignée. Quatre opérations de nature différente présentées sur le même plan. |
| 9 | **01 — Chaîne de l'antibiogramme** | **Démonstration élémentaire** | Honnête et bornée, mais sans question de recherche et sans le dire. |

## Ce que cet audit établit

1. **Aucune fabrication n'a été détectée**, sur aucun des neuf projets. Les 47 identifiants PubMed du portfolio ont été contrôlés un à un auprès du NCBI : tous existent, et tous portent un titre pertinent au propos qui les cite.
2. **Les méthodes citées sont les méthodes employées.** Vérifié ligne à ligne pour le projet 08, le plus exposé.
3. **Les reconnaissances d'échec sont présentes** : un registre injoignable déclaré, un test non concluant assumé, des données individuelles déclarées non vérifiables, une absence de preuve distinguée d'une preuve d'absence.
4. **Une seule imprécision de dénombrement est consequente** : les 8 884 du titre du projet 09.
5. **Deux précautions d'interprétation manquent** au projet 06 et **trois limites** au projet 05.
6. **Mon propre audit technique comportait une erreur**, rétractée en tête de ce document.

## Ordre de correction recommandé

| Priorité | Objet |
|---|---|
| **Critique** | Projet 09 — dénombrement du titre, du bandeau, des métadonnées et de la citation ; publication de la chaîne 8 884 → 1 132 → 1 029 |
| **Élevée** | Projet 05 — trois limites manquantes et objectif général ; projet 06 — deux précautions d'interprétation ; projet 09 — caveat nigérian au résumé et en conclusion |
| **Moyenne** | Projet 08 — reliquat de résultats, restrictions du bandeau ; projets 02, 03, 04 — séparation des registres et limites de validité ; appels bibliographiques sur 01 à 06 |
| **Faible** | Projet 01 — cadrage de la nature de l'exercice ; projet 05 — lien vers le script central ; développement des sigles |

---

**Aucune réécriture n'a été engagée. J'attends votre validation.**
