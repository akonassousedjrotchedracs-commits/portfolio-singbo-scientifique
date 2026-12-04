# B07 — Chercher dans les bases de données depuis le terminal

> Objectif : **rester dans votre terminal** et interroger NCBI, ENA, UniProt, PDB, KEGG…
> sans passer par un navigateur. Pour chaque outil : à quoi il sert, comment il marche,
> la commande exacte, pourquoi celui-ci, et les pièges.

## 0. Pourquoi chercher en ligne de commande plutôt qu'au navigateur

| Au navigateur | Au terminal |
|---------------|-------------|
| Clics, copier-coller, 50 résultats à la fois | Une requête = un tableau exploitable |
| Non reproductible (impossible à rejouer) | Reproductible : la commande **est** la trace |
| Difficile pour 500 génomes | Boucle sur 500 génomes trivialement |
| Résultats « pour l'œil » | Résultats canalisables (`| grep | awk | sort`) |

**La règle d'expert :** une recherche sérieuse doit pouvoir être **rejouée** et **documentée**. Le terminal donne les deux gratuitement : vous notez la commande, et vous l'avez pour toujours.

## 1. Installer la boîte à outils

```bash
mamba create -n recherche -y entrez-direct ncbi-datasets-cli sra-tools blast jq csvtk
mamba activate recherche
```
Créez une **clé API NCBI** (gratuite, dans votre compte NCBI → Account Settings → API Key), puis :
```bash
echo 'export NCBI_API_KEY="votre_cle"' >> ~/.bashrc && source ~/.bashrc
```
**Pourquoi.** Sans clé, NCBI limite à 3 requêtes/seconde et peut vous bloquer ; avec, 10/s. Pour des centaines de requêtes, c'est la différence entre « ça marche » et « ça échoue à moitié ».

---

## 2. Entrez Direct (EDirect) — interroger TOUT le NCBI

EDirect est une **suite de petits programmes** qu'on **branche par des pipes**, exactement comme les outils Unix. C'est le cœur de la recherche NCBI au terminal.

| Programme | Rôle | Analogie Unix |
|-----------|------|---------------|
| `esearch` | lance une recherche dans une base, renvoie un « jeton » de résultats | la requête |
| `efetch` | télécharge les enregistrements (FASTA, GenBank, résumé…) | « donne-moi le contenu » |
| `esummary` | résumé structuré (XML) de chaque résultat | la fiche courte |
| `elink` | suit les liens entre bases (nucléotide → protéine → PubMed) | la jointure |
| `xtract` | extrait des champs du XML vers un tableau (TSV) | `awk` pour le XML |
| `efilter` | filtre un jeu de résultats (date, type…) | `grep` |

### Le schéma de base
```bash
esearch -db <base> -query "<requête>" | efetch -format <format>
```

### La syntaxe de requête (la même qu'au navigateur)
```
"Klebsiella pneumoniae"[Organism] AND blaKPC[Gene]
"Escherichia coli"[Organism] AND "complete genome"[Title] AND 2020:2026[PDAT]
txid573[Organism:exp]            # K. pneumoniae ET tous ses sous-taxons
NDM-1[Protein Name] AND refseq[filter]
```
- Opérateurs **AND / OR / NOT** en MAJUSCULES, parenthèses pour grouper.
- **Champs** entre crochets : `[Organism]` `[Gene]` `[Title]` `[Author]` `[PDAT]` (date) `[SLEN]` (longueur). Liste complète : `einfo -db nucleotide -fields`.
- **Pourquoi les champs.** Sans champ, `KPC` cherche partout (bruit) ; `KPC[Gene]` cible le champ gène (précision). La précision, c'est le choix du bon champ.

