# Module 07 — Environnement bioinformatique : conda/mamba, conteneurs, HPC/Slurm, organisation

## 1. Organiser un projet (la base de la reproductibilité)

```
projet_amr_2026/
├── README.md              # objectif, sources des données, comment tout relancer
├── data/
│   ├── raw/               # données brutes : LECTURE SEULE (chmod -R a-w)
│   └── reference/         # génomes de référence, bases de données
├── metadata/
│   └── samples.tsv        # sample_id  r1  r2  espece  date  origine
├── envs/                  # fichiers d'environnement conda (yaml)
├── scripts/               # vos scripts (versionnés dans Git)
├── workflow/              # Snakefile ou main.nf
├── results/               # sorties (régénérables)
├── logs/
└── notebooks/             # Jupyter ou R Markdown/Quarto pour l'exploration
```
Les règles d'or :
1. Les données brutes ne se modifient **jamais**.
2. Tout résultat doit pouvoir se régénérer à partir des données brutes, du code et de l'environnement.
3. On note les versions des outils et des bases de données.
4. On n'utilise ni espace ni accent dans les noms de fichiers.
5. Les dates s'écrivent au format ISO (`2026-03-15`).

## 2. Conda / Mamba : gérer les logiciels

**Bioconda** contient plus de 10 000 outils de bioinformatique. Utilisez **Miniforge**, qui inclut `mamba` (un solveur rapide) et le canal conda-forge par défaut.

```bash
wget https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh -b -p $HOME/miniforge3
$HOME/miniforge3/bin/conda init bash && source ~/.bashrc

conda config --add channels bioconda
conda config --add channels conda-forge
conda config --set channel_priority strict
conda config --set auto_activate_base false
```

### Un environnement par projet ou par famille d'outils
```bash
mamba create -n qc -y fastqc fastp multiqc seqkit
mamba activate qc
fastp --version
mamba deactivate

mamba create -n assembly -y spades quast bakta
mamba create -n amr -y ncbi-amrfinderplus abricate mlst
mamba env list
mamba list -n qc
mamba remove -n qc --all          # supprimer un environnement
```

### Exporter et reproduire un environnement
```bash
mamba env export -n qc --from-history > envs/qc.yaml   # seulement ce que vous avez demandé (portable)
mamba env export -n qc > envs/qc.lock.yaml             # toutes les versions exactes
mamba env create -f envs/qc.yaml
```
Exemple de `envs/qc.yaml` :
```yaml
name: qc
channels: [conda-forge, bioconda]
dependencies:
  - fastqc=0.12.1
  - fastp=0.23.4
  - multiqc
  - seqkit
```
> Si un outil ne s'installe pas, cherchez-le : `mamba search -c bioconda nom`. Vous pouvez aussi l'installer dans un environnement à part pour éviter les conflits de dépendances.

Alternative moderne : **pixi** (prefix.dev), qui lit les mêmes canaux et produit un fichier de verrouillage par projet.

## 3. Conteneurs : Docker, Apptainer (Singularity)

Un conteneur embarque l'outil **et tout son système**, ce qui garantit une reproductibilité totale.

```bash
# Docker (sur votre machine)
sudo apt install docker.io && sudo usermod -aG docker $USER   # (voir l'avertissement de sécurité, module 06)
docker run --rm -v "$PWD":/data -w /data staphb/fastp:latest fastp --version
docker run --rm -it ubuntu:24.04 bash
docker images ; docker ps -a ; docker system prune
```
Images bioinfo fiables :
- **BioContainers** : `quay.io/biocontainers/<outil>:<version>`, une image par paquet Bioconda,
- **StaPH-B** : `staphb/<outil>`, très utilisées en santé publique et en génomique bactérienne.

Sur un cluster, Docker est interdit (il nécessite root). On utilise **Apptainer** :
```bash
apptainer pull docker://staphb/spades:latest
apptainer exec spades_latest.sif spades.py --version
apptainer exec --bind /scratch:/scratch spades_latest.sif spades.py ...
```

