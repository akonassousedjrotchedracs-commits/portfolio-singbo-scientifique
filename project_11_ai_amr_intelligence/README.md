# Projet 05 · Prédire la résistance aux carbapénèmes depuis le génotype : évaluation de la généralisation des modèles prédictifs

2 498 génomes de *Klebsiella pneumoniae* rattachés à des antibiogrammes **mesurés en laboratoire**, et non prédits par un autre modèle. Quatre familles de modèles, des représentations issues d'un modèle de langage protéique, un modèle génératif et une analyse d'interprétabilité, évalués sous deux découpages : l'un aléatoire, l'autre interdisant qu'une lignée clonale se retrouve des deux côtés.

**Page du projet :** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_11_ai_amr_intelligence/>

## Contexte

La résistance aux carbapénèmes chez les entérobactéries ferme l'une des dernières lignes thérapeutiques courantes. Le séquençage étant devenu abordable, prédire le phénotype depuis le génotype est un objectif pratique : un génome s'obtient parfois plus vite qu'un antibiogramme complet.

La littérature rapporte régulièrement des exactitudes supérieures à 90 %. Ces chiffres posent une difficulté d'interprétation propre aux populations bactériennes. *K. pneumoniae* est structurée en lignées clonales : des isolats du même type de séquence partagent la quasi-totalité de leur génome, leurs gènes de résistance et souvent leur phénotype. Un découpage aléatoire place ces génomes génétiquement proches de part et d'autre de la frontière entre apprentissage et test ; le modèle n'a plus à généraliser, il lui suffit de reconnaître. Une étude sur *Enterococcus* a montré que des variables apparaissant comme les plus informatives y étaient en réalité corrélées négativement à la résistance, par l'effet de cette structure de population (PMID 39079170).

## Question de recherche

Dans quelle mesure le contenu en gènes de résistance d'un génome permet-il de prédire son phénotype vis-à-vis des carbapénèmes, et quelle part de la performance observée disparaît lorsque l'évaluation interdit à une même lignée clonale de figurer simultanément à l'apprentissage et au test ?

Trois questions secondaires : les représentations d'un modèle de langage protéique apportent-elles une information que le nom de gène ne porte pas ? Un modèle génératif peut-il apprendre la distribution de ces représentations sur un jeu de cette taille ? Et sur quoi le modèle s'appuie-t-il réellement ?

## Données

Les antibiogrammes proviennent de **BV-BRC** (PMID 36350631). Une distinction y est décisive : la base contient à la fois des mesures de laboratoire et des concentrations minimales inhibitrices *prédites par un modèle computationnel*. Entraîner un classifieur sur ces dernières reviendrait à apprendre les prédictions d'un autre modèle. **Seules les mesures dont l'origine déclarée est une méthode de laboratoire sont retenues.**

| Étape | Génomes | Motif |
|---|---|---|
| Génomes avec un antibiogramme de laboratoire | 9 099 | — |
| Retrait des génomes marqués retirés par la base | −1 | statut « Deprecated » |
| Retrait des génomes sans type MLST | −162 | l'évaluation groupée par lignée devient impossible |
| Retrait des génomes sans gène annoté par AMRFinderPlus | −3 923 | annotation absente (PMID 34135355) |
| **Génomes analysés** | **2 498** | 466 types MLST, 221 gènes observés dont 120 retenus |

### Le biais d'exclusion, chiffré

Un génome sans annotation AMRFinderPlus n'est pas un génome dépourvu de gènes de résistance : vérification faite, ces génomes portent des annotations CARD, ARDB ou PATRIC — c'est le pipeline AMRFinderPlus qui n'a pas été exécuté sur eux. Leur attribuer un vecteur vide reviendrait à fabriquer une donnée. Ils sont donc écartés, mais **l'exclusion n'est pas neutre** :

| Ensemble | Génomes | Résistants au méropénème | Part |
|---|---|---|---|
| Retenus dans l'analyse | 2 498 | 1 333 | **55,7 %** |
| Écartés faute d'annotation | 4 002 | 1 399 | **38,6 %** |