### Exemples expliqués
```bash
# 1) Combien de génomes complets de K. pneumoniae ? (esearch affiche le Count sans rien télécharger)
esearch -db assembly -query '"Klebsiella pneumoniae"[Organism] AND "complete genome"[Assembly Level]'
#    → lisez <Count>…</Count> : on COMPTE avant de télécharger (bon réflexe : savoir combien ça pèse)

# 2) Récupérer des séquences nucléotidiques d'un gène de résistance
esearch -db nucleotide -query 'blaNDM-1[Gene] AND Klebsiella[Organism]' \
  | efetch -format fasta > ndm1_kpn.fasta
grep -c '^>' ndm1_kpn.fasta          # combien de séquences obtenues

# 3) Protéines KPC de RefSeq (curées, non redondantes)
esearch -db protein -query 'KPC[Protein Name] AND refseq[filter]' \
  | efetch -format fasta > kpc.faa

# 4) Transformer une recherche en TABLEAU exploitable (le vrai pouvoir)
esearch -db assembly -query '"Klebsiella pneumoniae"[Organism] AND "complete genome"[Assembly Level]' \
  | esummary \
  | xtract -pattern DocumentSummary -element AssemblyAccession,Organism,SubmissionDate \
  > kpn_genomes.tsv
head kpn_genomes.tsv ; wc -l kpn_genomes.tsv

# 5) Suivre les liens : d'un génome vers ses protéines
esearch -db nuccore -query "NC_000913.3" | elink -target protein | efetch -format fasta > ecoli_prot.faa

# 6) Littérature : titres et dates d'articles
esearch -db pubmed -query 'carbapenemase AND (Benin OR Togo OR Nigeria) AND 2018:2026[PDAT]' \
  | esummary | xtract -pattern DocumentSummary -element Id,PubDate,Title > articles.tsv
```
**Pourquoi `esummary | xtract` plutôt que `efetch -format fasta`.** `efetch` donne les **séquences** (pour analyser) ; `esummary | xtract` donne un **tableau de métadonnées** (pour trier, compter, décider). Vous choisissez selon que vous voulez les données brutes ou leur description.

**Pièges EDirect.**
- Toujours **compter avant de télécharger** (`esearch` seul affiche `<Count>`), sinon vous lancez un rapatriement de 50 000 séquences sans le vouloir.
- Pour de gros volumes, EDirect gère la pagination tout seul, mais soyez patient et gardez la clé API.
- Les guillemets : la requête va entre `'…'` (simples) pour protéger les `"…"` internes des champs.

---

## 3. NCBI Datasets — télécharger des génomes proprement

`datasets`/`dataformat` est l'outil **moderne** pour les génomes (plus simple qu'EDirect pour ce cas précis).
```bash
# Résumé en tableau : accession, organisme, niveau, taille
datasets summary genome taxon "Klebsiella pneumoniae" --assembly-level complete --as-json-lines \
  | dataformat tsv genome --fields accession,organism-name,assminfo-level,assmstats-total-sequence-len \
  > kpn.tsv
csvtk -t pretty kpn.tsv | head

# Télécharger UN génome avec gène + protéines + annotation
datasets download genome accession GCF_000005845.2 --include genome,gff3,protein,gbff --filename ecoli.zip
unzip -o ecoli.zip -d ecoli

# Télécharger une LISTE de génomes (une accession par ligne)
datasets download genome accession --inputfile accessions.txt --include genome --filename lot.zip
```
**Pourquoi `datasets` et pas EDirect pour les génomes.** `datasets` connaît la structure « assemblage » (génome + annotation + protéines en un paquet cohérent, avec checksums). EDirect reste meilleur pour les **recherches fines** et les **liens entre bases**. On utilise les deux, chacun pour sa force.

---

## 4. SRA / ENA — récupérer des lectures brutes (FASTQ)

### Depuis NCBI (sra-tools)
```bash
prefetch SRR1234567                                   # télécharge le .sra (reprenable)
fasterq-dump --split-files --threads 8 SRR1234567     # .sra → FASTQ (R1/R2)
pigz SRR1234567_*.fastq                                # compresser
```
### Depuis l'ENA (souvent plus simple : FASTQ direct, et des requêtes en tableau)
```bash
# Tous les runs Illumina de K. pneumoniae (taxid 573), avec les liens FASTQ
curl -s "https://www.ebi.ac.uk/ena/portal/api/search?result=read_run&query=tax_tree(573)%20AND%20instrument_platform=%22ILLUMINA%22&fields=run_accession,sample_accession,collection_date,country,fastq_ftp&limit=50&format=tsv" \
  > ena_runs.tsv
csvtk -t headers ena_runs.tsv            # voir les colonnes
# Télécharger les FASTQ listés
tail -n +2 ena_runs.tsv | cut -f5 | tr ';' '\n' | sed 's|^|https://|' | xargs -n1 -P2 wget -nc
```
**Pourquoi l'ENA en plus de SRA.** Même données (échangées via l'INSDC), mais l'ENA sert le **FASTQ directement** (pas de conversion) et son **Portal API** renvoie des **tableaux filtrables** parfaits pour le terminal. Choisissez SRA si l'accession est un `SRR…` connu, l'ENA pour **chercher** des runs par critères.

