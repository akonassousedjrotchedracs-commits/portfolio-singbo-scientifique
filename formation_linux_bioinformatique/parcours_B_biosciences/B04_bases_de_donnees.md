# B04 — Maîtriser les bases de données biologiques

> Savoir **trouver**, **filtrer**, **télécharger** et **citer** des données publiques. C'est une compétence centrale,
> et ces données sont gratuites. Ce module complète le module [08](../08_formats_bases_de_donnees.md).

## 1. Comprendre comment les données sont organisées

### Les trois grands centres échangent leurs données chaque jour (INSDC)
- **NCBI** (États-Unis) : GenBank, SRA,
- **ENA** (EMBL-EBI, Europe),
- **DDBJ** (Japon).

Une séquence déposée dans l'un se retrouve dans les trois.

### La hiérarchie d'un projet de séquençage

| Niveau | NCBI | ENA | Ce que c'est |
|--------|------|-----|--------------|
| Projet | **BioProject** `PRJNA…` | `PRJEB…` | L'étude (par exemple « Surveillance AMR, Bénin 2024 ») |
| Échantillon | **BioSample** `SAMN…` | `SAMEA…` (ERS…) | Un isolat et ses **métadonnées** |
| Expérience | `SRX…` | `ERX…` | Une librairie avec sa technologie |
| Run | **`SRR…`** | **`ERR…`** | Les fichiers de lectures (FASTQ) |
| Assemblage | **`GCA_…`** (GenBank) / **`GCF_…`** (RefSeq) | `GCA_…` | Le génome assemblé |
| Séquence | `CP012345.1`, `NZ_CP…`, `NC_…` | idem | Un contig, un chromosome, un plasmide |

- Le suffixe `.1`, `.2` est la **version** de la séquence. Citez toujours la version exacte.
- **RefSeq** (`NC_`, `NZ_`, `WP_`, `GCF_`) est une sélection **curée et non redondante** du NCBI.
- Les protéines `WP_` sont des protéines RefSeq **non redondantes**, partagées par plusieurs génomes.

## 2. NCBI : sur le web

Le portail https://www.ncbi.nlm.nih.gov permet de choisir une base dans le menu déroulant.

### La syntaxe de recherche (valable dans toutes les bases Entrez)
```
"Klebsiella pneumoniae"[Organism] AND blaKPC[Gene]
"Escherichia coli"[Organism] AND "complete genome"[Title] AND 2020:2026[PDAT]
carbapenemase[Title] NOT review[Publication Type]                  (PubMed)
txid573[Organism:exp]                                              (K. pneumoniae et tous ses sous-taxons)
```
- Opérateurs **AND**, **OR**, **NOT** (en majuscules), parenthèses.
- Champs entre crochets : `[Organism]`, `[Gene]`, `[Title]`, `[Author]`, `[PDAT]` (date de publication), `[SLEN]` (longueur de la séquence).
- Le panneau **Advanced** construit la requête pour vous, et **History** permet de combiner des recherches.

### Les bases NCBI les plus utiles
| Base | Ce qu'on y trouve |
|------|-------------------|
| **Nucleotide** / Protein | Séquences (GenBank, RefSeq) |
| **Gene** | Fiche d'un gène : fonction, position, orthologues |
| **Assembly** / **Datasets** | Génomes assemblés, avec statistiques de qualité et téléchargement |
| **SRA** | Lectures brutes, et le **Run Selector** pour filtrer et télécharger les métadonnées |
| BioProject / BioSample | Projets, métadonnées des échantillons |
| **Taxonomy** | Arbre du vivant et identifiants (`txid`) |
| **PubMed** / PMC | Articles (PMC : texte intégral gratuit) |
| **Pathogen Detection** | Isolats de pathogènes du monde entier, regroupés en clusters de SNP, avec leurs gènes AMR (voir plus bas) |
| **BLAST** (web) | Recherche de similarité (blast.ncbi.nlm.nih.gov) |
| ClinVar, dbSNP | Variants humains |
| Conserved Domains (CDD) | Domaines protéiques |

