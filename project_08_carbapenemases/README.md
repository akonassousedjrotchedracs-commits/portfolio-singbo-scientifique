# Projet 02 · Épidémiologie génomique des carbapénémases NDM et OXA-48-like : diversité allélique, contexte génétique et représentativité des données publiques

747 séquences téléchargées depuis le NCBI et 955 enregistrements génomiques longs portant les mêmes allèles. Trois axes : la diversité allélique, nommée par identité exacte au catalogue de référence du NCBI et reconstruite par maximum de vraisemblance sur la protéine puis sur l'ADN ; le contexte génétique, du réplicon porteur aux éléments mobiles qui flanquent le gène ; et la représentativité des dépôts, mesurée par région et corrigée de la redondance des envois.

**Page du projet :** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_08_carbapenemases/>

## Contexte clinique

Les entérobactéries — surtout *Escherichia coli* et *Klebsiella pneumoniae* — causent une large part des infections urinaires, des bactériémies, des pneumonies associées aux soins et des septicémies néonatales. Les **carbapénèmes** sont le dernier échelon des bêta-lactamines contre ces infections. Une **carbapénémase** est une enzyme qui les hydrolyse et les rend inactifs ; portée par un plasmide, elle se transmet d'une bactérie à l'autre, y compris entre espèces.

Les deux familles étudiées relèvent de mécanismes sans parenté : **NDM** est une métallo-bêta-lactamase de classe B dépendante du zinc (PMID 19770275), **OXA-48** une oxacillinase de classe D à sérine (PMID 14693513).

**Cette distinction a une portée thérapeutique importante.** Les recommandations distinguent les infections dues à des bactéries productrices d’OXA-48 de celles dues à des productrices de NDM. La ceftazidime-avibactam peut être une option contre OXA-48 ; contre NDM, l’avibactam seul est inopérant et des stratégies spécifiques, comme l’association ceftazidime-avibactam + aztréonam ou le céfidérocol, peuvent être envisagées selon le contexte (PMID 36150216, 38183224). L’identification de l’enzyme contribue donc à orienter l’interprétation microbiologique et les options thérapeutiques à examiner. Elle ne détermine pas, à elle seule, l’antibiothérapie : celle-ci dépend également de l’espèce bactérienne, de l’antibiogramme, du site infectieux, du contexte clinique, de la disponibilité des molécules et des recommandations en vigueur.

## De quelles maladies parle-t-on

Une carbapénémase ne définit pas une maladie : elle retire le dernier recours thérapeutique dans des tableaux déjà connus — bactériémies et sepsis (dont le sepsis néonatal, où *K. pneumoniae* est la première cause dans les pays à revenu faible ou intermédiaire, PMID 33782558), infections urinaires compliquées, pneumonies nosocomiales et pneumonies acquises sous ventilation, infections intra-abdominales, infections du site opératoire et sur cathéter, méningites après neurochirurgie. La littérature décrit un portage digestif asymptomatique plus fréquent que l'infection, qui entretient la transmission. La recommandation américaine de référence, mise à jour en 2026, traite séparément les souches productrices d'OXA-48 et celles produisant une métallo-bêta-lactamase comme NDM (PMID 42570093).

## Lacune identifiée et question de recherche

La charge de la résistance bactérienne est maximale en **Afrique de l'Ouest subsaharienne : 27,3 décès attribuables pour 100 000 habitants, le taux le plus élevé du monde** (PMID 35065702). L'épidémiologie moléculaire mondiale des carbapénémases s'appuie très largement sur les dépôts publics de séquences (PMID 35856662, 33157280) — mais l'aptitude de ces dépôts à cet usage n'a, à notre connaissance, jamais été quantifiée pour ces deux familles.

**Question de recherche :** que permettent d'établir les dépôts publics sur la diversité allélique et le contexte génétique de blaNDM et blaOXA-48-like ? Et parmi ces conclusions, lesquelles résistent à la mesure du biais de représentativité et à la correction de la structure de dépendance ?

## Objectifs

**Objectif général.** Évaluer la qualité, la représentativité et la fiabilité des séquences publiques de carbapénémases NDM et OXA-48-like, puis déterminer dans quelle mesure la prise en compte de leur structure de dépendance influence les conclusions relatives à leur distribution géographique et à leur diversité moléculaire.

**Objectifs spécifiques.**