Dix-sept points d'écart. **Aucune proportion calculée dans ce projet ne mesure la prévalence de la résistance dans une population réelle.**

Seconde perte : 6 939 mesures (32,1 %) portent une valeur de concentration mais aucune lecture S/I/R. Les interpréter supposerait d'appliquer une grille de concentrations critiques, choix méthodologique non fait ici.

## Résultats principaux

### Ce que retire l'évaluation groupée

Aire sous la courbe ROC, moyenne de cinq répétitions, méropénème (n = 2 392 ; 1 333 R, 1 059 S ; 451 types MLST) :

| Modèle | Découpage aléatoire | Découpage groupé | Perte |
|---|---|---|---|
| Hasard stratifié (témoin) | 0,4961 | 0,4980 | — |
| Régression logistique | 0,9606 | 0,9425 | 0,0181 |
| SVM à noyau radial | 0,9593 | 0,9404 | 0,0189 |
| Forêt aléatoire | 0,9661 | 0,9527 | 0,0134 |
| Gradient boosté | 0,9697 | 0,9476 | 0,0221 |
| *Recouvrement des types MLST* | *87,0 %* | *0,0 %* | — |

Ertapénème : 0,9855 → 0,9741. Imipénème : 0,9268 → 0,8905.

**La surestimation liée à la parenté clonale est réelle mais modeste.** Le lien entre portage d'une carbapénémase et résistance est assez direct pour franchir les frontières de clones. C'est l'inverse de ce que la mise en garde initiale laissait craindre, et le résultat est rapporté tel quel.

### Un troisième régime : grouper par lot de soumission

Les 2 498 génomes retenus proviennent de 22 lots de soumission seulement, et **73,4 % des types MLST n'existent que dans un seul lot**. Interdire à un type MLST de traverser la frontière laisse donc passer des génomes du même lot de part et d'autre. Un lot réunit des isolats séquencés, assemblés et annotés par la même équipe : leur ressemblance n'est pas entièrement biologique.

Même cible, trois régimes, script distinct avec ses propres définitions de modèles (les deux premières colonnes y sont recalculées pour rester comparables à la troisième) :

| Modèle | Aléatoire | Groupé par lignée | Groupé par lot |
|---|---|---|---|
| Hasard stratifié (témoin) | 0,4961 | 0,4980 | 0,5015 |
| Régression logistique | 0,9642 | 0,9474 | 0,9002 |
| Forêt aléatoire | 0,9661 | 0,9527 | 0,9231 |
| Gradient boosté | 0,9697 | 0,9476 | **0,8915** |
| *Intervalle à 95 %, gradient boosté* | *0,961–0,975* | *0,926–0,974* | *0,841–0,973* |

Les intervalles sont obtenus par rééchantillonnage des **groupes**, non des génomes : tirer des génomes un à un traiterait les 191 isolats de ST2096 comme 191 informations indépendantes.

**Passer au groupement par lot coûte 0,0782, soit 3,5 fois la perte due au groupement clonal.** Avec 21 lots seulement, les trois intervalles se recouvrent : ce qui est établi, c'est l'ordre des trois moyennes et sa reproduction sur cinq répétitions, non la valeur exacte de chaque perte.

### Ce que le génotype sait de la provenance

Si le modèle lit l'origine du génome plutôt que son contenu, l'origine doit être prédictible depuis ce contenu. L'hôte ne peut pas être traité : les 2 400 génomes qui le renseignent portent tous la même valeur, *Homo sapiens*. Le pays est renseigné à 99,2 %, pour six classes dépassant 40 génomes.

Exactitude équilibrée, six classes, 2 160 génomes, moyenne de trois répétitions :

| Modèle | Aléatoire | Groupé par lignée | Groupé par lot |
|---|---|---|---|
| Hasard stratifié (témoin) | 0,1726 | 0,1637 | 0,1269 |
| Régression logistique | 0,7983 | **0,7283** | 0,3842 |
| Forêt aléatoire | 0,8039 | 0,7120 | 0,3752 |
| *Pays du test vu à l'apprentissage* | *100 %* | *100 %* | *88,6 %* |

