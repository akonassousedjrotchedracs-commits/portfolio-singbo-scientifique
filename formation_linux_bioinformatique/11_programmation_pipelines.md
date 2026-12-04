# Module 11 — Programmer en bioinformatique : Python, R, Snakemake, Nextflow

> Bash sert à enchaîner des outils, Python et R servent à analyser, Snakemake et Nextflow servent à industrialiser.

## 1. Python pour la bioinformatique

### Installation
```bash
mamba create -n py -y python=3.12 biopython pandas numpy matplotlib seaborn scipy scikit-learn pysam jupyterlab ipykernel pytest ruff
mamba activate py
```

### Les bases du langage (à maîtriser)
```python
# Types de base et structures
seq = "ATGCGTAA"
codons = [seq[i:i+3] for i in range(0, len(seq), 3)]     # compréhension de liste
compte = {b: seq.count(b) for b in "ACGT"}                # dictionnaire
gc = (seq.count("G") + seq.count("C")) / len(seq)
print(f"GC = {gc:.2%}")

# Fonctions, avec annotations de types et docstring
def reverse_complement(s: str) -> str:
    """Renvoie le complément inverse d'une séquence ADN."""
    table = str.maketrans("ACGTacgtN", "TGCAtgcaN")
    return s.translate(table)[::-1]

# Lire un fichier proprement (avec with, il est fermé automatiquement)
from pathlib import Path
with open("ids.txt") as fh:
    ids = {ligne.strip() for ligne in fh if ligne.strip()}

# Exceptions
try:
    n = int("abc")
except ValueError as e:
    print(f"Erreur : {e}")
```
Concepts à étudier ensuite : classes, générateurs (`yield`, indispensables pour les gros fichiers), modules et paquets, environnements virtuels, `argparse`, `logging`, tests avec `pytest`.

### Biopython
```python
from Bio import SeqIO
from Bio.Seq import Seq
from Bio.SeqUtils import gc_fraction
from Bio.SeqUtils.ProtParam import ProteinAnalysis

# Parcourir un FASTA (en flux : fonctionne aussi pour des fichiers énormes)
for rec in SeqIO.parse("contigs.fasta", "fasta"):
    print(rec.id, len(rec.seq), f"{gc_fraction(rec.seq):.3f}")

# Filtrer et écrire
longs = (r for r in SeqIO.parse("contigs.fasta", "fasta") if len(r) >= 1000)
SeqIO.write(longs, "contigs_1kb.fasta", "fasta")

# Lire un FASTQ compressé
import gzip
with gzip.open("R1.fastq.gz", "rt") as fh:
    for rec in SeqIO.parse(fh, "fastq"):
        qmoy = sum(rec.letter_annotations["phred_quality"]) / len(rec)
        break

# Traduire et extraire les CDS d'un GenBank
for rec in SeqIO.parse("genome.gbk", "genbank"):
    for feat in rec.features:
        if feat.type == "CDS" and "blaTEM" in feat.qualifiers.get("gene", [""])[0]:
            prot = feat.extract(rec.seq).translate(table=11, to_stop=True)
            print(feat.qualifiers["gene"][0], prot)

# Propriétés d'une protéine
pa = ProteinAnalysis("MSIQHFRVALIPFFAAFCLPVFA")
print(pa.molecular_weight(), pa.isoelectric_point(), pa.instability_index())

# Interroger le NCBI
from Bio import Entrez
Entrez.email = "vous@exemple.org"
h = Entrez.efetch(db="nucleotide", id="NC_000913.3", rettype="fasta", retmode="text")
rec = SeqIO.read(h, "fasta")
```

### pandas : analyser les tableaux de résultats
```python
import pandas as pd
from pathlib import Path

# Rassembler tous les résultats AMRFinderPlus
dfs = [pd.read_csv(f, sep="\t") for f in Path("results").glob("*/amrfinder.tsv")]
amr = pd.concat(dfs, ignore_index=True)
amr = amr[(amr["% Identity to reference"] >= 90) & (amr["% Coverage of reference"] >= 90)]
# (les noms de colonnes varient selon la version : vérifiez avec amr.columns)

# Matrice présence/absence : échantillons × gènes
matrice = pd.crosstab(amr["Name"], amr["Element symbol"]).clip(upper=1)
matrice.to_csv("amr_matrice.tsv", sep="\t")

# Jointure avec les métadonnées
meta = pd.read_csv("metadata/samples.tsv", sep="\t")
res = amr.merge(meta, left_on="Name", right_on="sample", how="left")
print(res.groupby(["espece", "Class"]).size().unstack(fill_value=0))
```

### Visualisation
```python
import matplotlib.pyplot as plt
import seaborn as sns
sns.heatmap(matrice, cmap="Blues", cbar=False, linewidths=.5)
plt.tight_layout(); plt.savefig("amr_heatmap.png", dpi=300)
```