1. Constituer un jeu de séquences vérifié, en séparant les deux familles des gènes homonymes que les requêtes ramènent.
2. Quantifier représentativité géographique, complétude des séquences codantes et cohérence annotation/traduction.
3. Nommer chaque variante par identité exacte au catalogue de référence du NCBI, plutôt que par l'annotation du déposant.
4. Établir le support génétique (plasmide ou chromosome) et les espèces hôtes à partir des enregistrements génomiques longs.
5. Reconstruire la parenté des variantes sous modèle d'évolution et mesurer le soutien de chaque branche.
6. Caractériser le contexte génétique des deux gènes : réplicon porteur, espèces hôtes et éléments mobiles du voisinage immédiat.
7. Tester l'association variante × région selon l'unité d'indépendance retenue, en mesurant d'abord la redondance des dépôts puis en la corrigeant au niveau du lot de soumission.
8. Produire un protocole de contrôle qualité réutilisable.

## Résultats principaux

- **À population égale, la région africaine dépose 158 fois moins de séquences que la région la plus active** : 0,15 séquence pour 100 millions d'habitants contre 23,78 pour la Méditerranée orientale, et 2 des 47 territoires de la région africaine ont déposé au moins une séquence.
- **19,2 % des séquences OXA-48 déposées sont des séquences codantes incomplètes**, ce qui gonfle de moitié la diversité apparente de la famille (90 protéines distinctes au lieu de 60).
- **La requête par nom de gène ramène 391 séquences hors sujet** (OXA-1, OXA-23, OXA-51) : seule l'identité protéique permet de les écarter.
- **Le nom de variante est établi avec exactitude pour 691 séquences sur 747, soit 92,5 %**, après confrontation au Reference Gene Catalog du NCBI ; l’annotation du déposant était elle-même exacte pour 687 séquences, soit 92,0 %. Le catalogue corrige une variante mal nommée (NDM-16 → NDM-16b) et nomme deux séquences laissées sans nom par leur déposant. Treize protéines complètes restent sans correspondance exacte dans le catalogue.
- **Parmi les 707 enregistrements génomiques longs où le réplicon porteur de blaNDM est identifié, 100 % sont des plasmides et aucun n'est un chromosome** ; le gène est retrouvé chez 82 espèces bactériennes distinctes.
- **Les éléments mobiles relevés dans les 10 kb entourant le gène distinguent les deux familles sans recouvrement dans ce jeu de données** : gène de résistance à la bléomycine dans 76,6 % des enregistrements de NDM et ISAba125 dans 46,5 %, tous deux absents d'OXA-48-like ; IS1999 dans 29,9 % et Tn1999 dans 23,9 % des enregistrements d'OXA-48-like, tous deux absents de NDM. Une transposase est présente dans 91,3 % des enregistrements de NDM.
- **Le test par permutation au niveau des lots de soumission, sur l'ensemble des 371 séquences, met en évidence une association variante × région chez NDM (p = 0,011)** ; elle ne ressort pas pour OXA-48-like (p = 0,082, table dégénérée). La valeur de p indique une structure peu compatible avec une répartition indépendante, sans établir que la région détermine la variante. La corrélation intra-lot vaut 0,505 pour NDM : les 533 séquences équivalent à 219 observations indépendantes.
- **L'absence de résolution de l'arbre NDM ne dépend pas de l'unité d'analyse** : reprise sur l'ADN, avec alignement guidé par les codons et modèle GTR + Γ, elle est inchangée (15 positions informatives sur 810 colonnes, 1 branche soutenue sur 83), alors que la même opération fait passer OXA-48-like de 3 à 7 branches soutenues. Chez NDM, 85,8 % des positions variables de l'ADN ne sont portées que par une seule séquence, contre 25,8 % chez OXA-48-like.
- **Aucun des dix protéotypes complets absents du catalogue n'a été déposé par plus d'une équipe** : chacun provient d'un seul lot de soumission, deux d'entre eux du même envoi.

## Portée et applications

- Un **protocole de contrôle en quatre points** — rattachement par identité protéique, contrôle de complétude, confrontation annotation/traduction, dégroupage avant tout test — transposable à d’autres familles de gènes de résistance.
- Un **chiffrage de l'angle mort africain**, argument mesuré en faveur d'un investissement dans la capacité de séquençage régionale.
- Un rappel opérationnel pour le **bon usage des antibiotiques** (PMID 31445209) : la carte mondiale des enzymes circulantes ne peut pas remplacer une surveillance locale.

