# Module 09 — Génomique bactérienne : du séquençage au rapport AMR

> C'est le pipeline complet que vous utiliserez pour vos projets de résistance aux antimicrobiens (AMR) et de séquences bactériennes.

## Vue d'ensemble

```
FASTQ bruts
   │  1. Contrôle qualité (FastQC, MultiQC)
   ▼
   │  2. Nettoyage (fastp)
   ▼
   │  3. Contamination / identification (Kraken2, ou Mash après assemblage)
   ▼
   │  4. Assemblage de novo (SPAdes / Shovill ; Flye pour Nanopore ; Unicycler en hybride)
   ▼
   │  5. Évaluation de l'assemblage (QUAST, CheckM2, BUSCO)
   ▼
   │  6. Annotation (Bakta / Prokka)
   ▼
   ├─ 7. Typage : MLST, sérotype (Kleborate, ECTyper…)
   ├─ 8. Gènes AMR et de virulence (AMRFinderPlus, ABRicate/CARD/VFDB)
   ├─ 9. Plasmides (MOB-suite, PlasmidFinder)
   ├─ 10. Variants par rapport à une référence (Snippy / bwa + bcftools)
   └─ 11. Phylogénie, pangénome (Panaroo, IQ-TREE, Gubbins)
   ▼
Rapport (tableaux + figures + MultiQC)
```

Installation (des environnements séparés évitent les conflits) :
```bash
mamba create -n qc       -y fastqc fastp multiqc seqkit kraken2 bracken
mamba create -n asm      -y spades shovill quast unicycler
mamba create -n flye     -y flye medaka
mamba create -n annot    -y bakta prokka
mamba create -n amr      -y ncbi-amrfinderplus abricate mlst mob_suite
mamba create -n var      -y snippy bwa samtools bcftools
mamba create -n phylo    -y panaroo iqtree gubbins snp-dists
mamba create -n checkm2  -y checkm2
```

## Étape 0 — Préparer le projet et la feuille d'échantillons

```bash
mkdir -p amr_projet/{data/raw,results,logs,metadata,scripts}
cd amr_projet
# metadata/samples.tsv : sample<TAB>r1<TAB>r2
for r1 in data/raw/*_R1*.fastq.gz; do
    s=$(basename "$r1"); s=${s%%_R1*}
    printf '%s\t%s\t%s\n' "$s" "$r1" "${r1/_R1/_R2}"
done > metadata/samples.tsv
md5sum data/raw/*.fastq.gz > data/raw/MD5SUMS      # traçabilité
chmod -R a-w data/raw                             # données brutes en lecture seule
```

## Étape 1 — Contrôle qualité des lectures brutes

```bash
mamba activate qc
mkdir -p results/fastqc_raw
fastqc -t 8 -o results/fastqc_raw data/raw/*.fastq.gz
multiqc results/fastqc_raw -o results/multiqc_raw
seqkit stats -a -T data/raw/*.fastq.gz > results/raw_stats.tsv
```
Ce qu'il faut regarder :
- la qualité par position (elle chute en fin de lecture),
- la présence d'adaptateurs,
- le taux de duplication,
- la distribution du GC (un double pic suggère une contamination),
- le nombre de lectures, pour estimer la couverture.

## Étape 2 — Nettoyage (trimming)

```bash
mkdir -p results/clean
while IFS=$'\t' read -r s r1 r2; do
    fastp -i "$r1" -I "$r2" \
          -o results/clean/${s}_R1.fq.gz -O results/clean/${s}_R2.fq.gz \
          --detect_adapter_for_pe --cut_right --cut_right_mean_quality 20 \
          --length_required 50 -w 8 \
          -h results/clean/${s}.html -j results/clean/${s}.json
done < metadata/samples.tsv
multiqc results/clean -o results/multiqc_clean
```

## Étape 3 — Identification de l'espèce et contamination

```bash
# Kraken2 avec une base préconstruite (par ex. Standard-8 ; voir benlangmead.github.io/aws-indexes/k2)
kraken2 --db ~/db/k2_standard_08gb --threads 8 --paired --gzip-compressed \
        --report results/kraken/${s}.report --output /dev/null \
        results/clean/${s}_R1.fq.gz results/clean/${s}_R2.fq.gz
sort -t$'\t' -k1,1nr results/kraken/${s}.report | awk -F'\t' '$4=="S"' | head -5
```
Si plus d'environ 5 % des lectures appartiennent à une autre espèce, suspectez une contamination ou une culture mixte.

## Étape 4 — Assemblage de novo

### Lectures courtes Illumina : SPAdes (ou Shovill, plus rapide)
```bash
mamba activate asm
spades.py --isolate -1 results/clean/${s}_R1.fq.gz -2 results/clean/${s}_R2.fq.gz \
          -o results/spades/$s -t 16 -m 32
# Shovill : sous-échantillonne, assemble avec SPAdes et corrige ; très pratique pour les bactéries
shovill --R1 results/clean/${s}_R1.fq.gz --R2 results/clean/${s}_R2.fq.gz \
        --outdir results/shovill/$s --cpus 16 --minlen 500
# Filtrer les petits contigs
seqkit seq -m 500 results/spades/$s/contigs.fasta > results/asm/${s}.fasta
```