**Piège.** Vérifiez toujours la **taille** et la **profondeur** attendue avant de télécharger des centaines de runs (voir le calcul de couverture, B03) : les FASTQ pèsent vite des dizaines de Go.

---

## 5. UniProt — chercher des protéines (API REST au terminal)

UniProt n'a pas de petit outil dédié : on l'interroge par **curl** sur son API REST. On choisit les champs voulus et le format (`tsv`, `fasta`, `json`).
```bash
# Toutes les β-lactamases curées (EC 3.5.2.6), en tableau
curl -s "https://rest.uniprot.org/uniprotkb/search?query=ec:3.5.2.6+AND+reviewed:true&format=tsv&fields=accession,gene_names,protein_name,organism_name,length&size=500" \
  > betalactamases.tsv
csvtk -t nrow betalactamases.tsv ; csvtk -t pretty betalactamases.tsv | head

# Les séquences correspondantes (stream = tout le jeu, sans pagination manuelle)
curl -s "https://rest.uniprot.org/uniprotkb/stream?query=ec:3.5.2.6+AND+reviewed:true&format=fasta" \
  > betalactamases.faa

# Une protéine précise par accession
curl -s "https://rest.uniprot.org/uniprotkb/P62593.fasta"          # TEM-1
curl -s "https://rest.uniprot.org/uniprotkb/P62593.txt" | grep -E '^(DE|OS|FT)'   # fonction, organisme, sites
```
- **Syntaxe** : `gene:blaCTX-M-15`, `organism_id:573`, `reviewed:true` (Swiss-Prot), `keyword:"Antibiotic resistance"`, `ec:3.5.2.6`, `length:[200 TO 400]`.
- **`search` vs `stream`.** `search` renvoie une page (paramètre `size`, max 500) ; `stream` renvoie **tout** le jeu d'un coup. Pour un gros téléchargement, `stream` ; pour explorer, `search`.
- **Pourquoi `reviewed:true` presque toujours.** Swiss-Prot est **curé à la main** (fiable) ; TrEMBL est prédit automatiquement (bruit, redondance, erreurs). Commencez toujours curé.

---

## 6. BLAST au terminal — chercher par similarité de séquence

