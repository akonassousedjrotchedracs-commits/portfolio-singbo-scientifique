# B02 — Microbiologie essentielle

## 1. Le monde microbien

| Groupe | Caractéristiques | Exemples |
|--------|------------------|----------|
| **Bactéries** | Procaryotes, 0,5 à 5 µm, paroi de peptidoglycane | *E. coli*, *S. aureus* |
| Archées | Procaryotes, membranes différentes, milieux extrêmes | méthanogènes |
| Champignons | Eucaryotes : levures et moisissures | *Candida*, *Aspergillus* |
| Parasites | Eucaryotes : protozoaires et helminthes | *Plasmodium* (paludisme) |
| **Virus** | Non cellulaires, génome ADN ou ARN, parasites obligatoires | SARS-CoV-2, VIH, bactériophages |

## 2. La structure d'une bactérie

- Nucléoïde (le chromosome), plasmides, ribosomes 70S, membrane cytoplasmique, **paroi**, parfois une capsule, des flagelles, des pili.
- La **coloration de Gram** sépare deux grands groupes :

| | **Gram positif** (violet) | **Gram négatif** (rose) |
|---|--------------------------|--------------------------|
| Paroi | peptidoglycane épais | peptidoglycane fin + **membrane externe** (LPS, porines) |
| Exemples | *Staphylococcus*, *Streptococcus*, *Enterococcus*, *Bacillus* | *E. coli*, *Klebsiella*, *Salmonella*, *Pseudomonas*, *Acinetobacter* |
| Conséquence | — | la membrane externe forme une barrière naturelle contre de nombreux antibiotiques |

- Formes : coques (sphères), bacilles (bâtonnets), spirilles. Groupements : en amas (staphylocoques), en chaînettes (streptocoques).
- Rapport à l'oxygène : aérobie, anaérobie, aéro-anaérobie facultative.

## 3. Croissance et culture

- La bactérie se divise par **fission binaire**. Le temps de génération d'*E. coli* est d'environ 20 minutes dans des conditions optimales.
- Courbe de croissance : latence → **phase exponentielle** → phase stationnaire → déclin.
- Milieux de culture :
  - **gélose au sang** : milieu riche, montre l'hémolyse,
  - **MacConkey** : sélectif des Gram négatifs, et différentiel (les colonies qui fermentent le lactose sont roses),
  - **milieux chromogènes** : coloration selon l'espèce ou la résistance (par exemple les géloses de dépistage des BLSE ou des EPC),
  - Mueller-Hinton : le milieu standard des antibiogrammes.
- Les **techniques stériles** et la **biosécurité** :
  - niveaux BSL-1 à BSL-4 (la plupart des bactéries cliniques relèvent du BSL-2),
  - poste de sécurité microbiologique (PSM),
  - équipements de protection individuelle (EPI),
  - gestion des déchets.

## 4. Identifier une bactérie

1. Aspect des colonies et **coloration de Gram**.
2. Tests biochimiques : catalase, oxydase, galeries API 20E.
3. **MALDI-TOF MS** (spectrométrie de masse) : l'identification en quelques minutes à partir du profil protéique. C'est la référence actuelle dans les laboratoires cliniques.
4. **Séquençage du gène de l'ARNr 16S** : identifie le genre, parfois l'espèce.
5. **Séquençage du génome complet (WGS)** : identifie précisément l'espèce grâce à l'**ANI** (*Average Nucleotide Identity*). Au-delà d'environ 95 % d'ANI, deux génomes appartiennent à la même espèce. Le WGS donne aussi le sous-typage (MLST, cgMLST, SNP).

### La taxonomie
Domaine → Phylum → Classe → Ordre → Famille → Genre → **Espèce** → souche ou isolat.
Par exemple : Bacteria → Pseudomonadota → Gammaproteobacteria → Enterobacterales → Enterobacteriaceae → *Klebsiella* → *K. pneumoniae* → isolat KP-CHU-012 (ST147).
La nomenclature évolue : la base **GTDB** reclasse les espèces selon les génomes, et certains noms de phylum ont changé en 2021 (Proteobacteria est devenu Pseudomonadota).

## 5. Les antibiotiques et leurs cibles

| Famille | Exemples | Cible |
|---------|----------|-------|
| **β-lactamines** : pénicillines, céphalosporines (C1G à C5G), **carbapénèmes**, monobactames | amoxicilline, ceftriaxone, **méropénème**, aztréonam | Synthèse de la paroi (les PBP) |
| Glycopeptides | vancomycine | Paroi (Gram positif) |
| **Aminosides** | gentamicine, amikacine | Ribosome 30S |
| Tétracyclines | doxycycline, tigécycline | Ribosome 30S |
| Macrolides | azithromycine | Ribosome 50S |
| **Fluoroquinolones** | ciprofloxacine | ADN gyrase et topoisomérase IV |
| Sulfamides + triméthoprime | cotrimoxazole | Synthèse des folates |
| **Polymyxines** | colistine | Membrane externe |
| Oxazolidinones | linézolide | Ribosome 50S |

## 6. Mesurer la résistance : l'antibiogramme

