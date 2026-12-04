# Module 08 — Formats de fichiers et bases de données biologiques

## 1. Les technologies de séquençage (pour comprendre les données)

| Technologie | Lectures | Longueur | Précision | Usage typique |
|-------------|----------|----------|-----------|---------------|
| **Illumina** (MiSeq, NextSeq, NovaSeq) | courtes, appariées (R1/R2) | 2×150 à 2×300 pb | plus de 99,9 % | génomes bactériens, variants, ARN-seq, 16S |
| **Oxford Nanopore** (MinION, PromethION) | longues | 1 kb à plus de 100 kb | plus de 99 % avec la chimie R10.4.1 et les modèles *sup* | assemblage complet, plasmides, terrain |
| **PacBio HiFi** (Revio) | longues et précises | 15 à 25 kb | plus de 99,9 % | génomes de référence |
| Sanger | une séquence | environ 1 kb | très élevée | vérification d'un gène, d'un clone |

Notions clés :
- **Profondeur (couverture)** = (nombre de lectures × longueur) / taille du génome. Visez 50 à 100× pour un génome bactérien en Illumina.
- **Score de qualité Phred** : Q = −10 log₁₀(P(erreur)). Q20 correspond à 1 % d'erreur, Q30 à 0,1 %.

## 2. Les formats à connaître par cœur

### FASTA : des séquences
```
>NC_000913.3 Escherichia coli str. K-12 substr. MG1655, complete genome
AGCTTTTCATTCTGACTGCAACGGGCAATATGTCTCTGTGTGGATTAAAAAAAGAGTGTCTGATAGCAGC
TTCTGAACTGGTTACCTGCCGTGAGTAAATTAAAATTTTATTGACTTAGGTCACTAAATACTTTAACCAA
```
Extensions : `.fa`, `.fasta`, `.fna` (nucléotides), `.faa` (protéines), `.ffn` (gènes).

### FASTQ : des lectures avec leur qualité (4 lignes par lecture)
```
@M00123:45:000000000-A1B2C:1:1101:15589:1331 1:N:0:1
GATTTGGGGTTCAAAGCAGTATCGATCAAATAGTAAATCCATTTGTTCAACTCACAGTTT
+
!''*((((***+))%%%++)(%%%%).1***-+*''))**55CCF>>>>>>CCCCCCC65
```
Ligne 1 : identifiant ; ligne 2 : séquence ; ligne 3 : `+` ; ligne 4 : qualités (code ASCII de chaque caractère − 33).