C'est **la** recherche biologique : « quelles séquences ressemblent à la mienne ? » (voir aussi module 10).
```bash
# A) Base LOCALE (rapide, reproductible, hors ligne) — le choix pro
makeblastdb -in proteome.faa -dbtype prot -out db/proteome -parse_seqids
blastp -query ma_proteine.faa -db db/proteome -evalue 1e-10 -num_threads 8 \
  -max_target_seqs 25 \
  -outfmt "6 qseqid sseqid pident length qcovs evalue bitscore stitle" \
  > resultats.tsv
csvtk -t -H pretty resultats.tsv | head

# B) Contre les serveurs NCBI (sans base locale, lent, pour quelques séquences)
blastn -query inconnu.fasta -db nt -remote -outfmt 6 -max_target_seqs 5
```
**Comment lire la sortie (format 6).** `pident` = % d'identité, `qcovs` = % de la requête couvert, `evalue` = probabilité d'un tel résultat par hasard (plus c'est petit, mieux c'est ; < 1e-5 significatif, < 1e-30 très fort), `bitscore` = score indépendant de la taille de la base (**la valeur à comparer entre recherches**).
- **Pourquoi regarder identité ET couverture ensemble.** 100 % d'identité sur 20 % de la protéine ne prouve rien (un simple domaine partagé). Il faut une forte identité sur une forte couverture.
- **Pourquoi `blastp` vs `blastn` vs `blastx`.** `blastp` protéine↔protéine (le plus sensible pour la fonction), `blastn` nucléotide↔nucléotide (identité fine, ex. même gène), `blastx` traduit votre ADN pour le comparer à des protéines (ex. annoter un contig). Choisissez selon ce que vous avez et ce que vous cherchez.
- **Pourquoi `diamond`/`mmseqs2` parfois.** Contre des millions de séquences (UniRef, NR), BLASTP est trop lent ; **DIAMOND** fait le même travail 100 à 10 000× plus vite (module 10). BLAST reste la référence pour la sensibilité sur de petits jeux.
- **Piège.** `-max_target_seqs 1` ne donne **pas** « le meilleur résultat » (subtilité de l'algorithme) : demandez-en plusieurs et triez sur le bitscore.

---

## 7. Autres bases au terminal (curl + jq)

```bash
# KEGG (voies métaboliques) — API REST texte
curl -s https://rest.kegg.jp/find/ko/beta-lactamase | head
curl -s https://rest.kegg.jp/get/map01501 | head -30      # voie « résistance aux β-lactamines »

# PubMLST (typage MLST) — API JSON
curl -s https://rest.pubmlst.org/db | jq -r '.[].name' | head

# PDB (structures) — API de recherche JSON (POST)
curl -s -X POST https://search.rcsb.org/rcsbsearch/v2/query \
  -H 'Content-Type: application/json' \
  -d '{"query":{"type":"terminal","service":"full_text","parameters":{"value":"KPC-2 carbapenemase"}},"return_type":"entry"}' \
  | jq -r '.result_set[].identifier' | head
# puis télécharger une structure :
wget https://files.rcsb.org/download/1ZG4.pdb
```
**Pourquoi `jq`.** Ces API renvoient du **JSON** ; `jq` est à JSON ce qu'`awk` est aux colonnes : il extrait, filtre, reformate. `jq -r '.result_set[].identifier'` = « sors chaque identifiant, sans guillemets ».

---

## 8. Du tableau à la conclusion : enchaîner recherche et analyse

Le but n'est pas de télécharger, c'est de **répondre à une question**. L'enchaînement type :
```bash
# Question : quelles carbapénémases sont les plus fréquentes parmi les K. pneumoniae de RefSeq ?
esearch -db protein -query '(KPC OR NDM OR "OXA-48" OR VIM OR IMP) AND Klebsiella pneumoniae[Organism] AND refseq[filter]' \
  | esummary \
  | xtract -pattern DocumentSummary -element Title \
  | grep -oE '(KPC|NDM|OXA-48|VIM|IMP)[- ]?[0-9]*' \
  | sort | uniq -c | sort -rn
```
On reconnaît l'idiome `… | sort | uniq -c | sort -rn` du module A00 : **la recherche en base se termine par les mêmes outils Unix** que tout le reste. C'est pour ça que Linux et la bioinformatique sont le même métier.

**Toujours noter, pour la reproductibilité :** la base, la date de consultation, la requête exacte, le nombre de résultats. Exemple de ligne de carnet :
> `2026-03-01 — NCBI protein — "(KPC OR NDM...) AND Klebsiella pneumoniae[Organism] AND refseq[filter]" — 1 284 résultats.`

## 9. Pièges transversaux

- **Biais des bases publiques.** On y dépose surtout ce qui pose problème (souches résistantes, épidémies) : un « comptage » n'est **pas** une prévalence de population (voir B05).
- **Versions.** Une séquence a une version (`NC_000913.3`). Citez-la ; elle peut changer.
- **Débit et politesse.** Respectez les limites (clé API, `-P 2` plutôt que `-P 50` sur wget), sinon vous êtes bloqué.
- **Licences.** La plupart des données sont ouvertes ; KEGG restreint l'usage commercial.
- **Vérifier les métadonnées.** Pays mal saisis, dates manquantes, espèces erronées : contrôlez avant de conclure.

## Exercices B07

1. Comptez (sans télécharger) le nombre de génomes complets d'*E. coli* au NCBI, puis récupérez-en 5 en tableau (accession, date).
2. Récupérez toutes les protéines NDM de RefSeq, puis comptez les variants (NDM-1, NDM-5…) avec `grep -oE | sort | uniq -c`.
3. Via l'API ENA, listez les runs **Nanopore** de *K. pneumoniae* depuis 2023 et comptez-les par pays avec `csvtk`.
4. Téléchargez toutes les β-lactamases curées d'UniProt (EC 3.5.2.6) en TSV, et donnez les 5 organismes les plus représentés.
5. Faites un `blastp` local d'une protéine KPC contre un protéome, et interprétez les 3 meilleurs résultats (identité, couverture, bitscore).
6. Écrivez un script `chercher_gene.sh GENE ORGANISME` qui renvoie le nombre de séquences et les télécharge, en notant la requête dans un fichier de log daté.
