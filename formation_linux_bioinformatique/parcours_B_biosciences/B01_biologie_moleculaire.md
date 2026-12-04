# B01 — Biologie moléculaire essentielle

## 1. L'ADN

- L'**ADN** (acide désoxyribonucléique) est un polymère de **nucléotides**. Chaque nucléotide est formé d'un sucre (le désoxyribose), d'un phosphate et d'une **base** : A (adénine), T (thymine), G (guanine) ou C (cytosine).
- L'ADN forme une **double hélice** dont les deux brins sont **complémentaires** et **antiparallèles** :
  - **A s'apparie avec T** (2 liaisons hydrogène), **G avec C** (3 liaisons hydrogène). Un ADN riche en GC est donc plus stable, et sa température de fusion est plus élevée.
  - Un brin se lit de **5' vers 3'**. L'autre brin, lu lui aussi de 5' vers 3', est le **complément inverse** du premier.
  ```
  5'-ATGCGT-3'
  3'-TACGCA-5'     → complément inverse du brin du haut : 5'-ACGCAT-3'
  ```
- Le **taux de GC** varie selon les espèces : environ 50,8 % pour *E. coli*, 57 % pour *K. pneumoniae*, 33 % pour *S. aureus*, 66 % pour *P. aeruginosa*. C'est une « signature » utile pour repérer une contamination.
- Unités de taille : pb (paire de bases), kb (10³), Mb (10⁶), Gb (10⁹).

## 2. Les génomes

| | Bactérie (procaryote) | Humain (eucaryote) |
|---|----------------------|--------------------|
| Taille | 0,5 à 13 Mb (*E. coli* : environ 5 Mb) | environ 3,1 Gb (×2, diploïde) |
| Forme | en général **1 chromosome circulaire** + des **plasmides** | 23 paires de chromosomes linéaires |
| Densité en gènes | environ 1 gène par kb, à 85-90 % codant | environ 20 000 gènes codant des protéines, moins de 2 % de séquence codante |
| Introns | non | oui (les gènes sont découpés en exons et introns) |
| Organisation | **opérons** (plusieurs gènes transcrits ensemble) | un gène, un ARNm, et l'épissage |
| Localisation | cytoplasme (nucléoïde) | noyau, plus l'ADN des mitochondries |

- **Plasmide** : une petite molécule d'ADN circulaire (de 2 à plus de 300 kb), autonome. Il porte souvent des gènes de **résistance** et peut passer d'une bactérie à l'autre.
- **Éléments mobiles** : séquences d'insertion (IS), **transposons** (Tn), **intégrons** (des « cassettes » de gènes de résistance), phages intégrés (prophages), îlots génomiques.

## 3. Le dogme central : ADN → ARN → protéine

### Réplication
L'ADN polymérase copie l'ADN (de 5' vers 3') avant chaque division. Ses erreurs, rares mais réelles, produisent des **mutations**.

### Transcription (ADN → ARN)
- L'**ARN polymérase** se fixe sur un **promoteur**. Chez les bactéries, c'est le facteur σ qui reconnaît les boîtes −35 et −10.
- L'**ARN** diffère de l'ADN : sucre ribose, base **U** (uracile) à la place de T, un seul brin.
- Les types d'ARN : ARNm (messager), ARNt (de transfert), **ARNr** (ribosomique : 16S, 23S et 5S chez les bactéries).

### Traduction (ARNm → protéine)
- Le **ribosome** (70S chez les bactéries, 80S chez les eucaryotes) lit l'ARNm par **codons** de 3 bases.
- Chez les bactéries, le ribosome se fixe sur la séquence de **Shine-Dalgarno**, juste avant le codon de départ.
- 4³ = **64 codons** codent **20 acides aminés** et **3 codons stop** : le code est **redondant** (dégénéré).
- Codon de départ : **ATG** (méthionine). Chez les bactéries, on trouve aussi GTG et TTG.
- Codons stop : **TAA, TAG, TGA**.
- **Table génétique 11** : celle des bactéries, des archées et des plastes. Les bioinformaticiens l'indiquent aux outils, par exemple avec `translate(table=11)`.
- **Cadre de lecture (ORF)** : chaque brin a 3 cadres possibles, soit 6 au total. Un gène est un ORF qui va d'un codon de départ à un codon stop.

```python
from Bio.Seq import Seq
s = Seq("ATGAAACGCATTAGCACCACCATTACCACCACCATCACCATTACCACAGGTAACGGTGCGGGCTGA")
print(s.translate(table=11))            # MKRISTTITTTITITTGNGAG*
print(s.reverse_complement())
```

### Les protéines
Une chaîne d'acides aminés se replie en structure 3D : c'est la **structure qui détermine la fonction** (enzyme, transporteur, structure, régulation). Voir le module 10.

## 4. Régulation de l'expression des gènes