### NCBI Pathogen Detection : la mine d'or pour l'AMR
https://www.ncbi.nlm.nih.gov/pathogens/
- **Isolates Browser** : chaque isolat avec son pays, sa date, sa source, ses **gènes AMR** (détectés par AMRFinderPlus) et son cluster de SNP. Filtrez par organisme, pays (`geo_loc_name`), gène, date, puis **téléchargez le tableau** (un TSV exploitable en R ou en Python).
- **MicroBIGG-E** : chercher un **gène** précis (par exemple blaNDM-5) dans tous les isolats.
- **SNP clusters** : des isolats séparés par peu de SNP, ce qui suggère des épidémies ou une transmission.
- C'est idéal pour répondre à des questions du type « Quelles carbapénémases circulent en Afrique de l'Ouest, et depuis quand ? » (voir B05).

## 3. NCBI : en ligne de commande

```bash
mamba create -n ncbi -y entrez-direct ncbi-datasets-cli sra-tools
mamba activate ncbi
export NCBI_API_KEY=...        # clé gratuite à créer sur votre compte NCBI : 10 requêtes/s au lieu de 3
```

### NCBI Datasets
```bash
# Résumé des génomes complets d'une espèce, en tableau
datasets summary genome taxon "Klebsiella pneumoniae" --assembly-level complete --as-json-lines \
  | dataformat tsv genome --fields accession,organism-name,assminfo-level,assmstats-total-sequence-len,assminfo-release-date > kpn.tsv
# Télécharger une liste de génomes
datasets download genome accession --inputfile accessions.txt --include genome,gff3,protein --filename lot.zip
# Un gène et ses orthologues
datasets download gene symbol gyrA --taxon "Escherichia coli" --filename gyrA.zip
```

### Entrez Direct (le « couteau suisse »)
```bash
esearch -db nucleotide -query '"Klebsiella pneumoniae"[Organism] AND blaOXA-48[Gene]' | efetch -format acc | head
esearch -db protein -query 'NDM-1[Protein Name] AND refseq[filter]' | efetch -format fasta > ndm1.faa
esearch -db pubmed -query 'carbapenemase AND (Benin OR Togo OR Nigeria) AND 2018:2026[PDAT]' \
  | efetch -format docsum | xtract -pattern DocumentSummary -element Id PubDate Title > articles.tsv
esearch -db sra -query 'PRJNA123456[BioProject]' | efetch -format runinfo > runinfo.csv
esearch -db biosample -query 'SAMN12345678' | efetch -format full
elink -db nucleotide -target protein -id NC_000913.3 | efetch -format acc | wc -l
```

### SRA : récupérer des lectures
```bash
prefetch SRR1234567 && fasterq-dump --split-files --threads 8 SRR1234567
vdb-dump --info SRR1234567            # informations sur le run
```

## 4. ENA (Europe) : souvent plus simple pour télécharger

- Sur le web : https://www.ebi.ac.uk/ena/browser/, avec la recherche avancée et le téléchargement direct des FASTQ.
- L'**API Portal** renvoie des tableaux de métadonnées :
```bash
# Tous les runs Illumina de K. pneumoniae (taxid 573) d'un pays donné, avec les liens FASTQ
curl -s "https://www.ebi.ac.uk/ena/portal/api/search?result=read_run&query=tax_tree(573)%20AND%20country=%22Benin*%22%20AND%20instrument_platform=%22ILLUMINA%22&fields=run_accession,sample_accession,collection_date,country,fastq_ftp&format=tsv" > ena_kpn_benin.tsv
column -t -s$'\t' ena_kpn_benin.tsv | head
# Télécharger les FASTQ
tail -n +2 ena_kpn_benin.tsv | cut -f5 | tr ';' '\n' | sed 's|^|https://|' | head -4 | xargs -n1 -P2 wget -nc
```
Il existe aussi un outil dédié : `enaBrowserTools` (`enaDataGet`, `enaGroupGet`).