### Lectures longues Nanopore : Flye puis Medaka
```bash
mamba activate flye
flye --nano-hq reads_ont.fastq.gz --out-dir results/flye/$s --threads 16
medaka_consensus -i reads_ont.fastq.gz -d results/flye/$s/assembly.fasta \
                 -o results/medaka/$s -t 16
```
Il est aussi possible d'utiliser un assemblage **hybride** avec Unicycler (`unicycler -1 R1 -2 R2 -l long.fq.gz -o out`), ou de suivre la méthode *Trycycler* / *Autocycler* puis *Polypolish* pour obtenir un génome parfait.

## Étape 5 — Évaluer l'assemblage

```bash
quast.py results/asm/*.fasta -o results/quast -t 8
# Avec une référence : quast.py asm.fasta -r ref.fna -g ref.gff -o out
checkm2 predict -i results/asm -x fasta -o results/checkm2 -t 8 --database_path ~/db/checkm2/uniref100.KO.1.dmnd
```
Indicateurs pour un génome bactérien Illumina de qualité :
| Indicateur | Bonne valeur |
|------------|--------------|
| Taille totale | proche de l'espèce (*E. coli* 4,6–5,5 Mb ; *K. pneumoniae* 5,2–5,8 Mb) |
| Nombre de contigs ≥ 500 pb | moins de 200 (idéalement moins de 100) |
| N50 | plus de 50 kb |
| Complétude CheckM2 | plus de 95 % |
| Contamination CheckM2 | moins de 5 % |
| Couverture | 30× ou plus (idéalement 50 à 100×) |

## Étape 6 — Annotation

```bash
mamba activate annot
bakta_db download --output ~/db/bakta --type light      # une seule fois ; « full » est plus complet (environ 30 Go)
bakta --db ~/db/bakta/db-light --threads 8 --prefix $s \
      --output results/bakta/$s --genus Klebsiella --species pneumoniae \
      results/asm/${s}.fasta
# Alternative classique :
prokka --outdir results/prokka/$s --prefix $s --cpus 8 --genus Klebsiella results/asm/${s}.fasta
```
Fichiers produits : `.gff3`, `.gbff`, `.faa` (protéines), `.ffn` (gènes), `.tsv` (tableau) et un résumé.

## Étape 7 — Typage MLST

```bash
mamba activate amr
mlst --threads 8 results/asm/*.fasta > results/mlst.tsv
column -t results/mlst.tsv
```
Par exemple : `ST131` pour *E. coli*, `ST258` pour *K. pneumoniae*, des clones à haut risque.
Outils spécialisés : **Kleborate** (*Klebsiella* : ST, gènes AMR, virulence, locus K/O), **ECTyper** (sérotype *E. coli*), **SeqSero2** (*Salmonella*), **staphopia-sccmec** (*S. aureus*).

## Étape 8 — Gènes de résistance et de virulence

```bash
amrfinder -u                                        # mettre à jour la base (une fois)
amrfinder --list_organisms                          # organismes disponibles pour la détection des mutations ponctuelles
amrfinder -n results/asm/${s}.fasta --plus -O Klebsiella_pneumoniae \
          --threads 8 --name $s -o results/amrfinder/${s}.tsv
# Ou, plus précis, à partir des protéines et du GFF de Bakta (voir la documentation : option --annotation_format)

# ABRicate : plusieurs bases
abricate --list
abricate --db card     results/asm/*.fasta > results/abricate_card.tsv
abricate --db vfdb     results/asm/*.fasta > results/abricate_vfdb.tsv
abricate --db plasmidfinder results/asm/*.fasta > results/abricate_plasmids.tsv
abricate --summary results/abricate_card.tsv > results/amr_matrice.tsv
```
Comment interpréter les résultats :
- regardez l'**identité** et la **couverture** (au moins 90 % pour chacune, par exemple),
- distinguez les gènes **acquis** (blaCTX-M-15, blaKPC, blaNDM, blaOXA-48, mcr-1…) des **mutations ponctuelles** (gyrA S83L ou parC pour les quinolones, avec `--plus` et `-O`),
- le génotype n'est pas le phénotype : confrontez toujours aux antibiogrammes (CMI).

## Étape 9 — Plasmides

