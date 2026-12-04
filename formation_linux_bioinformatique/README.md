# Formation complète : Linux (Ubuntu) → niveau expert + bioinformatique

> Pour quelqu'un qui part de zéro et veut devenir autonome, puis expert, en Linux,
> en sécurité, en automatisation et en analyse génomique et protéique
> (bactéries, résistance aux antimicrobiens, protéines).

## Comment utiliser cette formation

1. **Suivez les modules dans l'ordre.** Chaque module s'appuie sur le précédent.
2. **Tapez chaque commande vous-même** : ne faites pas de copier-coller. La mémoire vient des doigts.
3. **Faites les exercices** en fin de module. Un module est validé quand vous savez faire *tous* les exercices sans regarder la solution.
4. **Tenez un carnet** (`~/notes/linux.md`) où vous notez chaque commande nouvelle avec un exemple qui vous parle.
5. **Rythme conseillé** : 1 à 2 h par jour. Vous trouverez plus bas une durée estimée pour chaque module.

## Trois façons de suivre cette formation

Cette formation contient maintenant **quatre parcours** complémentaires. Choisissez selon votre besoin du moment (vous pouvez les mener en parallèle) :

- **[Parcours A — Linux complet (Ubuntu), sans biologie](parcours_A_linux_complet/README.md)** : tout ce que fait Linux, pour ouvrir votre terminal et **réaliser seul** n'importe quelle tâche système (bureau, serveur, réseau, services, sécurité, conteneurs, automatisation). 12 modules (A01–A12) + un laboratoire de 120 tâches.
- **[Parcours B — Biosciences : ADN, microbiologie, séquençage, bases de données](parcours_B_biosciences/README.md)** : comprendre la biologie et la technologie qui produisent les données, **maîtriser le séquençage de A à Z**, interroger les bases de données, et passer **d'une hypothèse à une analyse** menée vous-même, rester **dans le terminal** pour interroger les bases, et tout savoir sur les **protéines**. 8 modules (B01–B08).
- **Parcours intégré** (ci-dessous, modules 01–12) : Linux **et** bioinformatique réunis, du débutant à l'expert, pour appliquer directement à la génomique et aux protéines.
- **[Parcours D — Anglais (A2/B1 → C2)](parcours_D_anglais/README.md)** : formation complète en anglais rédigée en français, pour **comprendre et parler** l'anglais presque comme un natif : prononciation, grammaire de A à Z, vocabulaire, écoute, expression orale, lecture/écriture, anglais réel, habitudes et plan sur 12 mois. 12 modules (D01–D12).

Ordre conseillé si vous voulez tout : A01–A06 et B01–B04 d'abord (bases Linux + bases biologiques), puis les modules 05–12 et B05 (analyse et pipelines).

## Plan de la formation (parcours intégré Linux + bioinformatique)

| # | Module | Niveau | Durée |
|---|--------|--------|-------|
| 01 | [Fondamentaux : installation, terminal, système de fichiers](01_fondamentaux.md) | Débutant | 1–2 sem. |
| 02 | [Manipuler le texte : pipes, grep, sed, awk, regex, éditeurs](02_texte_pipes_regex.md) | Débutant → Interm. | 2 sem. |
| 03 | [Utilisateurs, permissions, processus, paquets, systemd](03_systeme_admin.md) | Intermédiaire | 2 sem. |
| 04 | [Réseau, SSH, disques, stockage, sauvegardes](04_reseau_ssh_stockage.md) | Intermédiaire | 2 sem. |
| 05 | [Bash scripting et automatisation (cron, systemd, Make, Git, Ansible)](05_bash_automatisation.md) | Interm. → Avancé | 3 sem. |
| 06 | [Sécurité : se protéger des attaques, durcissement, détection](06_securite.md) | Avancé | 3 sem. |
| 07 | [Environnement bioinformatique : conda, conteneurs, HPC/Slurm](07_environnement_bioinfo.md) | Intermédiaire | 1 sem. |
| 08 | [Formats de fichiers et bases de données biologiques](08_formats_bases_de_donnees.md) | Intermédiaire | 2 sem. |
| 09 | [Génomique bactérienne : du séquençage au rapport AMR](09_genomique_bacterienne.md) | Avancé | 4 sem. |
| 10 | [Protéines : similarité, domaines, alignements, structures](10_proteines.md) | Avancé | 2 sem. |
| 11 | [Programmer en bioinfo : Python, R, Snakemake, Nextflow](11_programmation_pipelines.md) | Avancé → Expert | 4 sem. |
| 12 | [Projets finaux, check-list « expert », certifications, ressources](12_projets_certification_ressources.md) | Expert | continu |

Durée totale réaliste : **6 à 9 mois** à raison d'une pratique régulière. Ensuite, on se perfectionne surtout en résolvant de vrais problèmes.

## Les 3 niveaux à atteindre

- **Autonome** (modules 1 à 4) : vous installez, configurez et dépannez une machine Ubuntu seul.
- **Avancé** (modules 5 à 8) : vous automatisez, vous sécurisez un serveur et vous travaillez proprement sur des données biologiques.
- **Expert** (modules 9 à 12) : vous écrivez des pipelines reproductibles, vous les lancez sur un cluster, vous auditez la sécurité d'un système et vous savez expliquer chaque choix.

## Matériel nécessaire

- Un PC avec au moins 8 Go de RAM (16 Go conseillés pour la bioinfo) et 100 Go libres.
- **Ubuntu 24.04 LTS**, installé de l'une de ces façons (voir module 01) :
  - en *dual boot* ou sur une machine dédiée (la meilleure option),
  - sous **WSL2** si vous êtes sur Windows (très bien pour la bioinfo),
  - dans une machine virtuelle (VirtualBox, UTM sur Mac).
- Pour les gros assemblages, un serveur ou un cluster de calcul (université, cloud).

> **Règle d'or de sécurité** : les exercices d'attaque et de test d'intrusion ne se font **que** sur vos propres machines ou sur des laboratoires prévus pour ça (TryHackMe, HackTheBox, VM volontairement vulnérables). Tester la machine de quelqu'un d'autre sans autorisation écrite est illégal.