## 5. UniProt (protéines)

- **Swiss-Prot** : environ 570 000 entrées **curées manuellement**, fiables. **TrEMBL** : des centaines de millions d'entrées prédites automatiquement.
- Une fiche UniProt contient la fonction, le nom du gène, l'organisme, les domaines, les sites actifs, les variants, les structures (PDB, AlphaFold), les références croisées et les publications.
- Syntaxe de recherche : `gene:blaKPC AND reviewed:true`, `organism_id:573 AND keyword:"Antibiotic resistance"`, `ec:3.5.2.6` (β-lactamases).
```bash
curl -s "https://rest.uniprot.org/uniprotkb/search?query=ec:3.5.2.6+AND+reviewed:true&format=tsv&fields=accession,gene_names,protein_name,organism_name,length&size=500" > betalactamases.tsv
curl -s "https://rest.uniprot.org/uniprotkb/stream?query=ec:3.5.2.6+AND+reviewed:true&format=fasta" > betalactamases.faa
curl -s "https://rest.uniprot.org/idmapping/run" --form 'from=UniProtKB_AC-ID' --form 'to=PDB' --form 'ids=P62593'   # correspondance d'identifiants : renvoie un jobId à interroger ensuite
```
**UniRef** (UniRef100, 90 et 50) regroupe les séquences par similarité, ce qui donne des bases plus petites pour DIAMOND.

## 6. Structures : PDB et AlphaFold DB

- **RCSB PDB** (rcsb.org) : des structures expérimentales (cristallographie aux rayons X, cryo-microscopie électronique, RMN).
  - La résolution se mesure en Å : plus elle est basse, meilleure elle est (moins de 2 Å est excellent).
  - On cherche par protéine, par ligand ou par séquence, et on visualise avec Mol\*.
- **AlphaFold DB** (alphafold.ebi.ac.uk) : des structures prédites pour presque tout UniProt. Leur fiabilité se lit avec le **pLDDT**.
```bash
curl -s -X POST https://search.rcsb.org/rcsbsearch/v2/query -H 'Content-Type: application/json' \
  -d '{"query":{"type":"terminal","service":"full_text","parameters":{"value":"KPC-2 carbapenemase"}},"return_type":"entry"}' \
  | jq -r '.result_set[].identifier' | head
```

## 7. Bases spécialisées pour la microbiologie et l'AMR

