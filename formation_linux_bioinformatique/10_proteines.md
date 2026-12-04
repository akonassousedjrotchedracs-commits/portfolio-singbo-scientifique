# Module 10 — Protéines : similarité, domaines, alignements, structures

```bash
mamba create -n prot -y blast diamond hmmer mafft muscle trimal iqtree seqkit cd-hit mmseqs2 foldseek
mamba activate prot
```

## 1. Rappels utiles

- Il existe 20 acides aminés, notés avec un code à une lettre (A, R, N, D, C, Q, E, G, H, I, L, K, M, F, P, S, T, W, Y, V). `*` indique un codon stop.
- Une protéine s'organise en quatre niveaux de structure : primaire (la séquence), secondaire (hélices α, feuillets β), tertiaire (le repliement 3D) et quaternaire (l'assemblage de sous-unités).
- **Homologie** : deux protéines partagent un ancêtre commun. Il faut distinguer les **orthologues** (séparés par une spéciation) des **paralogues** (issus d'une duplication). Au-delà de 30 % d'identité sur toute la longueur, l'homologie est probable.
- Exemples AMR : les β-lactamases se répartissent en classes A (TEM, SHV, CTX-M, KPC), B (métallo : NDM, VIM, IMP), C (AmpC) et D (OXA).

## 2. BLAST : rechercher des séquences similaires

| Programme | Requête | Base |
|-----------|---------|------|
| blastn | nucléotides | nucléotides |
| blastp | protéine | protéines |
| blastx | nucléotides traduits | protéines |
| tblastn | protéine | nucléotides traduits |
| tblastx | nucléotides traduits | nucléotides traduits |

```bash
# Créer une base locale
makeblastdb -in proteome.faa -dbtype prot -out db/proteome -parse_seqids
# Chercher
blastp -query kpc2.faa -db db/proteome -evalue 1e-10 -num_threads 8 \
       -outfmt "6 qseqid sseqid pident length qcovs evalue bitscore stitle" \
       -max_target_seqs 50 > kpc2_hits.tsv
# Interroger les serveurs du NCBI sans base locale (lent, pour quelques séquences)
blastp -query q.faa -db swissprot -remote -outfmt 6
# Récupérer les bases préformatées du NCBI
update_blastdb.pl --decompress swissprot
```
Comment lire un résultat :
- **e-value** : nombre de résultats aussi bons attendus par hasard. Moins de 1e-5 est significatif, moins de 1e-30 indique une très forte similarité.
- **bitscore** : il ne dépend pas de la taille de la base, c'est donc la valeur à comparer.
- **pident** et **qcovs** : il faut regarder les deux ensemble. 100 % d'identité sur 20 % de la protéine ne veut pas dire grand-chose.

**DIAMOND** est 100 à 10 000 fois plus rapide que BLASTP pour de gros volumes :
```bash
diamond makedb --in uniref90.fasta -d uniref90
diamond blastp -q proteome.faa -d uniref90 -o hits.tsv --sensitive -p 16 --outfmt 6
```
**MMseqs2** permet à la fois la recherche et le regroupement (clustering) de millions de séquences :
```bash
mmseqs easy-search q.faa db.faa res.m8 tmp
mmseqs easy-cluster prot.faa clusters tmp --min-seq-id 0.9 -c 0.8
cd-hit -i prot.faa -o nr90.faa -c 0.9 -n 5        # alternative classique
```

## 3. Domaines et familles : HMMER, Pfam, InterProScan

```bash
wget https://ftp.ebi.ac.uk/pub/databases/Pfam/current_release/Pfam-A.hmm.gz
gunzip Pfam-A.hmm.gz && hmmpress Pfam-A.hmm
hmmscan --cpu 8 --domtblout domaines.tbl -E 1e-5 Pfam-A.hmm proteines.faa > /dev/null
grep -v '^#' domaines.tbl | awk '{print $4, $1, $13, $18, $19}' | column -t   # protéine, domaine, i-Evalue, début, fin

# Construire votre propre profil HMM à partir d'un alignement
hmmbuild kpc.hmm kpc_aln.sto
hmmsearch --tblout hits.tbl -E 1e-10 kpc.hmm proteome.faa
```
**InterProScan** combine Pfam, PROSITE, SMART, CDD, PANTHER, les annotations GO, etc. :
```bash
interproscan.sh -i proteines.faa -f tsv,gff3 -goterms -pa -cpu 8 -d results/ips
```
Annotation fonctionnelle à grande échelle : **eggNOG-mapper** (`emapper.py -i prot.faa -o sortie --cpu 16`), qui fournit COG, GO, KEGG et EC.

Autres prédictions utiles :
- peptide signal : **SignalP 6**,
- hélices transmembranaires : **DeepTMHMM**,
- localisation subcellulaire : **PSORTb** (chez les bactéries),
- propriétés physico-chimiques : Biopython `ProtParam`, ou ExPASy ProtParam en ligne.

## 4. Alignements multiples et phylogénie des protéines

```bash
seqkit grep -r -n -p "CTX-M" toutes.faa > ctxm.faa
mafft --auto --thread 8 ctxm.faa > ctxm.aln          # ou : mafft --localpair --maxiterate 1000 (L-INS-i, plus précis)
muscle -align ctxm.faa -output ctxm_muscle.aln        # syntaxe de MUSCLE v5
trimal -in ctxm.aln -out ctxm.trim.aln -automated1    # retirer les colonnes peu fiables
iqtree2 -s ctxm.trim.aln -m MFP -B 1000 -T AUTO       # choisit le meilleur modèle (LG, WAG, JTT…)
```
Pour visualiser : **Jalview** et **AliView** (alignements), **iTOL** et **ggtree** (arbres), ESPript (figures de publication).

## 5. Structures 3D

### Prédire une structure
- **AlphaFold DB** : regardez d'abord si la structure est déjà prédite (UniProt, onglet *Structure*).
- **ColabFold** (AlphaFold2 + MMseqs2, gratuit sur Google Colab ou en local sur GPU) :
  ```bash
  colabfold_batch sequence.fasta sortie/      # localcolabfold, nécessite un GPU
  ```
- **AlphaFold 3** (serveur web, complexes avec ligands et ADN), **ESMFold** (très rapide), **Boltz** et **Chai-1** (modèles ouverts pour les complexes et les ligands).
- La confiance se lit avec le **pLDDT** (plus de 90 : très fiable ; moins de 50 : région désordonnée) et avec le **PAE** pour la position relative des domaines.

### Comparer et rechercher des structures
```bash
foldseek easy-search query.pdb afdb_db resultats.m8 tmp     # « BLAST des structures »
TMalign a.pdb b.pdb                                         # TM-score > 0,5 : même repliement
```

### Visualiser et analyser
- **PyMOL** (`mamba install -c conda-forge pymol-open-source`), **ChimeraX** (UCSF), **Mol\*** (dans le navigateur, sur rcsb.org).
- Commandes PyMOL de base :
  ```
  fetch 1ZG4
  hide everything ; show cartoon ; color spectrum
  select site, resi 70+73+130+166+234 ; show sticks, site
  png figure.png, dpi=300, ray=1
  ```
- Avec Python : **Biopython** (`Bio.PDB`), **MDAnalysis**, **ProDy**.

### Aller plus loin (niveau expert)
- **Amarrage moléculaire (docking)** : AutoDock Vina (`vina --receptor r.pdbqt --ligand l.pdbqt --config conf.txt`), à préparer avec Open Babel ou Meeko ; outils récents : DiffDock, Boltz.
- **Dynamique moléculaire** : GROMACS (`gmx pdb2gmx`, `gmx grompp`, `gmx mdrun`), OpenMM.
- **Mutations ponctuelles et stabilité** : FoldX, ou visualisation de l'effet d'une mutation de résistance (par exemple une substitution dans KPC qui modifie le profil de résistance à la ceftazidime-avibactam).

## Exercices du module 10

1. Téléchargez la séquence protéique de KPC-2 (UniProt), puis lancez un BLASTP contre le protéome Bakta de vos assemblages du module 09.
2. Annotez les domaines Pfam de toutes les β-lactamases trouvées avec `hmmscan`.
3. Récupérez 30 séquences CTX-M, alignez-les avec MAFFT, nettoyez l'alignement avec trimAl, construisez un arbre IQ-TREE et identifiez les groupes CTX-M-1, -2, -9…
4. Téléchargez la structure de TEM-1 (1ZG4) et la prédiction AlphaFold d'une autre β-lactamase de classe A. Superposez-les dans PyMOL (`align`) et donnez le RMSD.
5. Repérez le site actif (Ser70) et faites une figure de qualité publication.
6. Avec Biopython, calculez le poids moléculaire, le point isoélectrique et l'indice d'instabilité de 10 protéines AMR.