- **Opéron lac** : l'exemple classique d'un gène activé seulement en présence de lactose.
- Les **régulateurs** (activateurs, répresseurs), les petits ARN, le *quorum sensing*.
- Exemple en lien avec la résistance : la surexpression d'une **pompe à efflux** (AcrAB-TolC) quand son régulateur est muté, ou d'**AmpC** quand son répresseur est inactivé.

## 5. Les mutations et la variation génétique

| Type | Exemple | Conséquence possible |
|------|---------|----------------------|
| **Substitution (SNP)** | C → T | **silencieuse** (même acide aminé), **faux-sens** (autre acide aminé), **non-sens** (apparition d'un stop) |
| **Insertion / délétion (indel)** | +1 base | **décalage du cadre de lecture**, qui donne souvent une protéine non fonctionnelle |
| Grand réarrangement | duplication, inversion, délétion | changement du nombre de copies d'un gène |
| Insertion d'un élément IS | IS dans un gène de porine | perte de la porine (moins de perméabilité) |

Notation des mutations protéiques : **S83L** dans GyrA signifie que la sérine en position 83 est remplacée par une leucine. Cette mutation est associée à la résistance aux fluoroquinolones.

### Le transfert horizontal de gènes (HGT) : comment la résistance se propage
- **Transformation** : la bactérie capte de l'ADN libre dans son environnement.
- **Transduction** : l'ADN est transporté par un phage.
- **Conjugaison** : un plasmide passe d'une bactérie à l'autre par contact (pilus). C'est **le principal moteur** de la diffusion des carbapénémases (KPC, NDM, OXA-48).

## 6. Les techniques de base du laboratoire

### PCR (réaction de polymérisation en chaîne)
Elle amplifie une région d'ADN, choisie grâce à deux **amorces** (primers) d'environ 18 à 25 nucléotides. Chaque cycle comporte trois étapes :
1. **Dénaturation** à environ 95 °C : les deux brins se séparent,
2. **Hybridation** entre 50 et 65 °C : les amorces se fixent sur leur cible,
3. **Élongation** à 72 °C : la polymérase *Taq* synthétise le nouveau brin.

On réalise de 25 à 35 cycles, ce qui donne environ 2ⁿ copies.

Il existe plusieurs variantes :
- **qPCR** (en temps réel) : elle quantifie l'ADN grâce au **Ct**, le cycle auquel la fluorescence dépasse un seuil. Plus il y a d'ADN au départ, plus le Ct est bas.
- **RT-PCR** : elle part de l'ARN, qui est d'abord converti en ADN complémentaire (ADNc).
- **PCR multiplexe** : elle cible plusieurs gènes en même temps (par exemple pour détecter plusieurs carbapénémases).

### Électrophorèse sur gel
L'ADN est chargé négativement : il migre vers le pôle + à travers un gel d'agarose. Les petits fragments migrent plus loin. On compare les bandes à un **marqueur de taille** (une « échelle » de fragments connus).

### Autres techniques à connaître
Le clonage (vecteur, transformation), l'enzyme de restriction, le séquençage Sanger (voir B03), les puces à ADN (microarrays), CRISPR-Cas9 (l'édition de gènes), le Western blot (pour les protéines) et ELISA (pour les anticorps).

## 7. Les gènes à connaître (contexte AMR)

| Gène | Produit | Effet |
|------|---------|-------|
| blaTEM, blaSHV | β-lactamase de classe A | Résistance aux pénicillines (les variants BLSE touchent aussi les céphalosporines) |
| **blaCTX-M-15** | BLSE (β-lactamase à spectre étendu) | Résistance aux céphalosporines de 3e génération ; très répandue en Afrique |
| **blaKPC**, **blaNDM**, **blaOXA-48**, blaVIM, blaIMP | Carbapénémases | Résistance aux carbapénèmes, souvent les antibiotiques de dernier recours |
| mecA | PBP2a | SARM : *S. aureus* résistant à la méticilline |
| vanA | Modification de la cible des glycopeptides | ERV : entérocoque résistant à la vancomycine |
| mcr-1 | Modification du lipide A | Résistance à la colistine, portée par un plasmide |
| gyrA, parC (mutations) | Topoisomérases modifiées | Résistance aux fluoroquinolones |
| 16S rRNA (rrs) | ARN ribosomique | Gène de référence pour l'identification des espèces (V1-V9 : régions variables) |

## Exercices B01

1. Écrivez le complément inverse de `5'-GATTACAGGC-3'`, puis vérifiez-le avec `rev | tr` (module 02).
2. Traduisez à la main les 4 premiers codons de `ATGGCTTCAGGA` avec la table du code génétique.
3. Une mutation transforme `TGG` (Trp) en `TGA`. Quel type de mutation est-ce, et quelle est sa conséquence ?
4. Expliquez pourquoi une insertion d'une base est souvent plus grave qu'une substitution.
5. Expliquez en 5 lignes comment un gène blaNDM peut passer d'une *K. pneumoniae* à une *E. coli* dans l'intestin d'un patient.
6. Calculez le nombre de copies après 30 cycles de PCR, en partant de 10 copies et en supposant une efficacité parfaite.