| Base | Usage | Accès |
|------|-------|-------|
| **CARD** (card.mcmaster.ca) | Gènes et mécanismes de résistance, avec une ontologie (ARO) ; outil RGI | web, téléchargement, `rgi` |
| **NCBI Reference Gene Catalog** | Base d'AMRFinderPlus : gènes AMR, mutations ponctuelles, virulence, stress | `amrfinder -u` |
| **ResFinder / PointFinder** (DTU, genepi.food.dtu.dk) | Gènes acquis, mutations, et **prédiction du phénotype** | web, en ligne de commande |
| **PubMLST** (pubmlst.org) | Schémas MLST/cgMLST, base d'isolats | web, API, `mlst` |
| **Pathogenwatch** (pathogen.watch) | Envoyez vos génomes : typage, AMR, arbre, carte | web |
| **Enterobase** | *Salmonella*, *E. coli*, *Klebsiella*… : typage et hiérarchie de clusters | web |
| **BV-BRC** (bv-brc.org) | Génomes, AMR phénotypique et génotypique, outils en ligne | web, CLI |
| **VFDB** | Facteurs de virulence | ABRicate |
| **PlasmidFinder**, **PLSDB** | Réplicons et plasmides complets | ABRicate, web |
| **GTDB** | Taxonomie fondée sur les génomes | GTDB-Tk |
| **SILVA**, Greengenes2 | ARNr 16S/18S (pour l'analyse des microbiotes) | QIIME 2, DADA2 |
| **KEGG** (kegg.jp) | Voies métaboliques, modules, gènes et organismes | web, API REST |
| **BacDive** | Données phénotypiques des souches | web |

```bash
# KEGG en ligne de commande (API REST)
curl -s https://rest.kegg.jp/find/ko/beta-lactamase | head
curl -s https://rest.kegg.jp/get/map01501 | head -30          # voie « résistance aux β-lactamines »
# PubMLST (API)
curl -s https://rest.pubmlst.org/db | jq -r '.[].name' | head
```

## 8. Littérature : chercher efficacement

- **PubMed** : utilisez les termes **MeSH** (le vocabulaire contrôlé), par exemple `"Drug Resistance, Bacterial"[MeSH] AND "Benin"[MeSH]`, et les filtres (revues systématiques, années, texte intégral gratuit).
- **Europe PMC** : beaucoup de textes intégraux, et une recherche dans le corps des articles.
- **bioRxiv / medRxiv** : prépublications **non relues par des pairs**, à lire avec esprit critique.
- **Google Scholar**, Semantic Scholar, Consensus : pour l'exploration et les citations.
- Gérez vos références avec **Zotero** (gratuit), qui s'intègre à Word et à LibreOffice.
- Pour une **revue systématique**, suivez la méthode **PRISMA**.

## 9. Déposer VOS données (une obligation pour publier)

1. **ENA** (avec un compte **Webin**) ou **NCBI** (avec le *Submission Portal*).
2. Créez un **BioProject**, puis des **BioSamples** avec la bonne **checklist de métadonnées**. Pour un pathogène clinique : le package « Pathogen: clinical or host-associated », ou les checklists MIxS (standards du GSC).
   - Champs typiques : organisme, souche, date et lieu de prélèvement, hôte, source, type d'échantillon.
3. Déposez les **lectures** (SRA/ENA), puis les **assemblages** (GenBank : le NCBI peut les annoter avec PGAP).
4. Vous pouvez choisir une **date de publication différée** (embargo jusqu'à l'acceptation de l'article).
5. Citez les numéros d'accession (`PRJNA…`/`PRJEB…`) dans la section « Data availability » de l'article.
6. Ne déposez **jamais** de données personnelles identifiantes. Les lectures humaines contaminant un échantillon clinique doivent être **filtrées** avant dépôt (par exemple avec `hostile`, ou par alignement contre le génome humain).

## 10. Les bonnes pratiques

- **Notez la version et la date** de chaque base utilisée (par exemple « CARD v4.0.0, consulté le 2026-03-01 ; base AMRFinderPlus 2026-02-14.1 »).
- Respectez les **licences** (la plupart sont ouvertes ; KEGG impose des restrictions en usage commercial).
- **Attention aux biais** : les bases publiques surreprésentent certains pays, les épidémies et les souches résistantes (on séquence ce qui pose problème). Une « prévalence » calculée sur des données publiques n'est **pas** une prévalence dans la population.
- Vérifiez les **métadonnées** : erreurs de pays, dates manquantes, espèces mal attribuées. Un contrôle qualité est indispensable avant toute analyse.

## Exercices B04

1. Pour un BioProject de votre choix, remontez la hiérarchie jusqu'aux runs SRR, puis téléchargez le *runinfo*.
2. Dans Pathogen Detection, filtrez les isolats de *K. pneumoniae* d'un pays d'Afrique de l'Ouest et téléchargez le tableau. Combien portent une carbapénémase, et lesquelles ?
3. Avec l'API ENA, listez les runs Nanopore d'*E. coli* déposés depuis 2023 et comptez-les par pays.
4. Téléchargez toutes les β-lactamases de Swiss-Prot (EC 3.5.2.6), et comptez-les par organisme.
5. Pour KPC-2 : trouvez son accession UniProt, une structure PDB, la prédiction AlphaFold et l'entrée CARD (ARO).
6. Construisez une requête PubMed qui renvoie moins de 200 articles sur la génomique de l'AMR en Afrique de l'Ouest, et exportez-la dans Zotero.
7. Rédigez la section « Data availability » fictive d'un article avec 20 génomes déposés.