Un `Dockerfile` minimal pour votre propre outil :
```dockerfile
FROM mambaorg/micromamba:1.5.10
COPY --chown=$MAMBA_USER:$MAMBA_USER envs/qc.yaml /tmp/env.yaml
RUN micromamba install -y -n base -f /tmp/env.yaml && micromamba clean -a -y
```

## 4. Calcul haute performance (HPC) et Slurm

La plupart des universités proposent un cluster. Il se compose :
- d'un **nœud de connexion** (login node), où l'on ne fait **aucun calcul**,
- de **nœuds de calcul**, attribués par un ordonnanceur, presque toujours **Slurm**.

```bash
sinfo                         # partitions et état des nœuds
squeue -u $USER               # mes jobs
sbatch job.sh                 # soumettre un job
scancel 123456                # annuler un job
sacct -j 123456 --format=JobID,State,Elapsed,MaxRSS,ReqMem   # bilan (mémoire réellement utilisée)
seff 123456                   # efficacité du job (si disponible)
srun --pty -c 4 --mem 8G -t 1:00:00 bash   # session interactive sur un nœud de calcul
module avail ; module load samtools/1.20   # logiciels fournis par le cluster
```

### Script Slurm type
```bash
#!/bin/bash
#SBATCH --job-name=spades_S1
#SBATCH --partition=normal
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=vous@univ.fr

set -euo pipefail
source ~/miniforge3/etc/profile.d/conda.sh
conda activate assembly

spades.py --isolate -1 clean/S1_R1.fq.gz -2 clean/S1_R2.fq.gz \
          -o results/spades/S1 -t "$SLURM_CPUS_PER_TASK" -m 60
```

### Tableaux de jobs : traiter 100 échantillons avec un seul script
```bash
#!/bin/bash
#SBATCH --array=1-100%20          # 100 tâches, 20 au maximum en même temps
#SBATCH --cpus-per-task=8 --mem=16G --time=4:00:00
#SBATCH --output=logs/qc_%A_%a.out
set -euo pipefail
s=$(sed -n "${SLURM_ARRAY_TASK_ID}p" metadata/samples.txt)
fastp -i raw/${s}_R1.fastq.gz -I raw/${s}_R2.fastq.gz \
      -o clean/${s}_R1.fq.gz -O clean/${s}_R2.fq.gz -w 8 -j qc/${s}.json -h qc/${s}.html
```
Bonnes pratiques sur un cluster :
- calculez dans `$SCRATCH` (le système de fichiers rapide) et rapatriez seulement les résultats,
- demandez les ressources dont vous avez **réellement** besoin (vérifiez avec `seff`),
- ne créez pas des millions de petits fichiers.

## 5. Bureau de travail interactif

- **JupyterLab** : `mamba install -n base jupyterlab`, puis `jupyter lab --no-browser --port 8888`, accessible par un tunnel SSH.
- **R / RStudio** : installez R via conda (`r-base`) ou le dépôt CRAN, puis RStudio Desktop ou RStudio Server.
- **VS Code Remote-SSH** pour éditer sur le cluster.
- **IGV** pour visualiser les alignements (BAM) et les variants (VCF).

## Exercices du module 07

1. Installez Miniforge, configurez les canaux, puis créez les environnements `qc`, `assembly` et `amr` décrits plus haut.
2. Exportez-les dans `envs/`, supprimez-les, puis recréez-les à partir des fichiers YAML.
3. Lancez `fastp --version` via une image Docker StaPH-B, puis via Apptainer.
4. Créez l'arborescence de projet type, initialisez Git et ajoutez un `.gitignore` adapté.
5. Si vous avez accès à un cluster : soumettez un job de test, puis un tableau de 5 jobs, et analysez leur consommation avec `sacct`.