**Sous groupement clonal, le contenu en gènes prédit le pays à 0,73 contre 0,16 au hasard.** Or la part de résistants au méropénème va de 1,9 % à la Barbade à 86,3 % en Arabie saoudite, et de 0,0 % à 99,0 % selon le lot de soumission. Un modèle qui lit la provenance dispose d'un raccourci vers le phénotype qui ne tient à aucun mécanisme.

La chute sous groupement par lot tient en partie à la structure du jeu : sur les 19 lots portant un pays connu, 18 n'en contiennent qu'un seul, et 11,4 % des génomes de test se voient demander une classe jamais vue.

L'année n'est renseignée que pour 1 056 génomes (42,3 %) et deux lots en portent 886. Sous groupement par lot, le témoin au hasard (0,2923) dépasse la forêt aléatoire (0,2012) : aucune conclusion n'est tirée de cette cible.

Ce volet mesure une propriété du jeu de données, pas une capacité utile. Il n'établit pas que le modèle *utilise* la géographie, seulement que l'information lui reste disponible sous les protocoles usuels.

### Performance sous évaluation spécifique aux lignées

Apprentissage sur toutes les lignées sauf une, test sur cette lignée seule, gradient boosté :

| Antibiotique | Clone | R | S | ROC AUC |
|---|---|---|---|---|
| Méropénème | ST2096 | 191 | 23 | **0,4837** |
| Méropénème | ST11 | 135 | 51 | 0,7690 |
| Imipénème | ST2096 | 100 | 65 | 0,6176 |
| Imipénème | ST11 | 115 | 27 | 0,7256 |
| Ertapénème | ST11 | 108 | 29 | 0,9358 |
| Ertapénème | ST307 | 31 | 42 | 0,9086 |
| Ertapénème | ST15 | 20 | 26 | 0,8904 |

Les clones dont la classe minoritaire compte moins de vingt isolats sont exclus de ce tableau : ST258, la lignée la plus nombreuse, n'y figure pas, car sur 318 isolats testés au méropénème **316 sont résistants et 2 sensibles**, et une aire sous la courbe calculée sur deux cas est dépourvue de sens.

**Le modèle distingue correctement les phénotypes au sein de certaines lignées clonales ; au sein d'autres, sa performance rejoint le hasard.** À l'intérieur d'un clone, le contenu en gènes est quasi constant tandis que le phénotype varie.

### Les représentations ESM-2

Modèle de langage protéique de 650 millions de paramètres (PMID 36927031). Découpage groupé, méropénème, **jeu commun de 2 389 génomes** — soit trois de moins que le pilier 1, parce que trois génomes (`573.98292`, `573.98320`, `573.99113`) n'ont aucune enzyme de résistance retenue par le tri et donc aucune représentation à moyenner. Les trois jeux de variables portent sur exactement les mêmes génomes et les mêmes plis :

| Variables | Régression logistique | Perceptron multicouche |
|---|---|---|
| Présence de gènes (120 variables) | 0,9461 | 0,9302 |
| Représentations ESM-2 (1 280 variables) | 0,9366 | 0,9397 |
| Les deux ensemble | 0,9286 | 0,9551 |

Comparer deux colonnes de moyennes ne dit pas si l'écart tient. Les jeux ont donc été confrontés **sur des plis strictement identiques**, trois répétitions de cinq plis groupés, soit quinze différences appariées :

| Modèle | Comparaison | Différence moyenne | Plis favorables | p |
|---|---|---|---|---|
| Régression logistique | ESM-2 moins gènes | −0,0041 | 7 / 15 | 0,52 |
| Régression logistique | Les deux moins gènes | **−0,0122** | 3 / 15 | 0,008 |
| Perceptron multicouche | ESM-2 moins gènes | +0,0065 | 9 / 15 | 0,33 |
| Perceptron multicouche | Les deux moins gènes | **+0,0164** | 12 / 15 | 0,0009 |

