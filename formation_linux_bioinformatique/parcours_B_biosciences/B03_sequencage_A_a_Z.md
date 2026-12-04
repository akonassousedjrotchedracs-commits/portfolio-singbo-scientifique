# B03 — Le séquençage de A à Z : du prélèvement au fichier FASTQ

> Comprendre chaque étape permet d'**interpréter** les données : savoir d'où viennent les erreurs, les biais et les contaminations.
> Cette compréhension est indispensable, même si vous ne faites jamais vous-même le travail de paillasse.

## Vue d'ensemble

```
Question scientifique
   ↓  Plan d'expérience (quels échantillons, quelle technologie, quelle profondeur, quels témoins)
Prélèvement / culture
   ↓
Extraction de l'ADN (ou de l'ARN)
   ↓  Contrôle qualité : quantité, pureté, intégrité
Préparation de la librairie (fragmentation, adaptateurs, index/codes-barres, amplification)
   ↓  Contrôle qualité de la librairie, regroupement (pooling)
Séquençage (Illumina, Nanopore, PacBio…)
   ↓  Signal brut → appel des bases (basecalling)
Démultiplexage → fichiers FASTQ par échantillon
   ↓
Analyse bioinformatique (modules 08 à 11)
```

## 1. Un peu d'histoire

| Période | Technologie | Ce qui a changé |
|---------|-------------|-----------------|
| 1977 | **Sanger** (didésoxy) | Premiers génomes ; le génome humain est terminé en 2003, pour environ 3 milliards de dollars |
| 2005-2010 | **NGS de 2e génération** : 454, SOLiD, **Illumina**, Ion Torrent | Des millions de lectures courtes en parallèle ; le coût s'effondre |
| 2011 et après | **3e génération, lectures longues** : PacBio, **Oxford Nanopore** | Lecture de molécules uniques sur des dizaines de kb ; génomes complets |
| Années 2020 | HiFi, Nanopore Q20+, Illumina XLEAP, Element AVITI, Ultima, MGI DNBSEQ | Un génome humain coûte quelques centaines de dollars ; un génome bactérien quelques dizaines |

## 2. Le prélèvement et la culture

- Les **échantillons cliniques** : sang (hémoculture), urine, selles, écouvillons rectaux (dépistage du portage), pus, liquide céphalorachidien.
- Pour le **génome d'un isolat** : on part d'une **colonie pure**, repiquée à partir d'une culture d'une nuit. Le risque principal est le mélange de souches.
- Pour la **métagénomique** : on part de l'échantillon directement, sans culture. Le défi est l'ADN de l'hôte et la faible biomasse.
- **Métadonnées à noter dès le départ** : date, lieu, type d'échantillon, patient anonymisé, service, antibiothérapie, phénotype (CMI). Sans métadonnées, un génome perd l'essentiel de sa valeur.
- **Éthique** : avis d'un comité d'éthique, consentement si des données humaines sont concernées, anonymisation, accords de transfert de matériel (MTA), protocole de Nagoya pour les ressources génétiques.

## 3. Extraction des acides nucléiques

Les étapes :
1. **Lyse** des cellules :
   - **mécanique** (*bead beating* avec des billes), indispensable pour les Gram positifs et les sols,
   - **enzymatique** : lysozyme (paroi des Gram positifs), lysostaphine (staphylocoques), **protéinase K** (protéines),
   - **chimique** : détergents (SDS) et sels chaotropiques.
2. **Élimination** des protéines, de l'ARN (par une RNase) et des débris.
3. **Purification** : colonne de **silice**, **billes magnétiques** (SPRI/AMPure), ou phénol-chloroforme (méthode ancienne).
4. **Élution** dans de l'eau ou un tampon Tris (TE).