```bash
mob_recon --infile results/asm/${s}.fasta --outdir results/mobsuite/$s -n 8
```
Cet outil indique quels contigs sont plasmidiques et sur quel plasmide se trouve un gène AMR (c'est essentiel pour évaluer le risque de transmission horizontale).

## Étape 10 — Variants par rapport à une référence

### Avec Snippy (simple, conçu pour les bactéries)
```bash
mamba activate var
snippy --cpus 8 --outdir results/snippy/$s --ref ref/ref.gbk \
       --R1 results/clean/${s}_R1.fq.gz --R2 results/clean/${s}_R2.fq.gz
# Après avoir traité tous les échantillons :
snippy-core --ref ref/ref.gbk --prefix results/core results/snippy/*
```

### À la main (pour comprendre ce qui se passe)
```bash
bwa index ref.fa
bwa mem -t 8 -R "@RG\tID:$s\tSM:$s" ref.fa R1.fq.gz R2.fq.gz \
  | samtools sort -@ 4 -o $s.bam
samtools index $s.bam
# (Optionnel) marquer les doublons PCR : samtools collate → fixmate -m → sort → markdup
bcftools mpileup -f ref.fa $s.bam | bcftools call --ploidy 1 -mv -Oz -o $s.vcf.gz
bcftools index $s.vcf.gz
bcftools filter -i 'QUAL>30 && INFO/DP>10' $s.vcf.gz -Oz -o $s.filt.vcf.gz
```
Annotez les variants avec **snpEff** (effet sur les protéines). Visualisez-les avec **IGV**.

## Étape 11 — Phylogénie et pangénome

```bash
mamba activate phylo
# Pangénome à partir des GFF3 de Bakta ou Prokka
panaroo -i results/bakta/*/*.gff3 -o results/panaroo --clean-mode strict -a core --aligner mafft -t 16
# Arbre du génome core
iqtree2 -s results/panaroo/core_gene_alignment.aln -m MFP -B 1000 -T AUTO --prefix results/tree_core
# Ou, à partir de l'alignement SNP de snippy-core (après avoir retiré la recombinaison) :
run_gubbins.py --prefix results/gubbins results/core.full.aln
snp-sites -c results/gubbins.filtered_polymorphic_sites.fasta > results/clean_snps.aln
iqtree2 -s results/clean_snps.aln -m GTR+G+ASC -B 1000 -T AUTO
snp-dists results/core.aln > results/snp_distances.tsv   # pour la transmission : moins d'environ 20 SNP suggère une transmission récente
```
Visualisation : **iTOL** (en ligne), **FigTree**, R/**ggtree**, **Microreact** (arbre + carte + chronologie).

## Étape 12 — Métagénomique et 16S (aperçu)

- **Shotgun** : Kraken2 + Bracken (abondances), MetaPhlAn 4, HUMAnN (fonctions) ; MEGAHIT puis MetaBAT2 pour reconstruire des génomes (MAG).
- **16S (amplicons)** : QIIME 2 ou R/**DADA2** → ASV → taxonomie SILVA → diversités alpha et bêta (phyloseq, vegan).

## Script intégrateur (à adapter)

```bash
#!/usr/bin/env bash
# scripts/run_sample.sh SAMPLE R1 R2 THREADS
set -euo pipefail
s=$1; r1=$2; r2=$3; t=${4:-8}
source ~/miniforge3/etc/profile.d/conda.sh
out=results/$s; mkdir -p "$out" logs

conda activate qc
fastp -i "$r1" -I "$r2" -o "$out/R1.fq.gz" -O "$out/R2.fq.gz" \
      -j "$out/fastp.json" -h "$out/fastp.html" -w "$t" 2> logs/$s.fastp.log

conda activate asm
shovill --R1 "$out/R1.fq.gz" --R2 "$out/R2.fq.gz" --outdir "$out/shovill" \
        --cpus "$t" --minlen 500 --force > logs/$s.shovill.log 2>&1
cp "$out/shovill/contigs.fa" "$out/$s.fasta"
quast.py "$out/$s.fasta" -o "$out/quast" -t "$t" > /dev/null 2>&1

conda activate amr
mlst "$out/$s.fasta" > "$out/mlst.tsv"
amrfinder -n "$out/$s.fasta" --plus --name "$s" --threads "$t" -o "$out/amrfinder.tsv"
echo "[$(date +%T)] $s terminé"
```
Lancez-le sur tous les échantillons :
```bash
parallel -j 4 --colsep '\t' bash scripts/run_sample.sh {1} {2} {3} 4 :::: metadata/samples.tsv
```
L'étape suivante consiste à transformer ce script en **workflow Snakemake ou Nextflow** (module 11), ou à utiliser des pipelines communautaires validés : **nf-core/bacass**, **nf-core/funcscan**, **Bactopia**.

## Exercices du module 09 (projet guidé)

1. Choisissez dans l'ENA 5 runs Illumina appariés de *K. pneumoniae* ou d'*E. coli* (de préférence issus d'une même étude d'AMR).
2. Faites tourner tout le pipeline : QC, nettoyage, Kraken2, assemblage, QUAST, CheckM2, Bakta, MLST, AMRFinderPlus, MOB-suite.
3. Produisez un tableau de synthèse : échantillon, ST, taille, N50, nombre de contigs, couverture, gènes AMR par classe d'antibiotiques, gènes portés par des plasmides.
4. Construisez un arbre core-genome avec Panaroo et IQ-TREE, puis annotez-le dans iTOL avec les ST et les carbapénémases.
5. Rédigez un rapport d'une page : quelles résistances, quels clones, quelle hypothèse de transmission.
6. Comparez vos résultats à ceux de **Bactopia** ou de **nf-core/bacass** sur les mêmes données.