**L'apport change de signe selon l'architecture** : ajoutées à la présence de gènes, les représentations font gagner 0,0164 au perceptron et perdre 0,0122 à la régression logistique. Un vecteur de 1 280 dimensions porte une information que 120 indicatrices ne portent pas, mais un modèle linéaire s'en trouve dilué là où un modèle non linéaire la convertit en gain. Quinze plis donnent une puissance faible : le nombre de plis favorables est plus informatif que le seuil.

**L'hypothèse testée portait sur un sous-ensemble précis, et elle a été posée avant le calcul :** les génomes porteurs de `blaOXA`, là où le nom de gène confond OXA-48, qui hydrolyse les carbapénèmes, et OXA-1, qui ne les hydrolyse pas. Sur 963 génomes (810 R, 153 S) :

| Variables | Régression logistique | Perceptron multicouche |
|---|---|---|
| Présence de gènes | 0,7440 | 0,7448 |
| Représentations ESM-2 | 0,8003 | **0,8236** |
| Les deux ensemble | 0,7687 | 0,7997 |

**+0,079 d'aire sous la courbe, exactement là où le gain était prédit.** Sur les mêmes plis appariés : ESM-2 moins gènes, **+0,1116** pour le perceptron (14 plis sur 15, p = 0,0001) et **+0,0628** pour la régression logistique (11 sur 15, p = 0,041). Ici l'écart est du même signe pour les deux architectures. Ajouter la présence de gènes aux représentations n'apporte plus rien : −0,0011 pour le perceptron.

### Le modèle génératif : un résultat négatif

Autoencodeur variationnel entraîné sur 447 représentations d'enzymes de résistance, espace latent de dimension 16. **Aucune séquence d'acides aminés n'est produite** (voir « Encadrement » ci-dessous).

| Mesure | Valeur | Comparaison |
|---|---|---|
| Sonde linéaire distinguant les carbapénémases, depuis l'espace latent | 0,9355 | 0,9949 depuis les représentations brutes |
| Distance médiane d'un point produit à la protéine réelle la plus proche | 13,446 | 3,708 entre deux protéines réelles voisines |
| Classifieur appris sur points produits, testé sur réel | 0,9841 | 1,0000 appris sur réel |

Le modèle **ne recopie pas** son jeu d'apprentissage — c'était le risque à écarter. Mais il **ne reproduit pas non plus la distribution réelle** : ses échantillons tombent à 3,6 fois la distance qui sépare deux protéines réelles voisines, donc hors du nuage. Avec 447 exemples en dimension 1 280, il y a environ un point tous les trois axes. La limite n'est pas l'architecture, c'est le rapport entre le nombre d'exemples et la dimension.

### Sur quoi le modèle s'appuie

Valeurs de Shapley moyennes en valeur absolue, méropénème, découpage groupé :

| Rang | Gène | Influence | Présent chez |
|---|---|---|---|
| 1 | `blaKPC` | 1,7522 | 28,8 % |
| 2 | `parC` | 0,4407 | 49,3 % |
| 3 | `gyrA` | 0,3851 | 50,3 % |
| 4 | `bepF` | 0,3682 | 12,5 % |
| 5 | `blaOXA` | 0,3678 | 40,3 % |
| 6 | `ompK36` | 0,3526 | 25,6 % |
| 7 | `blaNDM` | 0,2975 | 11,1 % |

La présence d'`ompK36` au sixième rang rejoint un mécanisme établi : chez ST258, une insertion de deux acides aminés dans la boucle 3 de cette porine rétrécit le pore et multiplie par seize la concentration minimale inhibitrice du méropénème en présence de KPC-2 (PMID 31477712). Les gènes sans rapport avec les bêta-lactamines (`parC`, `gyrA`, `tet(A)`, `sul1`) sont des marqueurs de co-portage : ils signalent un profil de multirésistance sans causer la résistance aux carbapénèmes.

### Calibration et structure des erreurs

Score de Brier **0,0747** contre **0,2467** pour une prédiction constante égale au taux de base.

