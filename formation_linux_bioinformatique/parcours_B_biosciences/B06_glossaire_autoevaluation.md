# B06 — Glossaire et auto-évaluation

## 1. Glossaire (les termes à connaître)

### Biologie moléculaire
- **Nucléotide** : brique de l'ADN/ARN (base + sucre + phosphate).
- **Paire de bases (pb)** : A-T et G-C ; unité de longueur d'un acide nucléique.
- **Taux de GC** : proportion de G et C ; signature d'une espèce.
- **Brin 5'→3'** : sens de lecture d'un acide nucléique.
- **Complément inverse** : séquence de l'autre brin, lue dans le bon sens.
- **Gène** : segment d'ADN codant un produit (protéine ou ARN).
- **Codon** : triplet de bases codant un acide aminé.
- **Cadre de lecture (ORF)** : suite de codons d'un départ (ATG) à un stop.
- **Table 11** : code génétique des bactéries.
- **Opéron** : groupe de gènes transcrits ensemble (bactéries).
- **Plasmide** : ADN circulaire extrachromosomique, souvent porteur de résistances.
- **Transfert horizontal (HGT)** : transformation, transduction, conjugaison.
- **SNP** : variation d'une seule base.
- **Indel** : insertion ou délétion ; décale le cadre de lecture.
- **Mutation faux-sens / non-sens / silencieuse** : change / stoppe / ne change pas l'acide aminé.

### Microbiologie
- **Gram +/−** : classification selon la paroi.
- **Isolat / souche** : un microorganisme cultivé à partir d'un échantillon.
- **CMI** : concentration minimale inhibitrice.
- **S / I / R** : sensible / sensible à forte exposition / résistant (EUCAST).
- **ECOFF** : seuil séparant les souches sauvages des souches ayant acquis une résistance.
- **BLSE** : β-lactamase à spectre étendu.
- **Carbapénémase** : enzyme dégradant les carbapénèmes (KPC, NDM, OXA-48…).
- **MDR / XDR / PDR** : multi- / ultra- / pan-résistant.
- **MLST / ST** : typage par séquences ; ST = type de séquence (ex. ST131).
- **cgMLST** : MLST du génome core (plus fin).
- **ANI** : identité nucléotidique moyenne ; > 95 % = même espèce.
- **ESKAPE** : groupe de pathogènes multirésistants prioritaires.
- **One Health** : santé humaine-animale-environnementale liée.

### Séquençage
- **WGS** : séquençage du génome complet.
- **NGS** : séquençage à haut débit.
- **Lecture (read)** : une séquence produite par le séquenceur.
- **Lectures appariées (paired-end)** : R1 et R2, les deux bouts d'un fragment.
- **Librairie** : fragments d'ADN + adaptateurs, prêts à séquencer.
- **Adaptateur / index (code-barres)** : séquences ajoutées pour séquencer et identifier l'échantillon.
- **Démultiplexage** : séparer les lectures par échantillon selon les index.
- **Basecalling** : traduire le signal en bases (surtout Nanopore).
- **Couverture / profondeur** : nombre moyen de lectures par position.
- **Score Phred (Q)** : qualité d'une base ; Q30 = 1 erreur sur 1000.
- **Index hopping** : attribution d'une lecture au mauvais échantillon.
- **Basse / haute biomasse** : peu / beaucoup d'ADN dans l'échantillon.

### Analyse
- **FASTA / FASTQ / BAM / VCF / GFF / BED** : formats (module 08).
- **Trimming** : nettoyage des lectures (adaptateurs, mauvaise qualité).
- **Assemblage de novo** : reconstruire le génome sans référence.
- **Contig / scaffold** : fragment contigu / fragments ordonnés.
- **N50** : longueur telle que la moitié de l'assemblage est dans des contigs de cette taille ou plus.
- **Annotation** : localiser et nommer les gènes.
- **Pangénome** : ensemble des gènes d'un groupe (core + accessoire).
- **Phylogénie / arbre** : représentation des parentés.
- **Distance en SNP** : nombre de différences entre deux génomes.
- **Métagénomique** : séquencer tout l'ADN d'un milieu.
- **Résistome** : ensemble des gènes de résistance d'un échantillon.

### Bases de données et science
- **INSDC** : NCBI + ENA + DDBJ.
- **BioProject / BioSample / Run (SRR) / Assembly (GCA/GCF)** : hiérarchie d'un dépôt.
- **RefSeq** : sélection curée du NCBI.
- **Accession / version** : identifiant d'une entrée (ex. `NC_000913.3`).
- **Swiss-Prot / TrEMBL** : UniProt curé / automatique.
- **pLDDT** : confiance d'une prédiction AlphaFold.
- **FAIR** : Facile à trouver, Accessible, Interopérable, Réutilisable.
- **H0 / H1** : hypothèse nulle / alternative.
- **p** : probabilité du résultat si H0 est vraie.
- **IC à 95 %** : intervalle de confiance.
- **OR / RR** : rapport de cotes / de risques.
- **Facteur de confusion** : variable qui brouille une association.
- **FDR** : taux de faux positifs attendu après correction (tests multiples).
- **IMRaD** : Introduction, Méthodes, Résultats, Discussion.

## 2. Auto-évaluation (40 questions)

Répondez sans regarder, puis vérifiez dans les modules indiqués.

