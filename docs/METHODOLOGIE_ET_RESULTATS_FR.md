# Méthodologie et résultats détaillés — portfolio SINGBO

## Périmètre et principe de traçabilité

Ce document résume les méthodes décrites dans les fiches publiques et les résultats présents dans les fichiers livrés. Les scripts sont inclus dans les huit dossiers de projets et peuvent être exécutés avec Python standard, à l'exception des projets 01 et 02, qui requièrent des outils de phylogénie externes nommés dans leurs fiches.

Les projets se répartissent en deux ensembles qu'il importe de ne pas confondre. Les jeux des **projets 06 à 09 sont synthétiques** : leurs résultats sont des sorties de calcul sur une fixture, non des estimations de fréquence clinique ou de surveillance réelle. Les **projets 01 à 05 portent sur des données réelles** : collaboration de recherche en cours sans résultat publié (01), dépôts de séquences publics (02), résultats agrégés d'un mémoire soutenu (03), indicateurs publics d'organisations internationales (04), antibiogrammes de laboratoire et contenu génique issus de BV-BRC (05).

## Projet 01 — Génomique évolutive des transporteurs de manganèse

**Question.** Comment les transporteurs de manganèse ont-ils évolué chez les bactéries lactiques, et que révèle leur distribution sur l'adaptation de ces bactéries à leur niche ?

**Nature des travaux.** Collaboration de recherche en cours avec une équipe de l'INRS (Québec, Canada). **Les travaux ne sont pas publiés et la fiche ne porte aucun résultat chiffré.** Elle expose la question, le cadre, les méthodes employées et les tâches réalisées.

**Méthodes employées.** Phylogénomique, génomique comparative, criblage métagénomique et modélisation structurale.

**Interprétation.** Aucune. Une fiche sans résultat ne permet aucune interprétation, et c'est délibéré : publier un résultat partiel d'un travail collaboratif non achevé engagerait l'équipe qui le conduit.

## Projet 02 — Épidémiologie génomique des carbapénémases NDM et OXA-48-like

**Question.** Que les dépôts publics de séquences permettent-ils d'établir sur la diversité allélique, le contexte génétique et la distribution des carbapénémases NDM et OXA-48-like — et que ne permettent-ils pas d'établir ?

**Nature des données.** Données réelles publiques, téléchargées du NCBI.

**Chaîne de données.** 1 797 enregistrements téléchargés ; 1 138 retenus après filtre de séquence codante unique de 700 à 900 paires de bases ; 747 retenus après attribution de famille — 533 pour NDM et 214 pour OXA-48-like, 391 enregistrements étant hors périmètre. En parallèle, 955 enregistrements génomiques longs portent les mêmes allèles : 885 pour NDM, dont 707 plasmides et 178 contigs, et 70 pour OXA-48-like, dont 52 plasmides, 1 chromosome et 17 contigs.

**Nomenclature.** Sur les 747 séquences, 687 portent une annotation de déposant exacte, soit 92,0 %. Deux annotations sont corrigées et deux séquences non nommées reçoivent un nom du catalogue de référence, ce qui porte à 691, soit 92,5 %, la part des noms établis avec exactitude. Treize protéines complètes restent sans correspondance exacte dans le catalogue.

**Tests d'association.** Quatre traitements de l'association variante–région sont publiés. Les trois premiers figurent dans `results/tests_par_unite.csv`, le quatrième dans `results/robustesse_lots.json`. Sans correction : 371 séquences, χ² = 73,68, p = 3,8 × 10⁻¹⁵, V de Cramér = 0,446. Par protéotype × pays × année : 34 séquences, χ² = 2,78, p = 0,249, V = 0,286. Une séquence par lot de soumission : 69 séquences, χ² = 7,91, p = 0,048, V = 0,338. Permutation du label entre lots de soumission, 20 000 tirages, graine 2027, sur 60 lots : 371 séquences, χ² = 73,68, p = 0,01075 — arrondi à 0,011 dans la fiche —, V = 0,446 (`results/robustesse_lots.json`). Ce dernier traitement est celui retenu, annoncé d'avance. Pour OXA-48-like, p = 0,0821 : aucune association n'est établie, et la fiche le dit.

