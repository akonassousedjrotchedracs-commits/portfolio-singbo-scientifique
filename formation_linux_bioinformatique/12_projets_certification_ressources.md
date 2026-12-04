# Module 12 — Projets finaux, check-list « expert », certifications et ressources

## 1. Projets de fin de formation (à mettre dans votre portfolio)

### Projet A — Serveur de laboratoire sécurisé et automatisé
- Une VM ou un VPS Ubuntu Server 24.04, durci (checklist du module 06, score Lynis supérieur à 80).
- Accès SSH par clé seulement, via WireGuard, avec fail2ban.
- JupyterLab et RStudio Server accessibles **uniquement** par tunnel SSH.
- Sauvegardes restic chiffrées quotidiennes (timer systemd) avec un test de restauration documenté.
- Supervision Netdata et alertes disque et mémoire par e-mail.
- **Tout est décrit dans un playbook Ansible** : reconstruire le serveur doit prendre moins de 15 minutes.

### Projet B — Pipeline de surveillance de l'AMR bactérienne
- Un workflow Snakemake (ou Nextflow) : lectures Illumina → QC → assemblage → qualité → annotation → MLST → AMR → plasmides → pangénome → arbre.
- Une feuille d'échantillons en entrée et un rapport HTML (MultiQC + Quarto) en sortie.
- Des environnements conda ou des conteneurs figés, des tests sur un mini jeu de données, l'intégration continue GitHub Actions.
- Application à 20 à 50 génomes publics (par exemple des *K. pneumoniae* ou *E. coli* d'Afrique de l'Ouest disponibles dans l'ENA), avec une interprétation épidémiologique.

### Projet C — Étude d'une famille de protéines de résistance
- Collecte des séquences (UniProt / NCBI) → regroupement avec MMseqs2 → alignement → phylogénie.
- Domaines (InterProScan), structures (AlphaFold DB / ColabFold), comparaison structurale (Foldseek / TM-align).
- Cartographie des mutations connues sur la structure 3D (PyMOL), avec des figures de qualité publication.

### Projet D — Base de données de métadonnées et tableau de bord
- Une base PostgreSQL ou SQLite (échantillons, résultats AMR, ST, dates, sites).
- Des requêtes SQL d'analyse et un tableau de bord (Streamlit ou R Shiny) pour explorer les résistances.

## 2. Check-list « niveau expert » (cochez honnêtement)

### Système
- [ ] J'explique la séquence de démarrage (UEFI → GRUB → noyau → systemd) et je sais réparer un démarrage cassé.
- [ ] Je gère des utilisateurs, des groupes, des permissions spéciales et des ACL sans consulter de documentation.
- [ ] J'écris et je durcis un service systemd, et je diagnostique une panne avec `journalctl`.
- [ ] Je diagnostique un problème de performance (CPU, mémoire, entrées-sorties, réseau) avec `top`, `vmstat`, `iostat`, `ss`, `lsof` et `strace`.
- [ ] J'ajoute un disque, je gère LVM, RAID et LUKS, et je répare un `fstab` cassé.
- [ ] Je configure le réseau (Netplan), le DNS, le pare-feu et SSH (avec ProxyJump et tunnels).

### Automatisation
- [ ] J'écris des scripts bash robustes (mode strict, getopts, trap, idempotence) qui passent ShellCheck.
- [ ] Je maîtrise grep, sed, awk, find, xargs et parallel pour traiter des fichiers de plusieurs Go.
- [ ] Je planifie des tâches avec cron et les timers systemd.
- [ ] Je décris une infrastructure avec Ansible et je versionne tout avec Git.

### Sécurité
- [ ] Je durcis un serveur selon CIS/ANSSI et je justifie chaque mesure.
- [ ] Je configure fail2ban, auditd, AIDE et AppArmor, et je lis leurs journaux.
- [ ] Je sais réagir à une compromission (isoler, collecter, analyser, reconstruire).
- [ ] Je gère les secrets correctement (pas de secret dans Git, chiffrement GPG/age).

### Bioinformatique
- [ ] Je connais les formats FASTA, FASTQ, SAM/BAM, VCF, GFF et BED, et leurs pièges (coordonnées en base 0 ou 1).
- [ ] Je télécharge des données depuis NCBI, ENA, SRA, UniProt et PDB en ligne de commande.
- [ ] J'assemble, j'évalue et j'annote un génome bactérien, et j'en interprète les gènes AMR.
- [ ] Je construis et j'interprète un arbre phylogénétique (pangénome, recombinaison, distances SNP).
- [ ] J'analyse des protéines : BLAST/DIAMOND, HMMER, alignements multiples, structures.
- [ ] J'écris des workflows Snakemake ou Nextflow portables, en local comme sur Slurm.
- [ ] J'analyse et je visualise les résultats en Python (pandas, Biopython) et en R (tidyverse, ggtree).
- [ ] Mes analyses sont reproductibles : Git, environnements figés, README, données déposées.

## 3. Certifications reconnues (optionnelles, mais utiles pour un CV)

| Certification | Organisme | Niveau | Remarque |
|---------------|-----------|--------|----------|
| **Linux Essentials** | LPI | Débutant | Bonne première étape |
| **LFCA** | Linux Foundation | Débutant | Notions de cloud et DevOps |
| **LPIC-1** (101 + 102) | LPI | Administrateur | Très reconnue, indépendante des distributions |
| **LFCS** | Linux Foundation | Administrateur | Examen pratique |
| **RHCSA** | Red Hat | Administrateur | La plus cotée en entreprise (examen pratique sur RHEL) |
| **LPIC-2**, **RHCE** | LPI / Red Hat | Avancé | RHCE est centrée sur Ansible |
| **CompTIA Security+** | CompTIA | Sécurité, débutant | |
| **LPIC-3 Security**, **CKS**, **OSCP** | — | Sécurité, expert | OSCP est offensive et très exigeante |

## 4. Ressources recommandées

### Linux et administration
- *The Linux Command Line*, de William Shotts (gratuit en ligne : linuxcommand.org), **à lire en premier**.
- *How Linux Works*, de Brian Ward, pour comprendre le fonctionnement interne.
- *UNIX and Linux System Administration Handbook* (Nemeth et al.), la référence de l'administration.
- La documentation Ubuntu Server (ubuntu.com/server/docs) et le wiki d'Arch Linux (excellent, même pour Ubuntu).
- OverTheWire **Bandit** : un jeu en ligne de commande, parfait pour s'entraîner.
- explainshell.com (explique n'importe quelle commande) et crontab.guru.

### Bash
- *Bash Guide* et *BashFAQ* sur mywiki.wooledge.org (la référence pour écrire du bash correct).
- ShellCheck (shellcheck.net).

### Sécurité
- Le guide de l'ANSSI sur la configuration d'un système GNU/Linux (en français).
- CIS Benchmark Ubuntu Linux 24.04.
- TryHackMe (parcours débutant, puis « SOC Level 1 » et « Jr Penetration Tester »), HackTheBox.
- MITRE ATT&CK (techniques d'attaque et détections associées).

### Bioinformatique
- *Bioinformatics Data Skills*, de Vince Buffalo (O'Reilly) : **le livre de référence** pour Unix appliqué à la bioinfo.
- *Biostar Handbook* (biostarhandbook.com).
- Galaxy Training Network (training.galaxyproject.org) : des tutoriels guidés gratuits, sur la génomique bactérienne et l'AMR notamment.
- Les tutoriels Snakemake (snakemake.readthedocs.io) et la formation nf-core (nf-co.re/docs/usage/getting_started/training).
- Rosalind (rosalind.info) : des problèmes de bioinfo à résoudre en Python.
- La documentation de Bakta, AMRFinderPlus, Panaroo et IQ-TREE : lisez les manuels des outils que vous utilisez.
- Communautés : Biostars et Bioinformatics Stack Exchange ; en Afrique, **H3ABioNet** et **ASBCB** (formations et réseau).
- Cours en ligne : « Genomic Data Science » (Johns Hopkins, Coursera), EMBL-EBI Training (gratuit).

### Python et R
- *Python for Data Analysis* (Wes McKinney, gratuit en ligne), le tutoriel Biopython (*Biopython Tutorial and Cookbook*).
- *R for Data Science*, 2e édition (r4ds.hadley.nz, gratuit), les vignettes Bioconductor.

## 5. Planning conseillé sur 9 mois

| Mois | Modules | Objectif mesurable |
|------|---------|--------------------|
| 1 | 01, 02 | Finir Bandit niveau 15 et `vimtutor` ; utiliser awk et sed sans aide |
| 2 | 03, 04 | Serveur personnel avec SSH par clé, rsync et restic |
| 3 | 05 | 5 scripts utiles qui passent ShellCheck, versionnés dans Git |
| 4 | 06 | Serveur durci, score Lynis supérieur à 80, playbook Ansible |
| 5 | 07, 08 | Environnements conda prêts ; données téléchargées depuis NCBI et ENA |
| 6 | 09 | Pipeline bash complet sur 5 génomes avec un rapport |
| 7 | 10 | Projet C (protéines) terminé |
| 8 | 11 | Workflow Snakemake du projet B avec CI ; test de nf-core/bacass |
| 9 | 12 | Projets dans le portfolio GitHub ; inscription à LPIC-1 ou RHCSA (optionnel) |

## 6. Les habitudes qui font un expert

1. **Lire les messages d'erreur en entier**, puis la page `man`, puis la documentation officielle, *avant* de chercher sur Internet.
2. **Comprendre avant de copier** : n'exécutez jamais une commande que vous ne savez pas expliquer, surtout avec `sudo`.
3. **Tout noter** (carnet, README) et **tout versionner** (Git).
4. **Automatiser dès la deuxième fois** qu'on fait la même chose.
5. **Tester sur petit** (un échantillon, une VM) avant de lancer sur tout.
6. **Sauvegarder avant de modifier** (`cp fichier{,.bak}`), et avoir un plan de retour arrière.
7. **Enseigner** : expliquer à quelqu'un d'autre est le meilleur test de compréhension.