### Biologie moléculaire (B01)
1. Donnez le complément inverse de `5'-ACGTTGCA-3'`.
2. Combien de codons, combien d'acides aminés, combien de codons stop ?
3. Pourquoi une insertion d'1 base est-elle souvent plus grave qu'une substitution ?
4. Quels sont les 3 mécanismes de transfert horizontal ? Lequel diffuse surtout les carbapénémases ?
5. Que signifie la notation GyrA S83L ?
6. Quelle table de traduction pour les bactéries ?

### Microbiologie (B02)
7. Différence de paroi entre Gram + et Gram −, et conséquence pour les antibiotiques.
8. Citez 3 cibles d'antibiotiques et une famille pour chacune.
9. Qu'est-ce que la CMI ? Que signifient S, I, R chez EUCAST depuis 2019 ?
10. Citez les 6 mécanismes de résistance, avec un exemple chacun.
11. Une souche résiste aux carbapénèmes sans carbapénémase : deux explications ?
12. Qu'est-ce que l'ANI, et quel seuil pour une espèce ?
13. Que veut dire « One Health » ?
14. Quelle méthode identifie une bactérie en quelques minutes en routine ?

### Séquençage (B03)
15. Les étapes, du prélèvement au FASTQ.
16. Rôle de l'extraction ; que mesurent Qubit et NanoDrop ?
17. Que signifient A260/280 = 1,8 et A260/230 = 2,0 ?
18. Qu'est-ce qu'une librairie ? À quoi servent les index ?
19. Comment fonctionne le séquençage par synthèse d'Illumina ?
20. Pourquoi la qualité baisse-t-elle en fin de lecture Illumina ?
21. Pourquoi des queues poly-G avec la chimie à 2 couleurs ?
22. Comment fonctionne Nanopore ? Quel est son type d'erreur caractéristique ?
23. Quand choisir Nanopore plutôt qu'Illumina ?
24. Qu'est-ce qu'une lecture HiFi (PacBio) ?
25. Calculez la couverture : 2 M de paires 2×150 sur un génome de 5 Mb.
26. Combien de paires 2×150 pour 100× sur 4,8 Mb ?
27. À quoi sert un témoin négatif d'extraction ? Un témoin positif ?
28. Qu'est-ce qu'un effet de lot, et comment le limiter ?

### Bases de données (B04)
29. Que sont BioProject, BioSample, SRR, GCA/GCF ?
30. Différence entre GenBank et RefSeq.
31. Où trouver les carbapénémases circulant dans un pays ? (une base précise)
32. Différence entre Swiss-Prot et TrEMBL.
33. Que lit-on avec le pLDDT ?
34. Un piège majeur des données publiques d'AMR ?
35. Que faut-il filtrer avant de déposer des lectures d'échantillons cliniques ?

### Hypothèse et analyse (B05)
36. Transformez « l'hôpital a un problème de résistance » en hypothèse testable (avec H0).
37. Fisher ou χ² : lequel pour un petit tableau 2×2 ? Pourquoi ?
38. Que signifie p < 0,05 ? Que ne signifie-t-il pas ?
39. Pourquoi « faible distance en SNP » ne prouve-t-il pas une transmission ?
40. Citez 4 éléments qui rendent une analyse reproductible.

## 3. Réponses (sélection)

1. `5'-TGCAACGT-3'`.
2. 64 codons, 20 acides aminés, 3 stop.
3. L'insertion **décale le cadre de lecture** : tous les codons suivants changent, souvent avec un stop prématuré.
4. Transformation, transduction, conjugaison ; la **conjugaison** (plasmides).
5. Sérine → Leucine en position 83 de GyrA (résistance aux fluoroquinolones).
6. Table **11**.
9. CMI = plus petite concentration qui inhibe la croissance ; S = sensible (dose standard), I = sensible à forte exposition, R = résistant.
12. ANI = identité nucléotidique moyenne entre deux génomes ; **> 95 %** = même espèce.
17. ADN pur (260/280 ≈ 1,8) et peu de sels/solvants (260/230 ≈ 2,0) : extraction de bonne qualité.
20. **Déphasage** (phasing/prephasing) : les molécules d'un cluster se désynchronisent.
22. L'ADN passe dans un pore, modifie un courant, qu'un réseau de neurones traduit en bases ; erreurs surtout sur les **homopolymères** (indels).
25. 2 000 000 × 2 × 150 / 5 000 000 = **120×**.
26. 100 × 4 800 000 / 300 = **1 600 000 paires**.
34. Les données publiques sont **biaisées** : on séquence surtout les cas problématiques et les épidémies → ce n'est pas une prévalence de population.
38. p < 0,05 : « si H0 était vraie, un tel résultat serait rare ». Ne signifie **pas** « effet important » ni « H1 prouvée » ; toujours donner la taille d'effet et l'IC.
39. La phylogénie montre une **parenté compatible** avec une transmission, pas qui a transmis à qui, ni le sens ; il faut l'épidémiologie de terrain.
40. Git, environnements figés, workflow qui régénère tout, README avec versions et accessions (et dépôt des données).

Les autres réponses sont dans les modules B01 à B05. Si vous répondez juste à au moins 34 questions sur 40 sans aide, vous avez les bases solides que vous visiez.