Kits courants : Qiagen DNeasy (Blood & Tissue, PowerSoil pour l'environnement), Zymo, MagAttract. Il existe des automates d'extraction.

Pour les **lectures longues** (Nanopore, PacBio), il faut de l'**ADN de haut poids moléculaire** (HMW, plus de 20-50 kb). On évite donc le vortex et les pipetages violents, et on utilise des kits spécialisés.

Pour l'**ARN** : il est très fragile (les RNases sont partout). On travaille sur la glace, avec des réactifs sans RNase, puis on traite à la DNase.

## 4. Contrôle qualité de l'ADN

| Mesure | Outil | Valeur attendue |
|--------|-------|-----------------|
| **Concentration** (spécifique de l'ADN double brin) | **Qubit** (fluorimétrie) | dépend du kit, par exemple de 1 à 100 ng/µL |
| **Pureté** | **NanoDrop** (spectrophotométrie) | A260/280 ≈ **1,8** pour l'ADN, environ 2,0 pour l'ARN ; A260/230 ≈ **2,0 à 2,2** |
| **Intégrité / taille** | gel d'agarose, **TapeStation** ou Bioanalyzer, Femto Pulse (ADN HMW) | DIN > 7 ; pour l'ARN, **RIN** > 7 |

- Un A260/280 bas indique une contamination par des **protéines** ou du phénol.
- Un A260/230 bas indique une contamination par des **sels**, du guanidinium ou des glucides.
- Le NanoDrop **surestime** la concentration (il compte aussi l'ARN et les nucléotides libres). On utilise le Qubit pour les calculs.

## 5. Préparation de la librairie (le cœur du sujet)

Une **librairie** est l'ensemble des fragments d'ADN de l'échantillon, auxquels on a ajouté des **adaptateurs** reconnus par le séquenceur.

### Illumina : les deux grandes approches
**A. Approche classique (type TruSeq)**
1. **Fragmentation** mécanique (ultrasons Covaris) ou enzymatique, vers 300-500 pb.
2. **Réparation des extrémités** (*end repair*) puis **ajout d'un A** en 3' (*A-tailing*).
3. **Ligation des adaptateurs**, qui portent un T en 3'.
4. **Sélection de taille** avec des billes SPRI. Le **ratio billes/échantillon** détermine la taille retenue : avec 0,8×, on garde les fragments de plus de 300 pb environ.
5. **PCR d'amplification**, avec des amorces qui ajoutent les **index** (codes-barres). On fait le moins de cycles possible pour limiter les doublons et les biais de GC.

**B. Tagmentation (Illumina DNA Prep / Nextera)**
Une **transposase Tn5** coupe l'ADN **et** y insère les adaptateurs en une seule étape. C'est rapide et cela demande peu d'ADN, mais l'enzyme a un léger biais de séquence. C'est la méthode la plus utilisée pour les génomes bactériens.

**La structure d'un fragment prêt à séquencer :**
```
P5 ─ i5 (index 2) ─ Rd1 SP ─ [ INSERT = votre ADN ] ─ Rd2 SP ─ i7 (index 1) ─ P7
```
- **P5 / P7** : séquences qui s'accrochent à la flow cell,
- **Rd1 SP / Rd2 SP** : sites de fixation des amorces de séquençage,
- **i5 / i7** : index qui identifient l'échantillon. Avec des **index doubles uniques (UDI)**, on limite le *index hopping* (des lectures attribuées au mauvais échantillon).
- Les adaptateurs Illumina commencent par **AGATCGGAAGAGC**. C'est ce que fastp détecte et coupe quand l'insert est plus court que la lecture.

### Amplicons (16S, gènes ciblés, virus)
Une PCR cible une région (par exemple **V3-V4** de l'ARNr 16S avec les amorces 341F/805R), puis une 2e PCR ajoute les index. Ces librairies sont **peu diverses** : on ajoute du **PhiX** (10-20 %) pour équilibrer le signal.

### Contrôle qualité de la librairie
- **Taille** avec la TapeStation (un pic vers 400-600 pb, adaptateurs compris),
- **Concentration** par qPCR (la plus juste, car elle ne compte que les fragments séquençables) ou au Qubit,
- conversion en nM : `nM = (ng/µL × 10⁶) / (660 × taille moyenne en pb)`.

### Regroupement (pooling) et chargement
- On mélange les librairies **en quantités équimolaires**. Des dizaines à des centaines d'échantillons tiennent sur un seul run grâce aux index.
- On **dénature** et on dilue le mélange à la concentration de chargement du séquenceur (de l'ordre de pM), puis on ajoute le PhiX.

## 6. Séquençage Illumina : comment ça marche

1. **La flow cell** est une lame de verre couverte de petits oligonucléotides complémentaires de P5 et P7. Sur les flow cells *patterned* (NovaSeq, NextSeq 2000), ils sont placés dans des nanopuits.
2. **Génération des clusters** : chaque fragment s'hybride et est **amplifié sur place**, par *bridge amplification* ou par ExAmp. On obtient un **cluster** d'environ 1 000 copies identiques, pour que le signal soit assez fort.
3. **Séquençage par synthèse (SBS)** : à chaque cycle, on ajoute des nucléotides **fluorescents à terminateur réversible**.
   - **Une seule** base s'incorpore par brin.
   - On **photographie** la flow cell : la couleur de chaque cluster indique la base.
   - On retire le fluorophore et le terminateur, puis le cycle suivant commence.
   - Il y a autant de cycles que de bases lues (par exemple 151).
   - **Chimie à 2 couleurs** (NextSeq, NovaSeq, MiniSeq) : G correspond à **l'absence de signal**. Un problème technique se traduit donc par des queues **poly-G** artificielles, que fastp sait couper (`--trim_poly_g`).
   - La **chimie à 4 couleurs** (MiSeq) n'a pas ce problème.
4. **Lectures appariées (paired-end)** : Read 1 → Index 1 (i7) → Index 2 (i5) → **Read 2** (l'autre extrémité du même fragment). On obtient ainsi les fichiers `_R1` et `_R2`.
5. **Pourquoi la qualité baisse en fin de lecture** : c'est le **déphasage** (*phasing* et *prephasing*). Certaines molécules d'un cluster prennent du retard ou de l'avance, et le signal devient flou.
6. **Fichiers produits** : des fichiers **BCL** (appels de bases par cycle), convertis par **BCL Convert** (anciennement bcl2fastq) en **FASTQ démultiplexés** selon les index. On obtient par exemple `Ech01_S1_L001_R1_001.fastq.gz`.

| Appareil | Débit par run | Lectures max. | Usage typique |
|----------|---------------|---------------|---------------|
| iSeq 100 | environ 1,2 Gb | 2×150 | petits projets, formation |
| **MiSeq** | jusqu'à 15 Gb | **2×300** | génomes bactériens, 16S |
| MiniSeq / NextSeq 1000-2000 | de 7,5 à plus de 300 Gb | 2×150 | séquençage de génomes moyen débit |
| NovaSeq 6000 / **X** | de quelques Tb à plus de 16 Tb | 2×150 | grands projets, génomes humains |

**Erreurs typiques** : surtout des **substitutions** (environ 0,1 %), une qualité plus basse en fin de lecture, un biais de GC lié à la PCR, des doublons PCR et optiques, des dimères d'adaptateurs.

## 7. Séquençage Oxford Nanopore : comment ça marche

1. Une **protéine-pore** est insérée dans une membrane, et un **courant ionique** la traverse.
2. Une **protéine motrice**, fixée à l'adaptateur, fait passer l'ADN simple brin **à travers le pore** à environ 400 bases par seconde.
3. Chaque groupe de bases présent dans le pore perturbe le courant de façon caractéristique. On enregistre ce signal, appelé *squiggle*, sous forme de fichiers **POD5** (anciennement FAST5).
4. Un **réseau de neurones** traduit le signal en bases : c'est le **basecalling**, réalisé par **Dorado**. Il existe plusieurs modèles : *fast*, **hac** (haute précision) et **sup** (super précision, mais il demande une carte graphique GPU).
   ```bash
   dorado basecaller sup pod5/ --kit-name SQK-RBK114-24 > appels.bam    # avec démultiplexage
   dorado demux --output-dir demux/ --no-classify appels.bam
   ```
5. Avec le **pore R10.4.1** (qui a une double « tête de lecture ») et les **kits V14**, la précision dépasse 99 % (Q20+), en particulier avec le modèle sup.

**Les librairies Nanopore :**
- **Ligation** (SQK-LSK114) : réparation des extrémités, ajout d'un A, puis ligation de l'adaptateur avec sa protéine motrice. Elle donne le meilleur rendement et les lectures les plus longues.
- **Rapid** / **Rapid Barcoding** (SQK-RBK114.24 ou .96) : une **transposase** coupe l'ADN et attache l'adaptateur en environ 10 minutes. On peut multiplexer 24 ou 96 génomes bactériens.
- **Native barcoding** (SQK-NBD114) : ligation avec codes-barres.
- **Amplicons** (comme ARTIC pour les virus), **ADN-c**, **ARN direct** (on lit l'ARN lui-même, avec ses modifications).

**Les appareils** : Flongle (petit et peu cher), **MinION** (portable, branché en USB, de 10 à 30 Gb par flow cell), GridION, PromethION (très haut débit).

**Les atouts de Nanopore** :
- des lectures **très longues** (de 10 à plus de 100 kb ; on parle d'*ultra-long* au-delà de 1 Mb),
- des génomes bactériens **complets** (chromosome et plasmides fermés),
- des résultats en **temps réel**, sur le **terrain**,
- la détection **directe de la méthylation**.

**Ses erreurs typiques** : des **indels**, en particulier dans les **homopolymères** (par exemple AAAAAAA). Elles diminuent avec les modèles récents et un « polissage » (Medaka). On complète souvent avec de l'Illumina (Polypolish) pour obtenir un génome parfait.

## 8. PacBio (HiFi)

1. Les fragments, de 15 à 25 kb, sont refermés en cercle par des adaptateurs en épingle à cheveux : c'est le **SMRTbell**.
2. Chaque molécule se loge au fond d'un **ZMW** (*zero-mode waveguide*), un nanopuits de quelques dizaines de nm où une **polymérase** est fixée.
3. On observe en temps réel l'incorporation de nucléotides fluorescents.
4. Comme la molécule est circulaire, la polymérase la lit **plusieurs fois**. Le consensus de ces passages (CCS) donne des lectures **HiFi** très longues **et** très précises (souvent Q30 et plus).

Appareils : Sequel IIe, **Revio**, Vega. Usage : génomes de référence, détection de variants structuraux, méthylation.

## 9. Les autres technologies

| Technologie | Principe | Remarque |
|-------------|----------|----------|
| **Sanger** | Didésoxynucléotides (ddNTP) terminateurs fluorescents, puis électrophorèse capillaire | 1 séquence d'environ 800-1000 pb, très précise. Sert à vérifier une mutation, un clone, un amplicon 16S |
| Ion Torrent | Détection du **pH** libéré à chaque incorporation | Rapide ; erreurs sur les homopolymères |
| MGI DNBSEQ | Nanobilles d'ADN (amplification en cercle roulant) | Alternative à Illumina, moins chère |
| Element AVITI | Séquençage « par avidité » | Lectures courtes de haute qualité |
| PacBio Onso, Ultima | Lectures courtes, nouvelles chimies | Marché en évolution rapide |

## 10. Les types d'expériences

| Expérience | Ce qu'on séquence | Question typique |
|------------|-------------------|------------------|
| **WGS** d'un isolat | Le génome entier d'une souche pure | Espèce, ST, gènes de résistance et de virulence, transmission |
| **Amplicon 16S/ITS** | Une région du gène de l'ARNr | Qui est présent dans le microbiote, et en quelle proportion ? |
| **Métagénomique shotgun** | Tout l'ADN d'un échantillon | Espèces, gènes de résistance (le *résistome*), fonctions |
| **Métatranscriptomique** | Tout l'ARN | Quels gènes sont actifs ? |
| **RNA-seq** | Les ARNm (après déplétion de l'ARNr chez les bactéries, qui n'ont pas de queue poly-A) | Quels gènes sont surexprimés sous antibiotique ? |
| Panels ciblés / exome | Des régions capturées par hybridation | Variants dans des gènes d'intérêt |
| ChIP-seq, ATAC-seq | L'ADN lié à une protéine, la chromatine ouverte | Régulation (surtout chez les eucaryotes) |
| Single-cell RNA-seq | L'ARN de chaque cellule | Hétérogénéité cellulaire |
| Hi-C | Les contacts 3D de l'ADN | Associer les plasmides à leur hôte en métagénomique, construire des génomes de référence |
| Génomique virale (amplicons ARTIC) | Le génome viral | Lignées, épidémiologie (Nextstrain) |

## 11. Le plan d'expérience (avant de dépenser le moindre franc)

### Quelle profondeur viser ?
La couverture (formule de Lander-Waterman) se calcule ainsi : **C = N × L / G**, avec N le nombre de lectures, L la longueur d'une lecture et G la taille du génome.

> Exemple : pour un génome de *K. pneumoniae* (G = 5,5 Mb) à **100×** en 2×150 pb, il faut 5,5×10⁶ × 100 = 550 Mb, soit 550×10⁶ / 300 ≈ **1,8 million de paires de lectures**.
> Un MiSeq v3 (environ 15 Gb) permet donc de séquencer environ 25 génomes à 100× (en comptant les pertes).

| Objectif | Profondeur conseillée |
|----------|-----------------------|
| Génome bactérien en Illumina | 50 à 100× |
| Génome bactérien en Nanopore (assemblage complet) | 50 à 100×, avec des lectures de plus de 10 kb |
| Variants humains (WGS) | 30× |
| 16S | 20 000 à 50 000 lectures par échantillon |
| Métagénomique | 5 à 20 millions de lectures ou plus par échantillon (selon la complexité) |
| RNA-seq bactérien | 5 à 10 millions de lectures après déplétion de l'ARNr |

### Quelle technologie choisir ?
- Typage et AMR de routine sur beaucoup de souches → **Illumina**.
- Localiser les gènes sur les plasmides, obtenir un génome complet → **Nanopore** (seul, ou en hybride avec Illumina).
- Terrain, rapidité, petit budget initial → **Nanopore MinION**.
- Génome de référence de très haute qualité → **PacBio HiFi** (ou Nanopore ultra-long avec polissage).

### Les témoins (indispensables)
- **Témoin négatif d'extraction** (*blank*) : il détecte les contaminations des réactifs (le *kitome*). C'est crucial en 16S et en métagénomique de faible biomasse.
- **Témoin positif** : une souche de référence (par exemple *E. coli* ATCC 25922) ou une communauté synthétique (ZymoBIOMICS).
- **Réplicats** biologiques (et non seulement techniques).
- **Randomiser** l'ordre de traitement des échantillons, pour éviter les **effets de lot** (*batch effects*).

## 12. Relier le labo à l'analyse : les problèmes vus dans les données

| Ce que vous voyez | Cause probable au laboratoire |
|-------------------|-------------------------------|
| Beaucoup d'adaptateurs, inserts courts | Fragmentation trop forte, sélection de taille insuffisante |
| Taux de doublons élevé | Trop peu d'ADN au départ, trop de cycles de PCR |
| Distribution du GC avec deux pics | Contamination ou mélange de souches |
| Couverture inégale, zones riches en GC manquantes | Biais de la PCR ou de la tagmentation |
| Queues poly-G | Chimie à 2 couleurs, fin de signal |
| Échantillon avec très peu de lectures | Mauvaise quantification avant le pooling |
| Lectures d'un autre échantillon | *Index hopping*, ou contamination croisée |
| Lectures Nanopore courtes | ADN fragmenté pendant l'extraction (pipetage, vortex) |
| Assemblage de taille double et marqueurs dupliqués (CheckM2) | Culture mixte ou contaminée |

## 13. Ordre de grandeur des coûts (indicatif, variable selon les pays)

- Un génome bactérien en Illumina, regroupé avec d'autres : de 30 à 100 € (réactifs).
- Une flow cell MinION (R10.4.1) : environ 500 à 900 €, pour 12 à 24 génomes bactériens avec le Rapid Barcoding.
- Un échantillon de 16S : de 10 à 40 €.
- Il faut ajouter le personnel, l'équipement, l'informatique et le stockage des données (un run produit des dizaines à des centaines de Go).

## Exercices B03

1. Dessinez (à la main) le parcours complet d'une colonie de *E. coli* jusqu'à deux fichiers FASTQ R1 et R2, en nommant chaque étape et son contrôle qualité.
2. Calculez combien de paires de lectures 2×150 pb il faut pour 80× sur un génome de 4,8 Mb. Combien de génomes tiennent sur un run de 20 Gb (comptez 20 % de pertes) ?
3. Un échantillon a un A260/280 de 1,55 et un A260/230 de 1,1. Que concluez-vous, et que faites-vous ?
4. Vous devez savoir si blaNDM-1 est sur un plasmide ou sur le chromosome. Quelle technologie choisissez-vous, et pourquoi ?
5. Expliquez pourquoi on ajoute du PhiX dans un run de 16S.
6. Un fichier FASTQ montre 40 % de doublons et beaucoup de poly-G. Proposez deux causes et des corrections, au labo et dans l'analyse.
7. Concevez une étude de 16S sur 40 échantillons de selles : témoins, réplicats, profondeur, ordre de traitement.
