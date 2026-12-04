# B08 — Les protéines : tout, des codes aux conclusions (au terminal)

> Approfondissement du module [10](../10_proteines.md), centré sur **les codes/commandes**, le **raisonnement**,
> et la chaîne complète : d'une séquence à une conclusion biologique, sans quitter le terminal.

## 1. Les codes des acides aminés (à connaître)

Une protéine est une chaîne d'**acides aminés** (aa). On les note par une lettre.

| 1 lettre | 3 lettres | Nom | Propriété | Remarque |
|:--:|:--:|------|-----------|----------|
| A | Ala | Alanine | apolaire | petit |
| R | Arg | Arginine | **chargé +** | basique |
| N | Asn | Asparagine | polaire | |
| D | Asp | Aspartate | **chargé −** | acide |
| C | Cys | Cystéine | polaire | forme des **ponts disulfure** |
| E | Glu | Glutamate | **chargé −** | acide |
| Q | Gln | Glutamine | polaire | |
| G | Gly | Glycine | apolaire | très flexible |
| H | His | Histidine | **chargé +** (faible) | souvent dans les sites actifs |
| I | Ile | Isoleucine | hydrophobe | |
| L | Leu | Leucine | hydrophobe | |
| K | Lys | Lysine | **chargé +** | basique |
| M | Met | Méthionine | hydrophobe | **codon start** (ATG) |
| F | Phe | Phénylalanine | aromatique | |
| P | Pro | Proline | spéciale | « casse » les hélices |
| S | Ser | Sérine | polaire | souvent catalytique (ex. β-lactamases) |
| T | Thr | Thréonine | polaire | |
| W | Trp | Tryptophane | aromatique | le plus gros |
| Y | Tyr | Tyrosine | aromatique | phosphorylable |
| V | Val | Valine | hydrophobe | |
| `*` | — | stop | — | fin de traduction |
| X | — | inconnu | — | base ambiguë |

**Pourquoi ces propriétés comptent.** Le repliement et la fonction viennent de la chimie des aa : les hydrophobes se cachent au cœur, les chargés et polaires restent en surface ou forment le site actif. Une **mutation** qui change une propriété (ex. Ser→Leu, polaire→hydrophobe) peut casser ou modifier la fonction — c'est le mécanisme de nombreuses résistances.

### Du gène à la protéine : la traduction, au terminal
```python
# traduire.py
from Bio.Seq import Seq
gene = Seq(open("gene.fna").read().split("\n",1)[1].replace("\n",""))
prot = gene.translate(table=11, to_stop=True)   # table 11 = bactéries ; s'arrête au 1er stop
print(prot)
```
```bash
# Sans Python, avec seqkit :
seqkit translate --translate-table 11 gene.fna > prot.faa
```
**Pourquoi `table=11`.** Le code génétique varie selon les organismes ; la **table 11** est celle des bactéries/archées (ATG, GTG, TTG comme starts). Donner la mauvaise table produit une mauvaise protéine. **Pourquoi `to_stop`.** On s'arrête au codon stop : au-delà, ce n'est plus la protéine.

### Notation d'une mutation protéique
`S83L` = **S**érine en position **83** remplacée par une **L**eucine. `GyrA S83L` est la mutation emblématique de la résistance aux fluoroquinolones. Format étendu : `p.Ser83Leu`.

---

## 2. Les formats des protéines

- **FASTA protéique** (`.faa`) : en-tête `>` puis la séquence en lettres d'aa.
- **GenBank / GFF** : la protéine est l'attribut `translation` d'un CDS (produit par Bakta/Prokka).
- **PDB / mmCIF** : coordonnées 3D (structure).
- **Stockholm / aligned FASTA** : alignements multiples.
- **HMM** : profil probabiliste d'une famille (Pfam, HMMER).

```bash
seqkit stats proteome.faa                       # nb de protéines, longueurs
seqkit fx2tab -n -l proteome.faa | sort -k2,2n  # chaque protéine et sa longueur
seqkit grep -r -n -p "beta-lactamase" proteome.faa   # chercher dans les en-têtes
seqkit grep -f ids.txt proteome.faa             # extraire une liste d'identifiants
```

---

## 3. La chaîne d'analyse complète (et pourquoi chaque étape)