| Catégorie | Effectif | Portant une carbapénémase annotée |
|---|---|---|
| Vrais résistants | 1 234 | 97,1 % |
| Vrais sensibles | 929 | 5,3 % |
| Faux sensibles | 99 | 54,5 % |
| Faux résistants | 130 | 93,1 % |

Les erreurs ne se répartissent pas au hasard : 45,5 % des faux sensibles ne portent **aucune** carbapénémase annotée (résistance par un autre mécanisme), tandis que 93,1 % des faux résistants en portent une (écart entre portage et expression). Ces erreurs traduisent une limite des variables fournies, pas un défaut d'ajustement.

## Un tri nécessaire des protéines

La requête initiale sélectionnait les protéines dont le libellé contient « lactamase ». **Elle s'est révélée trop large.** Le repliement dit « métallo-bêta-lactamase » est partagé par une superfamille entière d'hydrolases sans rapport avec les antibiotiques, dont la protéine PhnP du métabolisme des phosphonates. Sur 1 251 séquences distinctes, le tri par libellé en classe **594 comme homologues de repliement, 447 comme enzymes de résistance et 210 comme indéterminées**. Seules les 447 enzymes de résistance alimentent les piliers 2 et 3. Le détail est publié dans `results/tri_betalactamases.json`.

Le résultat du pilier 2 survit à ce tri : retirer 594 protéines hors sujet ne l'a déplacé que de 0,0089.

## Encadrement du volet génératif

Le pilier génératif est volontairement borné, et la borne est inscrite dans le code.

- Le modèle est entraîné sur des vecteurs numériques de dimension 1 280 et produit des vecteurs de même nature. **Aucun décodeur vers une séquence d'acides aminés n'existe dans ce dépôt.**
- **Aucune optimisation dirigée** n'est effectuée : rien dans le code ne cherche à rendre une enzyme plus active, plus stable ou plus résistante à un inhibiteur.
- L'objet d'étude est la méthode générative et ses limites sur un jeu de petite taille, non la production de déterminants de résistance.

Les méthodes génératives appliquées aux protéines posent des questions de double usage réelles, et un travail de formation n'a aucune raison de s'en approcher.

## Limites

- **Le jeu analysé n'est pas représentatif** : 55,7 % de résistants contre 38,6 % parmi les génomes écartés.
- **Les dépôts ne sont pas un échantillonnage** : les clones épidémiques y sont sur-représentés par construction.
- **Un tiers des mesures est perdu** : 6 939 antibiogrammes sans lecture catégorielle, sans que l'on sache si cette absence est indépendante du résultat.
- **Le phénotype vient de laboratoires différents** : plusieurs méthodes et plusieurs référentiels d'interprétation, sans harmonisation ici.
- **Le génotype dépend d'un seul outil d'annotation**, au prix des 3 923 génomes écartés.
- **La présence d'un gène n'est pas son expression** : le codage binaire ignore le nombre de copies, la transcription et les mutations ponctuelles.
- **Le type MLST est une approximation grossière de la parenté** : deux types distincts peuvent rester proches. Une distance génomique directe (identité moyenne entre nucléotides, variants ponctuels) séparerait mieux, mais demande les assemblages complets, non téléchargés ; le groupement par lot apporte une borne par un autre chemin sans s'y substituer.
- **Le jeu ne compte que 22 lots de soumission**, dont cinq portent les deux tiers des génomes. L'intervalle à 95 % sous ce régime atteint 0,841–0,973 : seul l'ordre des trois régimes est solidement établi.
- **L'hôte et l'année ne sont pas exploitables** : l'hôte ne prend qu'une valeur, l'année manque pour 57,7 % du jeu.
- **Aucune donnée du Bénin** : le jeu est dominé par des génomes nord-américains et européens. Rien n'autorise à transposer ces résultats au contexte hospitalier béninois, qui motive pourtant ce travail.
- **Le modèle génératif n'aboutit pas** : ce volet documente un échec, pas une méthode utilisable.

## Perspectives