### Un vrai outil en ligne de commande (avec argparse, logging et tests)
```python
#!/usr/bin/env python3
"""fasta_stats.py — statistiques d'assemblage (N50, GC, tailles)."""
import argparse, logging, sys
from Bio import SeqIO

def n50(longueurs: list[int]) -> int:
    longueurs = sorted(longueurs, reverse=True)
    moitie, cumul = sum(longueurs) / 2, 0
    for l in longueurs:
        cumul += l
        if cumul >= moitie:
            return l
    return 0

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fasta", nargs="+")
    p.add_argument("-m", "--min-len", type=int, default=0)
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    print("fichier\tn_contigs\ttaille\tN50\tGC")
    for f in a.fasta:
        recs = [r for r in SeqIO.parse(f, "fasta") if len(r) >= a.min_len]
        if not recs:
            logging.warning("%s : aucune séquence", f); continue
        L = [len(r) for r in recs]
        seq = "".join(str(r.seq).upper() for r in recs)
        gc = (seq.count("G") + seq.count("C")) / len(seq)
        print(f"{f}\t{len(L)}\t{sum(L)}\t{n50(L)}\t{gc:.4f}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```
`test_fasta_stats.py` :
```python
from fasta_stats import n50
def test_n50():
    assert n50([2, 2, 2, 3, 3, 4, 8, 8]) == 8   # cumul trié : 8, puis 16 ≥ 16 (la moitié de 32)
```
Lancez `pytest -q` pour les tests et `ruff check .` pour le style.

**pysam** permet de lire des BAM et des VCF depuis Python : `pysam.AlignmentFile("x.bam")`, `pysam.VariantFile("x.vcf.gz")`.

## 2. R et Bioconductor

```bash
mamba create -n r -y r-base r-tidyverse r-ggplot2 r-vegan bioconductor-deseq2 bioconductor-phyloseq bioconductor-ggtree bioconductor-biostrings r-irkernel
```
```r
library(tidyverse)
amr <- read_tsv("amr_resultats.tsv")
amr |>
  filter(identite >= 90) |>
  count(espece, classe) |>
  ggplot(aes(classe, n, fill = espece)) +
  geom_col(position = "dodge") + coord_flip() + theme_minimal()
ggsave("amr_classes.png", width = 8, height = 5, dpi = 300)

library(Biostrings)
s <- readDNAStringSet("contigs.fasta"); summary(width(s)); letterFrequency(s, "GC", as.prob = TRUE)

library(ggtree)
arbre <- read.tree("tree_core.treefile")
ggtree(arbre) %<+% meta + geom_tippoint(aes(color = ST)) + geom_tiplab(size = 2)
```
Domaines où R est roi :
- statistiques (tests, modèles mixtes, survie),
- ARN-seq (**DESeq2**, edgeR, limma),
- microbiome (**phyloseq**, vegan, DADA2),
- figures de publication (ggplot2),
- rapports reproductibles (**Quarto** / R Markdown).

## 3. Snakemake : des workflows reproductibles

```bash
mamba create -n snakemake -y snakemake
```
`workflow/Snakefile` :
```python
import pandas as pd
configfile: "config/config.yaml"
SAMPLES = pd.read_csv(config["samples"], sep="\t")["sample"].tolist()

rule all:
    input:
        expand("results/amrfinder/{s}.tsv", s=SAMPLES),
        "results/multiqc/multiqc_report.html",

rule fastp:
    input:
        r1="data/raw/{s}_R1.fastq.gz",
        r2="data/raw/{s}_R2.fastq.gz",
    output:
        r1="results/clean/{s}_R1.fq.gz",
        r2="results/clean/{s}_R2.fq.gz",
        json="results/clean/{s}.json",
    log: "logs/fastp/{s}.log"
    threads: 4
    conda: "../envs/qc.yaml"
    shell:
        "fastp -i {input.r1} -I {input.r2} -o {output.r1} -O {output.r2} "
        "-j {output.json} -h /dev/null -w {threads} 2> {log}"

rule shovill:
    input: rules.fastp.output.r1, rules.fastp.output.r2
    output: "results/asm/{s}.fasta"
    threads: 8
    resources: mem_mb=16000
    conda: "../envs/asm.yaml"
    log: "logs/shovill/{s}.log"
    shell:
        "shovill --R1 {input[0]} --R2 {input[1]} --outdir results/shovill/{wildcards.s} "
        "--cpus {threads} --minlen 500 --force &> {log} && "
        "cp results/shovill/{wildcards.s}/contigs.fa {output}"

rule amrfinder:
    input: "results/asm/{s}.fasta"
    output: "results/amrfinder/{s}.tsv"
    threads: 4
    conda: "../envs/amr.yaml"
    shell: "amrfinder -n {input} --plus --name {wildcards.s} --threads {threads} -o {output}"

rule multiqc:
    input: expand("results/clean/{s}.json", s=SAMPLES)
    output: "results/multiqc/multiqc_report.html"
    conda: "../envs/qc.yaml"
    shell: "multiqc results/clean -o results/multiqc -f"
```
```bash
snakemake -n                                    # simulation : que va-t-il se passer ?
snakemake --dag | dot -Tpng > dag.png           # graphe du workflow
snakemake --cores 16 --use-conda                # exécution (chaque règle dans son propre environnement)
snakemake --cores 16 --sdm conda                # syntaxe équivalente dans Snakemake 8 et plus
snakemake --executor slurm --jobs 50 --sdm conda    # sur un cluster (plugin snakemake-executor-plugin-slurm)
snakemake --report rapport.html
```
Les atouts de Snakemake :
- il ne relance que ce qui manque ou a changé,
- il parallélise automatiquement,
- il isole les environnements,
- il s'exécute aussi bien en local que sur un cluster ou dans le cloud.