```
Séquence protéique
  1. Similarité      → BLAST / DIAMOND / MMseqs2   « à quoi ça ressemble ? » (fonction probable)
  2. Domaines        → HMMER/Pfam, InterProScan     « de quels modules fonctionnels est-ce fait ? »
  3. Annotation      → eggNOG-mapper                 « fonction, GO, KEGG, EC »
  4. Propriétés      → Biopython ProtParam, SignalP  « poids, pI, signal, transmembranaire »
  5. Familles/évol.  → MMseqs2 clustering, MAFFT, IQ-TREE  « groupes et parentés »
  6. Structure 3D    → AlphaFold/ColabFold, Foldseek  « forme → mécanisme, site actif »
  7. Conclusion      → tableau + figure + interprétation
```

### Étape 1 — Similarité (fonction par homologie)
```bash
# Rapide et à grande échelle : DIAMOND contre une base curée
diamond makedb --in swissprot.faa -d swissprot
diamond blastp -q mes_proteines.faa -d swissprot -o hits.tsv --sensitive -p 8 \
  --outfmt 6 qseqid sseqid pident length qcovhsp evalue bitscore stitle
```
**Pourquoi la similarité d'abord.** « Même séquence → même fonction » est l'inférence la plus fiable en biologie. Au-delà de ~30 % d'identité sur toute la longueur, l'homologie (donc une fonction proche) est très probable. **Pourquoi DIAMOND et pas BLASTP** sur de gros jeux : même résultat, 100 à 10 000× plus vite. BLASTP reste pour la sensibilité maximale sur peu de séquences.

### Étape 2 — Domaines (les modules fonctionnels)
```bash
# Pfam via HMMER
hmmscan --cpu 8 --domtblout dom.tbl -E 1e-5 Pfam-A.hmm mes_proteines.faa > /dev/null
grep -v '^#' dom.tbl | awk '{print $4, $1, $13, $18, $19}' | column -t  # protéine, domaine, E-value, début, fin
```
**Pourquoi les domaines.** Une protéine est souvent **modulaire** : un domaine de liaison, un domaine catalytique… Identifier les domaines dit **comment** elle fonctionne, même si la séquence entière n'a pas de bon match. Un profil **HMM** capture une famille entière (plus sensible qu'une simple comparaison deux à deux).

### Étape 3 — Annotation fonctionnelle complète
```bash
emapper.py -i mes_proteines.faa -o annot --cpu 8     # eggNOG : COG, GO, KEGG, EC
```
Donne la fonction, les termes **GO** (vocabulaire des fonctions), les voies **KEGG**, le numéro **EC** (classification des enzymes, ex. `3.5.2.6` = β-lactamases).

### Étape 4 — Propriétés physico-chimiques
```python
from Bio.SeqUtils.ProtParam import ProteinAnalysis
from Bio import SeqIO
for r in SeqIO.parse("mes_proteines.faa", "fasta"):
    pa = ProteinAnalysis(str(r.seq).replace("*",""))
    print(r.id, round(pa.molecular_weight()), round(pa.isoelectric_point(),2),
          round(pa.instability_index(),1), round(pa.gravy(),2))
# → poids (Da), point isoélectrique, indice d'instabilité (>40 = instable), hydrophobie moyenne
```
Compléments : **SignalP 6** (peptide signal → protéine sécrétée ?), **DeepTMHMM** (hélices transmembranaires → protéine de membrane ?), **PSORTb** (localisation chez les bactéries). **Pourquoi** : la localisation et les propriétés orientent le rôle (une β-lactamase doit atteindre le périplasme → peptide signal attendu).

### Étape 5 — Familles et évolution
```bash
mmseqs easy-cluster mes_proteines.faa clusters tmp --min-seq-id 0.9 -c 0.8  # regrouper
mafft --auto ctxm.faa > ctxm.aln          # aligner une famille
trimal -in ctxm.aln -out ctxm.trim -automated1
iqtree2 -s ctxm.trim -m MFP -B 1000 -T AUTO   # arbre + support bootstrap
```
**Pourquoi.** Regrouper évite d'analyser 1 000 fois la même protéine ; aligner révèle les positions **conservées** (importantes, souvent catalytiques) et les positions **variables** ; l'arbre distingue les sous-familles (ex. CTX-M-1 vs CTX-M-9) et suggère l'origine évolutive.

### Étape 6 — Structure 3D (forme → mécanisme)
```bash
# D'abord : la structure existe-t-elle déjà ? (AlphaFold DB couvre presque tout UniProt)
wget https://alphafold.ebi.ac.uk/files/AF-P62593-F1-model_v4.pdb   # vérifiez la version sur le site
# Comparer des structures (bien plus sensible que la séquence) :
foldseek easy-search ma_structure.pdb afdb resultats.m8 tmp       # « BLAST des structures »
# Prédire si rien n'existe : ColabFold (GPU) : colabfold_batch sequence.fasta out/
```
**Pourquoi la structure.** La fonction vient de la **forme 3D**, pas de la séquence directement. Deux protéines de séquences très différentes peuvent avoir **la même forme** et la même fonction : **Foldseek** les trouve là où BLAST échoue. La confiance d'une prédiction AlphaFold se lit avec le **pLDDT** (>90 fiable, <50 région désordonnée).