- **Diffusion en gélose** (méthode des disques) : on mesure le **diamètre d'inhibition** en mm autour de chaque disque d'antibiotique.
- **CMI** (concentration minimale inhibitrice, en mg/L) : la plus petite concentration qui empêche la croissance. On la mesure par microdilution en milieu liquide (la méthode de référence), par bandelette à gradient (E-test) ou avec un automate (VITEK 2, Phoenix).
- L'**interprétation** se fait selon les **seuils cliniques** d'**EUCAST** (Europe, et de nombreux pays d'Afrique francophone) ou du **CLSI** (États-Unis) :
  - **S** : sensible, à posologie standard,
  - **I** : chez EUCAST, depuis 2019, « sensible à **forte exposition** » (et non plus « intermédiaire »),
  - **R** : résistant.
- **ECOFF** (seuil épidémiologique) : il sépare les souches « sauvages » de celles qui ont acquis un mécanisme de résistance. C'est un seuil utile en recherche.
- Catégories de multirésistance :
  - **MDR** : non sensible à au moins 1 agent dans au moins 3 familles,
  - **XDR** : sensible à au plus 2 familles,
  - **PDR** : résistant à tout.
- Tests phénotypiques complémentaires : test de synergie pour les BLSE, **CarbaNP** ou test immunochromatographique (NG-Test CARBA 5) pour les carbapénémases, mCIM.

## 7. Les mécanismes de résistance

1. **Inactivation enzymatique** de l'antibiotique : les β-lactamases (BLSE, AmpC, carbapénémases), les enzymes qui modifient les aminosides.
2. **Modification de la cible** : mutations de *gyrA*/*parC* (quinolones), PBP2a codée par *mecA* (SARM), méthylation de l'ARNr 16S (aminosides), *mcr* (colistine).
3. **Diminution de la perméabilité** : perte de porines (OmpK35/36 chez *Klebsiella*, OprD chez *Pseudomonas*).
4. **Efflux** : des pompes qui expulsent l'antibiotique (AcrAB-TolC, MexAB-OprM).
5. **Protection de la cible** : par exemple les protéines Qnr, qui protègent la gyrase.
6. **Biofilms** et **persistance** : une tolérance qui n'est pas une résistance génétique.

Un même phénotype peut avoir **plusieurs causes**. Par exemple, une résistance aux carbapénèmes peut venir d'une carbapénémase, **ou** d'une BLSE ou d'une AmpC combinée à une perte de porines. C'est pour cela que génotype et phénotype doivent être confrontés.

## 8. Épidémiologie et One Health

- **Les pathogènes ESKAPE** : *Enterococcus faecium*, *Staphylococcus aureus*, *Klebsiella pneumoniae*, *Acinetobacter baumannii*, *Pseudomonas aeruginosa*, *Enterobacter* spp.
- La **liste OMS des bactéries prioritaires (2024)** classe au niveau « critique » les Enterobacterales résistantes aux carbapénèmes ou aux C3G, *A. baumannii* résistant aux carbapénèmes et *M. tuberculosis* résistant à la rifampicine.
- **One Health** : santé humaine, animale et environnementale sont liées (usage des antibiotiques en élevage, eaux usées, aliments).
- **Clones à haut risque** : *E. coli* ST131, *K. pneumoniae* ST147, ST258 et ST307. Ils combinent fitness et résistance.
- **Surveillance** : le système GLASS de l'OMS, les réseaux nationaux, la génomique de santé publique (PulseNet, et Africa CDC avec son programme de génomique des pathogènes).
- Vocabulaire de l'épidémiologie : prévalence, incidence, cas index, cluster (grappe), épidémie, souche, isolat, transmission nosocomiale.

## 9. Les virus (en bref)

- Le génome est à ADN ou à ARN, simple ou double brin. Les virus à ARN mutent très vite.
- Le séquençage viral se fait par **amplicons** (schéma ARTIC pour le SARS-CoV-2) ou en métagénomique. L'analyse comprend la reconstruction d'un génome **consensus**, l'attribution d'une lignée (Pangolin, Nextclade) et la phylodynamique (Nextstrain).
- Les **bactériophages** sont des virus de bactéries. Ce sont des outils de transfert de gènes, et aussi une piste thérapeutique (la phagothérapie).

## Exercices B02

1. Classez en Gram positif et Gram négatif : *E. coli*, *S. aureus*, *P. aeruginosa*, *E. faecium*, *A. baumannii*, *K. pneumoniae*.
2. Pour chacun des 6 mécanismes de résistance, donnez un exemple de gène ou de mutation, et l'antibiotique concerné.
3. Une souche de *K. pneumoniae* a une CMI au méropénème de 16 mg/L. Cherchez les seuils EUCAST actuels et interprétez ce résultat.
4. Le génome d'une souche ne contient aucune carbapénémase, mais elle est résistante à l'ertapénème. Proposez deux hypothèses et la façon de les tester.
5. Expliquez à un non-spécialiste, en 10 lignes, pourquoi la résistance aux antibiotiques est un problème « One Health ».