## Reproduire

```bash
pip install matplotlib numpy scipy biopython

apt-get install mafft fasttree

python scripts/fetch_data.py    # télécharge data/ncbi_brut.jsonl et les références
python scripts/curate.py        # famille, variante, métadonnées → data/sequences_curees.csv
python scripts/analyse.py       # qualité des métadonnées, tests, premières figures
python scripts/enrichir.py      # réplicon, échantillon biologique, lot de soumission
python scripts/contexte.py      # enregistrements longs : plasmide, chromosome, espèce hôte
python scripts/nomenclature.py  # nom de chaque protéine par le catalogue de référence
python scripts/densite.py       # dépôts rapportés à la population de chaque région
python scripts/phylogenie.py    # arbres de maximum de vraisemblance et soutien des branches
python scripts/arbre_ml.py      # figure des arbres de vraisemblance
python scripts/approfondir.py   # tests aux trois unités d'indépendance, figures de synthèse
python scripts/environnement.py # éléments mobiles dans les 10 kb entourant le gène
python scripts/robustesse.py    # redondance des dépôts, permutation au niveau des lots
python scripts/phylo_nucleotides.py  # phylogénie de l'ADN, alignement guidé par codons
```

Le téléchargement est idempotent : `fetch_data.py` ne retélécharge rien si `data/ncbi_brut.jsonl` existe. La graine du rééchantillonnage est fixée, les figures sont donc identiques d'une exécution à l'autre.

## Méthode en bref

| Étape | Choix retenu |
|---|---|
| Sélection | Séquence codante unique de 700 à 900 pb |
| Famille | Identité ≥ 90 % avec NDM-1 (`WP_004201164.1`) ou OXA-48 (`AAP70012.1`) |
| Variante | Identité exacte au NCBI Reference Gene Catalog, version 2026-10-29.1 (PMID 34135355) ; annotation du déposant conservée pour comparaison |
| Complétude | Longueur de la protéine égale à celle de la référence |
| Contexte génétique | Enregistrements ≥ 5 000 pb portant le même allèle : réplicon, plasmide nommé, espèce hôte |
| Environnement génétique | Tables de caractéristiques du NCBI ; gène localisé par nom de produit ou par longueur de la séquence codante (repère validé à 99,8 %) ; éléments annotés dans ± 10 kb |
| Phylogénie protéique | MAFFT L-INS-i (PMID 23329690), maximum de vraisemblance LG + Γ (PMID 18367465) par FastTree 2 (PMID 20224823), 100 à 200 rééchantillonnages |
| Phylogénie nucléotidique | Séquence codante retrouvée par traduction des six cadres, alignement threadé sur l'alignement protéique, modèle GTR + Γ, rééchantillonnage des codons |
| Tests | Khi-deux, test de permutation (10 000 tirages), V de Cramér |
| Unités d'indépendance | Toutes les séquences ; protéotype × pays × année ; lot de soumission GenBank |
| Test retenu | Permutation de la région entre les lots de soumission, 20 000 tirages, toutes les séquences conservées ; redondance mesurée par la corrélation intra-lot et l'effet de grappe (PMID 15209195) |
| Densité de dépôt | Séquences par habitant, régions de l'OMS (GHO) et population (Banque mondiale, SP.POP.TOTL) |

## Limites

**Pourquoi les pourcentages de cette fiche ne portent pas d'intervalle de confiance.** Les proportions
publiées — part de protéines complètes, part de séquences avec pays renseigné, répartition entre familles
et entre régions — décrivent de manière exhaustive les 747 séquences retenues. Elles ne sont pas des
estimations tirées d'un échantillon aléatoire : l'ensemble décrit est l'objet même de l'étude. Un intervalle
binomial y supposerait un tirage au sort dans une population de séquences plus large, hypothèse que ce
projet écarte explicitement. L'incertitude dominante n'est pas l'erreur d'échantillonnage mais le biais de
dépôt, qu'aucun intervalle ne quantifie et qui est mesuré ici autrement, par l'écart de densité de dépôt
entre régions. Les énoncés inférentiels reposent sur les tests du khi-deux et leurs versions par permutation.

**Points contrôlés par une analyse dédiée :** le biais d'échantillonnage est chiffré (rapport de 158 pour 1 entre régions, à population égale) ; le contexte génétique a été établi sur 955 enregistrements longs ; l'arbre repose sur un modèle d'évolution ajusté ; la nomenclature est établie indépendamment de l'annotation des déposants.