### SAM / BAM / CRAM : des alignements
- **SAM** est textuel, **BAM** est sa version binaire compressée (à trier et indexer), **CRAM** est encore plus compact (il s'appuie sur la référence).
- Les 11 colonnes obligatoires : `QNAME FLAG RNAME POS MAPQ CIGAR RNEXT PNEXT TLEN SEQ QUAL`.
- Le **FLAG** est un champ de bits (4 = non alignée, 16 = brin inverse, 256 = alignement secondaire…). Décodez-le avec `samtools flags 99`.
- La chaîne **CIGAR** décrit l'alignement : `76M2I20M` signifie 76 correspondances, 2 insertions, puis 20 correspondances.

### VCF : des variants
```
##fileformat=VCFv4.2
#CHROM  POS     ID  REF  ALT  QUAL  FILTER  INFO           FORMAT  S1
NC_000913.3  2337  .  C  T  228  PASS  DP=87;AF=1  GT:DP  1:87
```

### GFF3 / GTF : des annotations (9 colonnes séparées par des tabulations)
```
seqid  source  type  start  end  score  strand  phase  attributes
contig_1  Bakta  CDS  337  2799  .  +  0  ID=ABC_00010;Name=thrA;product=aspartate kinase
```
Les coordonnées commencent à **1** et la fin est incluse.

### BED : des intervalles
```
chr1  1000  2000  gene_X  0  +
```
Les coordonnées commencent à **0** et la fin est exclue. Cette différence avec GFF est un piège très classique !

### GenBank (.gbk)
C'est un format riche : séquence, annotations et métadonnées. Il est utilisé comme référence par snippy et produit par Prokka et Bakta.

### Autres formats
- **Newick** (`.nwk`) pour les arbres : `((A:0.1,B:0.2):0.05,C:0.3);`
- **PDB** / **mmCIF** pour les structures 3D,
- **Stockholm** et **aligned FASTA** pour les alignements multiples,
- **HDF5** / **h5ad** pour la single-cell,
- **TSV/CSV** pour les tableaux de résultats.

## 3. Les outils incontournables pour manipuler ces formats

```bash
mamba create -n tools -y seqkit samtools bcftools bedtools htslib csvtk entrez-direct ncbi-datasets-cli sra-tools
```

### seqkit (FASTA/FASTQ)
```bash
seqkit stats -a *.fastq.gz                 # nombre de lectures, longueurs, N50, Q30
seqkit fx2tab -n -l -g genome.fa           # nom, longueur et GC de chaque séquence
seqkit seq -m 500 contigs.fa > long.fa     # ne garder que les séquences ≥ 500 pb
seqkit grep -r -p "blaKPC" prot.faa        # chercher dans les noms
seqkit grep -f ids.txt seqs.fa             # extraire une liste d'identifiants
seqkit subseq --chr contig_1 -r 100:500 genome.fa
seqkit translate cds.fna
seqkit rmdup -s seqs.fa                    # supprimer les séquences en double
seqkit sample -p 0.1 reads.fq.gz           # sous-échantillonner à 10 %
seqkit split2 -p 4 seqs.fa                 # découper en 4 fichiers
seqkit sort -l -r contigs.fa               # trier par longueur décroissante
```

### samtools / bcftools / bedtools
```bash
samtools view -b -q 30 -F 4 in.bam > filtre.bam   # MAPQ ≥ 30 et lectures alignées
samtools sort -@ 8 -o tri.bam in.bam && samtools index tri.bam
samtools flagstat tri.bam ; samtools idxstats tri.bam
samtools depth -a tri.bam | awk '{s += $3} END {print s/NR}'   # profondeur moyenne
samtools coverage tri.bam
samtools faidx genome.fa ; samtools faidx genome.fa contig_1:1-500

bcftools view -i 'QUAL>30 && INFO/DP>10' var.vcf.gz
bcftools query -f '%CHROM\t%POS\t%REF\t%ALT\n' var.vcf.gz
bcftools stats var.vcf.gz > stats.txt
bgzip var.vcf && tabix -p vcf var.vcf.gz

bedtools intersect -a variants.bed -b genes.bed -wa -wb
bedtools getfasta -fi genome.fa -bed regions.bed
bedtools genomecov -ibam tri.bam -bga
```

## 4. Les bases de données : laquelle pour quoi ?

### Séquences et génomes
| Base | Contenu | Accès |
|------|---------|-------|
| **NCBI GenBank / RefSeq** | Toutes les séquences (RefSeq = la version curée, sans redondance) | `datasets`, Entrez Direct |
| **NCBI SRA / ENA / DDBJ** | Lectures brutes (FASTQ) | `prefetch`/`fasterq-dump`, ENA FTP |
| **Ensembl / Ensembl Bacteria** | Génomes annotés | FTP, API REST |
| **BV-BRC** (ex-PATRIC) | Génomes bactériens, AMR, métadonnées | site web, CLI |
| **GTDB** | Taxonomie bactérienne fondée sur les génomes | GTDB-Tk |
| **PubMLST** | Schémas MLST et cgMLST | `mlst`, site web |
| **Pathogenwatch**, **Enterobase** | Surveillance des pathogènes, typage | sites web |

### Résistance aux antimicrobiens (AMR) et virulence
| Base | Utilisée par |
|------|--------------|
| **NCBI Reference Gene Catalog** (AMRFinderPlus) | `amrfinder` : la référence internationale |
| **CARD** (Comprehensive Antibiotic Resistance Database) | RGI, ABRicate |
| **ResFinder / PointFinder** (DTU) | ResFinder, ABRicate |
| **VFDB** (Virulence Factor Database) | ABRicate |
| **PlasmidFinder** | ABRicate, MOB-suite |

### Protéines, structures, fonctions
| Base | Contenu |
|------|---------|
| **UniProt** (Swiss-Prot curée + TrEMBL) | Séquences et fonctions des protéines |
| **PDB** (RCSB, PDBe) | Structures 3D expérimentales |
| **AlphaFold DB** | Plus de 200 millions de structures prédites |
| **Pfam** (aujourd'hui intégrée à **InterPro**) | Familles et domaines protéiques (profils HMM) |
| **InterPro** | Méta-base de domaines (Pfam, PROSITE, SMART, CDD…) |
| **KEGG**, **MetaCyc**, **Reactome** | Voies métaboliques |
| **Gene Ontology (GO)** | Vocabulaire des fonctions |
| **eggNOG** | Orthologues et annotation fonctionnelle |
| **STRING** | Interactions protéine-protéine |
| **ChEMBL**, **PubChem**, **DrugBank** | Molécules et médicaments |

### Microbiome et taxonomie
**SILVA** et **Greengenes2** (ARN 16S/18S), **Kraken2/Bracken** (bases préconstruites), **NCBI Taxonomy**.

### Littérature
**PubMed**, **Europe PMC**, **bioRxiv** (prépublications).

## 5. Télécharger des données en ligne de commande

### NCBI Datasets (génomes)
```bash
datasets download genome accession GCF_000005845.2 --include genome,gff3,protein,gbff --filename ecoli_k12.zip
unzip ecoli_k12.zip -d ecoli_k12
datasets summary genome taxon "Klebsiella pneumoniae" --reference | head
datasets download genome taxon "Klebsiella pneumoniae" --assembly-level complete --dehydrated --filename kpn.zip
```

### Entrez Direct (requêtes sur toutes les bases NCBI)
```bash
esearch -db nucleotide -query "blaNDM-1[gene] AND Klebsiella[organism]" | efetch -format fasta > ndm1.fa
esearch -db protein -query "KPC-2 carbapenemase" | efetch -format fasta | head
esearch -db pubmed -query "carbapenemase Benin" | efetch -format abstract
efetch -db nucleotide -id NC_000913.3 -format gb > ecoli.gbk
```
> Créez une clé API NCBI (gratuite) et exportez `NCBI_API_KEY` : vous passerez de 3 à 10 requêtes par seconde.

### SRA / ENA (lectures brutes)
```bash
prefetch SRR1234567
fasterq-dump --split-files --threads 8 SRR1234567 && pigz SRR1234567_*.fastq
# Alternative souvent plus rapide : télécharger directement depuis l'ENA
curl -s "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=SRR1234567&result=read_run&fields=fastq_ftp" \
  | tail -n +2 | cut -f2 | tr ';' '\n' | sed 's|^|https://|' | xargs -n1 wget -c
```

### UniProt (API REST)
```bash
curl -s "https://rest.uniprot.org/uniprotkb/P0A9Q7.fasta"
curl -s "https://rest.uniprot.org/uniprotkb/search?query=gene:blaTEM+AND+reviewed:true&format=tsv&fields=accession,protein_name,organism_name,length"
```

### PDB et AlphaFold
```bash
wget https://files.rcsb.org/download/1ZG4.pdb                 # β-lactamase TEM-1
wget https://alphafold.ebi.ac.uk/files/AF-P62593-F1-model_v4.pdb   # vérifiez le numéro de version actuel sur le site
```

## 6. Les bases de données relationnelles (SQL) pour vos métadonnées

Quand vous avez des centaines d'échantillons, des résultats AMR et des métadonnées cliniques, un tableur ne suffit plus.
```bash
sudo apt install sqlite3          # SQLite : une base dans un fichier, sans serveur
sqlite3 projet.db
```
```sql
CREATE TABLE echantillons (id TEXT PRIMARY KEY, espece TEXT, date TEXT, site TEXT);
CREATE TABLE amr (echantillon TEXT REFERENCES echantillons(id), gene TEXT, classe TEXT, identite REAL);
.mode tabs
.import --skip 1 metadata/samples.tsv echantillons
SELECT e.espece, a.classe, COUNT(*) AS n
FROM amr a JOIN echantillons e ON a.echantillon = e.id
GROUP BY e.espece, a.classe ORDER BY n DESC;
```
- **PostgreSQL** convient pour une équipe (multi-utilisateurs, robuste).
- **DuckDB** est idéal pour interroger directement des CSV ou Parquet volumineux en SQL :
  ```bash
  duckdb -c "SELECT * FROM 'amr_results/*.tsv' LIMIT 5"
  ```

## Exercices du module 08

1. Téléchargez le génome de référence d'*E. coli* K-12 MG1655 (GCF_000005845.2) avec `datasets`. Donnez sa taille, son taux de GC et son nombre de protéines (`seqkit stats`, `grep -c`).
2. Avec Entrez Direct, récupérez toutes les séquences protéiques de KPC (Swiss-Prot ou RefSeq) et comptez-les.
3. Téléchargez un run SRA Illumina de *Klebsiella pneumoniae* (cherchez-le sur l'ENA) et calculez la couverture attendue (bases totales / 5,5 Mb).
4. Expliquez la différence de coordonnées entre GFF et BED, puis convertissez un GFF de CDS en BED avec awk.
5. Décodez les FLAG SAM 83, 99, 147 et 163 avec `samtools flags`.
6. Créez une base SQLite avec deux tables (échantillons et gènes AMR), importez des données d'exemple et écrivez 3 requêtes de synthèse.