## 4. Nextflow et nf-core : le standard industriel

```bash
mamba create -n nf -y nextflow nf-core
```
Utiliser un pipeline nf-core déjà validé (c'est souvent la meilleure option) :
```bash
nextflow run nf-core/bacass -profile test,docker --outdir test_bacass          # test
nextflow run nf-core/bacass -r 2.4.0 -profile singularity \
    --input samplesheet.csv --outdir results --assembly_type short
nextflow run nf-core/funcscan ...   # gènes AMR et peptides antimicrobiens
nextflow run nf-core/mag ...        # métagénomique
nextflow run nf-core/rnaseq ...     # ARN-seq
nextflow log ; nextflow run ... -resume   # reprendre là où le pipeline s'est arrêté
```
Écrire son propre processus (syntaxe DSL2) :
```groovy
// main.nf
params.reads = "data/raw/*_R{1,2}.fastq.gz"

process FASTP {
    tag "$id"
    container 'quay.io/biocontainers/fastp:0.23.4--hadf994f_3'   // vérifiez le tag exact sur quay.io
    cpus 4
    input:  tuple val(id), path(reads)
    output: tuple val(id), path("${id}_R{1,2}.clean.fq.gz"), emit: reads
            path "${id}.json", emit: json
    script:
    """
    fastp -i ${reads[0]} -I ${reads[1]} -o ${id}_R1.clean.fq.gz -O ${id}_R2.clean.fq.gz \\
          -j ${id}.json -w $task.cpus
    """
}

workflow {
    Channel.fromFilePairs(params.reads) | FASTP
}
```
`nextflow run main.nf -with-docker -with-report -with-timeline`

Snakemake ou Nextflow ? Snakemake (en Python) est plus facile pour commencer. Nextflow, avec l'écosystème nf-core, est dominant dans l'industrie et dans les grands centres de séquençage. Apprenez les deux, en commençant par Snakemake.

## 5. Bonnes pratiques de code scientifique

1. **Git** pour tout le code, avec des commits petits et des messages clairs.
2. **Environnements figés** (fichiers YAML ou conteneurs) et versions des bases de données notées.
3. **Tests** sur de petites données (par exemple un FASTQ de 1 000 lectures dans `tests/data`).
4. **Intégration continue** : GitHub Actions lance `pytest`, `shellcheck` et `snakemake -n` à chaque push.
5. **Documentation** : un README qui explique *comment tout relancer*.
6. **Principes FAIR** : déposez les données dans l'ENA ou le SRA et le code sur GitHub/Zenodo (avec un DOI).
7. **Profiler avant d'optimiser** : `/usr/bin/time -v`, `cProfile`, le rapport `snakemake --report`.
8. **Ne jamais coder un chemin en dur** : passez par une configuration (`config.yaml`) ou des arguments.

## 6. Aller plus loin : l'apprentissage automatique en génomique

- Prédire le phénotype de résistance à partir du génome (k-mers ou présence/absence de gènes → scikit-learn, XGBoost). Attention au **biais de population** : il faut une validation croisée par clone ou par ST.
- Modèles de langage de protéines : **ESM-2** (plongements, ou *embeddings*), pour prédire une fonction ou l'effet d'une mutation.
- Bibliothèques : scikit-learn, PyTorch, Hugging Face `transformers`.

## Exercices du module 11

1. Réécrivez `fasta_stats.sh` (module 05) en Python avec Biopython et argparse, ajoutez 3 tests pytest et un contrôle ruff.
2. Transformez le pipeline du module 09 en workflow Snakemake complet (QC → assemblage → QUAST → Bakta → MLST → AMRFinderPlus → tableau de synthèse) avec des environnements conda par règle.
3. Exécutez-le avec `--cores` en local, puis sur Slurm si vous y avez accès.
4. Lancez `nf-core/bacass` sur les mêmes échantillons et comparez les résultats.
5. Produisez en R un rapport Quarto avec : un tableau des ST, une heatmap AMR et un arbre ggtree annoté.
6. Ajoutez un workflow GitHub Actions qui lance les tests et `snakemake -n` à chaque push.