**Autres points contrôlés :** le résultat négatif sur l'arbre NDM ne dépend pas de l'unité analysée (analyse conduite aussi sur l'ADN) ; la non-indépendance est corrigée sans écarter de données (permutation au niveau des lots) ; le support du gène est caractérisé et non seulement localisé (éléments mobiles) ; les protéotypes candidats sont éprouvés par la réplication ; les 82 espèces hôtes sont triées selon la solidité de leur appui (73 adossées à un réplicon identifié).

**Limites qui demeurent :** le lot de soumission GenBank reste une approximation de l'unité d'étude — seuls 13 des 1 138 enregistrements portent un identifiant de projet et 26 un identifiant d'échantillon biologique. Le clone hôte n'est pas typé et l'arbre n'est pas daté, faute de dates de collecte dans quatre dépôts sur cinq. Le relevé des éléments mobiles repose sur les annotations des déposants, non sur une recherche de similarité menée de novo : les parts rapportées sont des planchers. La densité de dépôt est rapportée à la population faute d'un dénombrement des isolats séquencés par région, ce qui ne permet pas de séparer un déficit de séquençage d'un déficit de dépôt. Les dépôts publics ne suivent aucun plan d'échantillonnage : aucune proportion calculée ici ne mesure une prévalence réelle. Avec deux séquences africaines — et aucun pays récupéré pour les 7 enregistrements sans origine qui portaient un identifiant d'échantillon — aucune conclusion régionale n'est possible : ce travail documente l'absence de données, il ne la comble pas.

## Références

Les vingt-huit références de la page du projet ont été vérifiées une par une dans PubMed (auteurs, revue, année, identifiant). Les principales :

- Antimicrobial Resistance Collaborators. *Lancet* 2022;399:629–655. [PMID 35065702](https://pubmed.ncbi.nlm.nih.gov/35065702/)
- Poirel L, et al. *Antimicrob Agents Chemother* 2004;48:15–22. [PMID 14693513](https://pubmed.ncbi.nlm.nih.gov/14693513/)
- Yong D, et al. *Antimicrob Agents Chemother* 2009;53:5046–5054. [PMID 19770275](https://pubmed.ncbi.nlm.nih.gov/19770275/)
- Boyd SE, et al. *Antimicrob Agents Chemother* 2022;66:e0021622. [PMID 35856662](https://pubmed.ncbi.nlm.nih.gov/35856662/)
- Isler B, et al. *Expert Rev Anti Infect Ther* 2022;20:1389–1400. [PMID 36150216](https://pubmed.ncbi.nlm.nih.gov/36150216/)
- Sands K, et al. *Nat Microbiol* 2021;6:512–523. [PMID 33782558](https://pubmed.ncbi.nlm.nih.gov/33782558/)
- Tamma PD, et al. *Clin Infect Dis* 2026 (IDSA 2026 guidance). [PMID 42570093](https://pubmed.ncbi.nlm.nih.gov/42570093/)
- Feldgarden M, et al. *Sci Rep* 2021;11:12728 (AMRFinderPlus, Reference Gene Catalog). [PMID 34135355](https://pubmed.ncbi.nlm.nih.gov/34135355/)
- Price MN, et al. *PLoS One* 2010;5:e9490 (FastTree 2). [PMID 20224823](https://pubmed.ncbi.nlm.nih.gov/20224823/)
- Poirel L, et al. *Antimicrob Agents Chemother* 2011;55:5403–5407 (contexte génétique de blaNDM-1). [PMID 21859933](https://pubmed.ncbi.nlm.nih.gov/21859933/)
- Toleman MA, et al. *Antimicrob Agents Chemother* 2012;56:2773–2776 (origine chimérique de blaNDM-1). [PMID 22314529](https://pubmed.ncbi.nlm.nih.gov/22314529/)
- Poirel L, et al. *Antimicrob Agents Chemother* 2012;56:559–562 (plasmide et Tn1999 d'OXA-48). [PMID 22083465](https://pubmed.ncbi.nlm.nih.gov/22083465/)
- Killip S, et al. *Ann Fam Med* 2004;2:204–208 (corrélation intra-grappe). [PMID 15209195](https://pubmed.ncbi.nlm.nih.gov/15209195/)

[English version](README_EN.md)