**Redondance mesurée.** Corrélation intra-classe de 0,505 pour NDM, effet de grappe de 2,43, soit 219 observations effectives sur 371 ; 0,975 pour OXA-48-like, effet de grappe de 2,73, soit 78,3 observations effectives.

**Phylogénie.** Modèle LG + Γ sur les protéines, GTR + Γ guidé par les codons sur l'ADN, FastTree 2, 100 à 200 rééchantillonnages.

**Deux jeux de tests.** `scripts/analyse.py` teste sur les annotations des déposants et produit `results/tests_association.csv` et `results/synthese.json` ; `scripts/approfondir.py` intervient après l'étape de nomenclature et teste sur les noms confirmés par le catalogue, produisant `results/tests_par_unite.csv` et `results/synthese_approfondie.json`. Les écarts d'effectif — 375 contre 371, 35 contre 34 — viennent de la correction de nomenclature. Les valeurs rapportées dans la fiche sont celles du second jeu.

**Interprétation.** Les dépôts publics établissent le support génétique des deux gènes, leur circulation entre espèces et leur nomenclature. Ils n'établissent pas leur distribution géographique : à population égale, la densité de dépôt varie d'un facteur considérable entre pays, ce qui mesure la capacité de séquençage avant la circulation des souches. L'année de prélèvement n'est renseignée que pour 20,3 % des séquences de NDM et 22,0 % de celles d'OXA-48-like, ce qui interdit toute lecture temporelle. Aucun modèle d'évolution ne hiérarchise les variantes de NDM, parce que 86 % de la variation observée n'est portée que par une seule séquence.

## Projet 03 — Mémoire : biomarqueurs inflammatoires et dysfonctionnement prostatique

**Question.** Les marqueurs biologiques associés à l'inflammation varient-ils selon le niveau de PSA total chez des patients présentant des troubles prostatiques ?

**Nature des données.** Données réelles, rapportées sous forme agrégée uniquement. Le mémoire porte sur 81 patients âgés de 40 ans et plus au CHUD Ouémé-Plateau : 61 dossiers rétrospectifs (1er janvier 2023 – 20 mars 2024) et 20 participants prospectifs (25 mars – 22 juin 2024), ces derniers suivis en dialyse. Les données individuelles ne sont pas publiées, par confidentialité.

**Méthodes rapportées.** Dosage du PSA total, de la CRP et numération formule sanguine. Résultats présentés en moyenne ± erreur standard de la moyenne, comparaison par test de Mann–Whitney, seuil de signification de 5 %. Aucune mesure de cytokines n'est rapportée.

**Résultats rapportés.** 69 patients (85,2 %) à PSA normal, 12 (14,8 %) à PSA anormal. Lymphocytes : 2,12 contre 1,87 G/L, différence significative au seuil de 5 %. Leucocytes (5,61 contre 5,39), neutrophiles (2,94 contre 2,73) et CRP (4,48 contre 4,61) : aucune différence significative. La figure est produite par `tools/make_figures.py`, fonction `project_05()`, à partir de ces valeurs agrégées.

**Interprétation.** Une différence de moyenne lymphocytaire d'environ 0,25 G/L est une association d'amplitude modeste. Quatre marqueurs sont comparés sans correction pour comparaisons multiples : avec quatre tests indépendants au seuil de 5 %, la probabilité d'au moins un résultat significatif par le seul effet du hasard avoisine 18 %. L'absence de confirmation histologique fait que la population confond hypertrophie bénigne, prostatite et cancer. Le plan transversal établit une association, non une implication causale. Les moyennes, erreurs standards et valeurs de p ne sont pas vérifiables de façon indépendante, les données individuelles n'étant pas publiées.

## Projet 04 — Indicateurs de santé publique au Bénin (2000–2024)

**Question.** Comment ont évolué l'incidence du paludisme, la mortalité des moins de cinq ans et la couverture vaccinale au Bénin, comparativement à quatre pays voisins et à l'Afrique subsaharienne ?

**Nature des données.** Données réelles publiques. API de la Banque mondiale, indicateurs SH.MLR.INCD.P3, SH.DYN.MORT, SH.IMM.IDPT et SH.IMM.MEAS. La Banque mondiale diffuse ces estimations sans les produire : les producteurs sont l'OMS (incidence du paludisme, Rapport mondial sur le paludisme), l'IGME (mortalité des moins de cinq ans) et l'OMS conjointement avec l'UNICEF (couverture vaccinale, estimations WUENIC). Extraction du 27 octobre 2026 : 600 valeurs, 6 zones, 25 années, aucune valeur manquante.