- Appliquer une grille de concentrations critiques aux 6 939 mesures sans lecture catégorielle.
- Remplacer le groupement par type MLST par un groupement fondé sur une distance génomique calculée sur les assemblages.
- Reprendre l'analyse sur un jeu réunissant davantage de lots de soumission.
- Distinguer, dans ce que le lot apporte, la part technique de la part liée à l'intention d'échantillonnage de chaque collection.
- Rechercher les déterminants de la variation intra-clonale, en particulier les altérations de porines et le nombre de copies.
- Évaluer ce que deviendrait la prédiction sur des isolats d'Afrique de l'Ouest, lorsque de telles données appariées seront disponibles.

## Reproduire

```bash
python3 scripts/fetch_data.py            # BV-BRC : antibiogrammes, génomes, gènes
python3 scripts/build_dataset.py         # jeu génotype-phénotype + journal d'exclusions
python3 scripts/pilier1_ml.py --cible meropenem
python3 scripts/fetch_proteines.py       # séquences protéiques
python3 scripts/curate_betalactamases.py # tri repliement / enzyme de résistance
python3 scripts/pilier2_embeddings.py    # ESM-2 (≈ 33 min sur 4 cœurs, modèle de 2,6 Go)
python3 scripts/pilier2_modele.py
python3 scripts/pilier3_vae.py
python3 scripts/pilier4_xai.py
python3 scripts/pilier5_metadonnees.py   # métadonnées + trois régimes de groupement
python3 scripts/figures.py
```

Toutes les graines aléatoires sont fixées. Les résultats publiés ont été obtenus avec **scikit-learn 1.10**, qui a déprécié le paramètre `C` de la régression logistique au profit d'`alpha` (`alpha = 1/C`), avec retrait annoncé en 1.14 : écrire l'un casse avant 1.10, écrire l'autre cassera après 1.14. Les scripts passent par `scripts/compat.py`, qui choisit selon la version installée. La régularisation retenue est `alpha = 1,0`, valeur par défaut de la bibliothèque, non réglée par recherche sur grille. Les empreintes SHA-256 des fichiers téléchargés sont consignées dans `data/sources.json`.

## Statut

**Travail personnel de formation**, conduit sur données publiques. Il n'a pas été évalué par les pairs, n'a pas été soumis à une revue, et ne constitue pas une publication. **Aucun de ses résultats ne doit guider une décision thérapeutique.** Aucune donnée du CHU-MEL n'y figure.

## Références

Chaque référence a été vérifiée dans PubMed : auteurs, revue, année et identifiant contrôlés un par un.

1. Olson RD, Assaf R, Brettin T, et al. Introducing the Bacterial and Viral Bioinformatics Resource Center (BV-BRC): a resource combining PATRIC, IRD and ViPR. *Nucleic Acids Res*, 2023;51(D1):D678–D689. [PMID 36350631](https://pubmed.ncbi.nlm.nih.gov/36350631/)
2. Feldgarden M, Brover V, Gonzalez-Escalona N, et al. AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence. *Sci Rep*, 2021;11(1):12728. [PMID 34135355](https://pubmed.ncbi.nlm.nih.gov/34135355/)
3. Lin Z, Akin H, Rao R, et al. Evolutionary-scale prediction of atomic-level protein structure with a language model. *Science*, 2023;379(6637):1123–1130. [PMID 36927031](https://pubmed.ncbi.nlm.nih.gov/36927031/)
4. Kim JI, Manuele A, Maguire F, Zaheer R, McAllister TA, Beiko RG. Identification of key drivers of antimicrobial resistance in *Enterococcus* using machine learning. *Can J Microbiol*, 2024;70(10):446–460. [PMID 39079170](https://pubmed.ncbi.nlm.nih.gov/39079170/)
5. Wong JLC, Romano M, Kerry LE, et al. OmpK36-mediated carbapenem resistance attenuates ST258 *Klebsiella pneumoniae* in vivo. *Nat Commun*, 2019;10(1):3957. [PMID 31477712](https://pubmed.ncbi.nlm.nih.gov/31477712/)