```python
# Visualiser et situer le site actif avec PyMOL (script)
# pymol -cq script.pml
"""
fetch 1ZG4, async=0        # TEM-1 β-lactamase
hide everything; show cartoon; color grey80
select actif, resi 70+73+130+166+234     # résidus catalytiques
show sticks, actif; color red, actif
png site_actif.png, dpi=300, ray=1
"""
```

### Étape 7 — Conclure
Une conclusion rigoureuse relie les étapes : « La protéine X partage 98 % d'identité avec KPC-2 (BLAST), porte le domaine Pfam de β-lactamase de classe A (PF13354), le motif catalytique SXXK avec la Ser70 conservée (alignement), un peptide signal (SignalP) cohérent avec une localisation périplasmique, et sa structure prédite se superpose à TEM-1 (Foldseek, TM-score 0,9). → C'est très probablement une carbapénémase de classe A fonctionnelle. » Chaque affirmation est **tracée** à une commande.

---

## 4. Lien avec la résistance aux antimicrobiens (ce qui vous intéresse)

- **Détecter les protéines de résistance** dans un génome : AMRFinderPlus (module 09) compare vos protéines au *NCBI Reference Gene Catalog* (en interne, un BLAST/HMM soigné).
```bash
amrfinder -p proteines.faa -g annot.gff --plus -O Klebsiella_pneumoniae -o amr.tsv
```
- **Classer une β-lactamase** : classe A (TEM, SHV, CTX-M, **KPC** : sérine catalytique), classe B (**NDM**, VIM, IMP : métallo-enzymes à zinc), classe C (AmpC), classe D (**OXA**). La classe se lit dans les domaines/motifs et la structure.
- **Comprendre une mutation de résistance** : la cartographier sur la structure montre si elle touche le site actif (ex. une substitution dans KPC élargissant le spectre vers la ceftazidime-avibactam). C'est le pont entre génotype et phénotype (voir B05).

---

## 5. Quel outil pour quelle question (protéines)

| Question | Outil | Pourquoi lui |
|----------|-------|--------------|
| À quoi ressemble ma protéine ? (peu de séquences) | `blastp` | sensibilité maximale |
| Idem sur des millions de séquences | `diamond` / `mmseqs2` | vitesse |
| De quels domaines est-elle faite ? | `hmmscan` (Pfam) / InterProScan | profils de familles |
| Fonction, GO, KEGG, EC en masse | `eggnog-mapper` | annotation complète |
| Propriétés (poids, pI, signal) | Biopython, SignalP, DeepTMHMM | physico-chimie et localisation |
| Regrouper les redondances | `mmseqs2` / `cd-hit` | éviter les doublons |
| Aligner une famille | `mafft` (précis) / `muscle` | positions conservées |
| Arbre des protéines | `iqtree2` | modèle choisi + bootstrap |
| Structure déjà connue ? | AlphaFold DB, PDB | gratuit, immédiat |
| Prédire une structure | ColabFold / ESMFold | sans cristallographie |
| Chercher par la **forme** | `foldseek` | trouve l'homologie que la séquence rate |
| Gènes/protéines de résistance | `amrfinder`, `abricate` | bases curées AMR |

## Exercices B08

1. Traduisez un CDS avec la table 11 (Biopython **et** seqkit) et vérifiez que les deux donnent la même protéine.
2. Pour 10 protéines d'un de vos génomes : BLAST/DIAMOND contre Swiss-Prot, puis donnez la fonction la plus probable de chacune avec son identité et sa couverture.
3. Annotez leurs domaines Pfam avec `hmmscan` et reliez chaque protéine à sa famille.
4. Calculez poids, pI et instabilité de ces 10 protéines (Biopython), et dites lesquelles ont un peptide signal (SignalP) donc sont probablement sécrétées.
5. Récupérez 30 séquences CTX-M (UniProt, B07), alignez (MAFFT), nettoyez (trimAl), construisez l'arbre (IQ-TREE), et identifiez les sous-groupes.
6. Téléchargez la structure AlphaFold d'une β-lactamase, superposez-la à TEM-1 (1ZG4) dans PyMOL, repérez la Ser catalytique et produisez une figure.
7. Rédigez une conclusion « tracée » (comme au §7) pour une protéine inconnue d'un de vos assemblages.