**Méthode.** `scripts/fetch_data.py` télécharge les séries et les enregistre dans `data/indicateurs_bm.csv` ; `scripts/analyse.py` produit le tableau de synthèse et trois figures. Indicateurs dérivés : variation 2000–2024, variation annuelle moyenne 2015–2024 par pente d'une régression log-linéaire, rapport Bénin / Afrique subsaharienne.

**Résultats.** La couverture vaccinale estimée contre la rougeole au Bénin passe de 70 % en 2000 à un maximum de 74 % en 2012, puis recule : 68 % en 2016, 58 % en 2019, 54 % en 2020, 52 % en 2022 et 2023, 44 % en 2024. L'incidence du paludisme et la mortalité des moins de cinq ans reculent sur la même période.

**Interprétation.** Deux précautions conditionnent la lecture. La couverture vaccinale est une estimation modélisée réconciliant données administratives et enquêtes, non un décompte d'enfants vaccinés : une variation annuelle peut refléter une révision des sources ou du modèle autant qu'un changement réel. L'écart entre couverture DTC3 et couverture rougeole est un signal descriptif agrégé au niveau national, qui ne suit aucun enfant d'une dose à l'autre et ne mesure donc aucun abandon individuel du calendrier vaccinal. L'analyse est descriptive et écologique ; elle n'établit aucune causalité et aucune série n'est accompagnée d'un intervalle d'incertitude dans l'interface interrogée.

## Projet 05 — Prédire la résistance aux carbapénèmes depuis le génotype

**Question.** Dans quelle mesure le contenu en gènes de résistance d'un génome de *Klebsiella pneumoniae* permet-il de prédire son phénotype vis-à-vis des carbapénèmes, et quelle part de la performance observée disparaît lorsque l'évaluation interdit à une même lignée clonale, puis à un même lot de soumission, de figurer simultanément à l'apprentissage et au test ?

**Nature des données.** Données réelles publiques. BV-BRC, interrogé le 27 décembre 2026 : 21 629 mesures de sensibilité sur 9 099 génomes, restreintes à celles dont l'origine déclarée est une méthode de laboratoire, à l'exclusion des concentrations minimales inhibitrices prédites par un modèle computationnel. Après exclusions documentées, 2 498 génomes sont analysés, répartis en 466 types de séquence MLST et décrits par 120 gènes de résistance. Les empreintes SHA-256 des fichiers téléchargés sont publiées dans `data/sources.json`.

**Méthode.** Cinq modèles sur les variables de présence de gènes — témoin au hasard stratifié, régression logistique, forêt aléatoire, SVM à noyau radial, gradient boosté — évalués sur les mêmes génomes sous trois contraintes : validation croisée stratifiée à cinq plis tirés au hasard, puis sous contrainte de groupe interdisant à un type MLST d'apparaître des deux côtés, puis sous la même contrainte appliquée au lot de soumission qui a déposé le génome. Les intervalles de confiance sont obtenus par rééchantillonnage des groupes et non des génomes. Un troisième protocole apprend sur toutes les lignées sauf une et teste sur cette lignée seule. Deux modèles supplémentaires sont entraînés sur les représentations d'ESM-2. Un autoencodeur variationnel modélise la distribution de ces représentations. L'interprétation repose sur les valeurs de Shapley calculées hors échantillon, pli par pli, l'importance par permutation agrégée sur les cinq plis, la calibration et l'analyse des erreurs par génotype. Un dernier volet prédit la provenance de l'isolat depuis le seul contenu en gènes, comme diagnostic de confusion.

**Résultats.** Sous découpage aléatoire, 87,0 % des génomes de test appartiennent à un type MLST déjà vu à l'apprentissage, et le gradient boosté atteint 0,9697 d'aire sous la courbe ROC au méropénème. Sous découpage groupé, ce recouvrement tombe à 0,0 % et la mesure à 0,9476 ; la perte va de 0,011 à 0,036 selon l'antibiotique. La performance diminue fortement au troisième protocole : 0,4837 sur ST2096 au méropénème, contre 0,8904 sur ST15 à l'ertapénème. Sous groupement par lot de soumission, la mesure descend à 0,8915, soit une perte de 0,0782, 3,5 fois celle du groupement clonal ; l'intervalle à 95 % y atteint 0,841–0,973, le jeu ne comptant que 22 lots. Sur quinze plis appariés, les représentations ESM-2 ajoutées à la présence de gènes font gagner 0,0164 au perceptron multicouche et perdre 0,0122 à la régression logistique sur l'ensemble du jeu, et gagnent 0,079 sur le sous-ensemble des porteurs de `blaOXA`, là où le nom de gène confond OXA-48 et OXA-1. Le contenu en gènes prédit le pays d'origine avec une exactitude équilibrée de 0,73 sous groupement clonal, contre 0,16 pour le témoin au hasard, alors que la part de résistants varie de 1,9 % à 86,3 % selon le pays et de 0,0 % à 99,0 % selon le lot. Le score de Brier vaut 0,0747 contre 0,2467 pour le taux de base. L'autoencodeur variationnel ne recopie pas son jeu d'apprentissage, mais ses échantillons tombent à 3,6 fois la distance qui sépare deux protéines réelles voisines.

**Interprétation.** La surestimation imputable à la parenté clonale est réelle mais modeste : le lien entre portage d'une carbapénémase et résistance franchit les frontières de clones. Celle qu'introduit le lot de soumission est plus lourde, et elle ne se réduit pas à de la parenté biologique : une partie de ce que le modèle exploite tient à l'origine du génome plutôt qu'à son contenu, ce que confirme la prédictibilité du pays sous groupement clonal. Ce qui ne les franchit pas, c'est la discrimination à l'intérieur d'une lignée, où le contenu en gènes est quasi constant tandis que le phénotype varie. Le jeu analysé compte 55,7 % de souches résistantes contre 38,6 % parmi celles qu'il a fallu écarter faute d'annotation : aucune prévalence ne peut en être tirée. Le volet génératif documente un échec, imputable au rapport entre 447 exemples et 1 280 dimensions, et non à l'architecture. Aucune séquence d'acides aminés n'est produite et aucune optimisation dirigée n'est effectuée.

## Projet 06 — Résistance aux antimicrobiens

**Question.** Comment calculer des résumés descriptifs par organisme et antibiotique tout en gardant séparées les catégories S, I et R ?

**Outils.** Python 3 standard (`csv`, `collections`, `pathlib`), CSV et SVG généré directement. Le script livré n’utilise pas pandas ni Matplotlib.

**Étapes exécutées.** Lecture du CSV ; vérification des quatre champs obligatoires ; conversion des champs en chaînes et retrait des espaces ; passage des résultats en majuscules ; contrôle des catégories S/I/R ; arrêt si doublons dans la clé isolat-organisme-antibiotique ; calcul des nombres S/I/R et de la proportion R ; export des tableaux et de la figure.

**Résultats observés dans le CSV publié.** Le jeu contient 100 observations synthétiques, réparties sur dix couples organisme–antibiotique (10 tests par couple). Les proportions R par groupe sont 20 %, 10 %, 30 %, 10 %, 40 %, 30 %, 40 %, 30 %, 20 % et 50 % (dans l’ordre du CSV de synthèse). Ce sont des résultats de calcul sur la fixture, pas des fréquences cliniques.

**Interprétation.** Le script démontre l’agrégation et le maintien de S/I/R. Il ne peut établir une prévalence sans plan d’échantillonnage, ni harmoniser des référentiels de seuils non documentés. Les catégories doivent correspondre au référentiel et à la méthode de laboratoire d’origine.

## Projet 07 — Contrôle qualité des séquences

**Outils.** Python 3 standard, FASTA, FASTQ, CSV, JSON et SVG. Les scripts n’importent ni Biopython ni pandas.

**Étapes exécutées.** Lecture des enregistrements FASTA ; mesure de longueur ; calcul de la fraction GC ; décompte des bases ambiguës ; scan exploratoire des trois cadres sur le brin direct à partir d’ATG jusqu’à un codon stop TAA/TAG/TGA ; export des métriques.

**Résultats observés.** seq01 : 64 nt, GC 50 %, 0 base ambiguë, ORF candidat 12 nt. seq02 : 63 nt, GC 49,21 %, 0 base ambiguë, aucun ORF détecté. seq03 : 64 nt, GC 42,86 %, 8 bases ambiguës sur 64 (12,5 %), aucun ORF détecté.

**Interprétation.** Le contrôle repère une séquence contenant un taux notable de caractères ambigus et vérifie la génération des métriques. Le scan ORF est volontairement simple ; il n’est pas une annotation, ne cherche pas les ORF inversés et ne permet aucune identification taxonomique ou conclusion sur la résistance.

## Projet 08 — SQL et ETL

**Outils.** Python 3 standard, `sqlite3`, SQL, JSON et SHA-256 pour l’empreinte du fichier source. Le script ne dépend pas de pandas.

**Étapes exécutées.** Lecture de CSV normalisé ; contrôle de schéma ; normalisation des espaces et de la casse ; contrôle des valeurs obligatoires, catégories S/I/R et doublons ; calcul d’empreinte SHA-256 ; génération de données curées, journal de qualité, manifeste de provenance et résumés SQL.

**Résultats observés.** Le CSV synthétique utilisé par le pipeline ETL contient 191 lignes synthétiques, 191 identifiants générés et 2 espèces. L’exécution s’est terminée avec le statut `SUCCESS` et a généré les agrégats SQL, le classement par fonction fenêtre, l’audit de couverture et les rapports. Les requêtes sont reproductibles sur le fichier fourni.

**Interprétation.** L’empreinte permet de reconnaître le fichier utilisé lors d’une exécution, mais ne certifie pas sa provenance biologique. Le moteur testé est SQLite ; une migration vers PostgreSQL, MySQL ou DuckDB demanderait une adaptation et une nouvelle série de tests. La présence d’une dépendance DuckDB dans `requirements.txt` ne signifie pas que le chargeur vérifié a utilisé DuckDB : la sortie d’exécution indique SQLite.

## Projet 09 — Proportions et intervalles de Wilson

**Outils.** Python 3 standard, formule de Wilson implémentée dans le script, CSV/JSON et SVG généré directement.

**Méthode.** Après contrôle de schéma, valeurs manquantes, catégories et doublons isolat–antibiotique, le script calcule pour chaque groupe le nombre de résultats valides S/I/R, le nombre R, R/n et l’intervalle de Wilson à 95 % (z=1,96). La catégorie I reste dans le dénominateur et demeure distincte; cette convention descriptive ne remplace pas le référentiel et la question scientifique applicables.

**Résultats.** Les six groupes contiennent chacun 50 lignes. Les proportions R sont respectivement 32 %, 48 %, 24 %, 60 %, 16 % et 40 %. Les bornes Wilson à 95 % sont calculées à la volée à partir des comptes R et n dans le script et sont exportées dans le CSV. Les résultats sont synthétiques et non cliniques.

**Interprétation.** Les intervalles de Wilson sont adaptés à une proportion binomiale et se comportent mieux que l’approximation normale simple pour de petits n, mais ils ne corrigent ni biais de sélection, ni dépendance entre isolats, ni erreur de classification. Les tendances temporelles ne sont comparables que si les procédures et populations sont suffisamment comparables.

## Artefacts disponibles dans le dépôt public

Les scripts, tableaux CSV, figures et manifestes référencés dans les fiches sont inclus dans le dépôt. Les jeux synthétiques des projets 06 à 09 ne sont ni des données du CHU-MEL ni des données de patients. Aucune fiche du portfolio ne porte de donnée issue du CHU-MEL.

## Contrôles à refaire avant toute analyse de données réelles

1. Conserver le fichier source original en lecture seule et calculer son SHA-256.
2. Noter l’URL, la date de téléchargement, la requête, les conditions d’utilisation, le dictionnaire de données et la version des seuils S/I/R.
3. Documenter les exclusions et leurs raisons, au lieu de les supprimer silencieusement.
4. Définir l’unité d’analyse et vérifier les isolats répétés.
5. Vérifier que les dénominateurs correspondent aux tests réellement effectués.
6. Comparer manuellement un échantillon de lignes source et de lignes curées.
7. Refaire les tests sur les fichiers réels et archiver les versions logicielles.
