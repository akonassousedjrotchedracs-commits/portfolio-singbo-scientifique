# Parcours A — Linux complet (Ubuntu), sans biologie

> Objectif : ouvrir votre terminal et **réaliser seul** n'importe quelle tâche qu'on vous demande sur une machine Linux,
> que ce soit un poste de travail, un serveur, le réseau, des services, la sécurité ou l'automatisation.

Ce parcours ne parle **pas** de génomique. Il couvre Linux pour lui-même, de l'utilisation quotidienne d'Ubuntu jusqu'à l'administration avancée.

## Plan

| # | Module | Ce que vous saurez faire |
|---|--------|--------------------------|
| A00 | [**Référence : chaque commande expliquée**](A00_reference_commandes_expliquees.md) | Pour chaque commande : définition, rôle exact, contexte, **pourquoi celle-ci et pas une autre**, pièges |
| A01 | [Ubuntu au quotidien (bureau)](A01_ubuntu_quotidien.md) | Installer, configurer et utiliser Ubuntu comme ordinateur principal |
| A02 | [Le shell en profondeur](A02_shell_en_profondeur.md) | Comprendre exactement ce que fait bash quand vous tapez une commande |
| A03 | [Fichiers et systèmes de fichiers](A03_fichiers_systemes_de_fichiers.md) | inodes, liens, montages, ext4, Btrfs, réparation, images disque |
| A04 | [Processus, mémoire, noyau](A04_processus_memoire_noyau.md) | Signaux, mémoire, strace, cgroups, namespaces, modules du noyau |
| A05 | [Matériel, démarrage et dépannage](A05_materiel_demarrage_depannage.md) | Diagnostiquer le matériel, réparer GRUB, récupérer un mot de passe ou un système cassé |
| A06 | [Réseau avancé et services réseau](A06_reseau_avance.md) | Sous-réseaux, routage, DNS, DHCP, NFS, Samba, WireGuard, pare-feu et NAT |
| A07 | [Serveurs web et bases de données](A07_serveurs_web_bdd.md) | nginx, HTTPS, déploiement d'application, PostgreSQL, SQL |
| A08 | [Virtualisation et conteneurs](A08_virtualisation_conteneurs.md) | KVM, Multipass, LXD, Docker, Compose, Podman, Kubernetes |
| A09 | [Développer et compiler sous Linux](A09_developper_compiler.md) | gcc, make, CMake, bibliothèques, gdb, Python, paquets .deb |
| A10 | [Automatisation avancée (projets complets)](A10_automatisation_avancee.md) | 6 scripts d'administration réels, Ansible avancé, Python pour l'administration |
| A11 | [Performance, supervision et cloud](A11_performance_supervision_cloud.md) | Méthode USE, analyse en 60 secondes, Prometheus et Grafana, cloud-init, Terraform |
| A12 | [**Laboratoire : 120 tâches pour devenir autonome**](A12_labo_120_taches.md) | La méthode pour résoudre seul une tâche, avec des exercices gradués |

Modules complémentaires, déjà écrits dans le dossier parent et qui ne parlent pas de biologie :
- [06 — Sécurité, protection contre les attaques, durcissement](../06_securite.md),
- [05 — Bash et automatisation](../05_bash_automatisation.md), en ignorant le petit exemple fastp.

Les modules [01](../01_fondamentaux.md) à [04](../04_reseau_ssh_stockage.md) servent de **démarrage rapide**. Le parcours A va beaucoup plus loin.

## Monter votre laboratoire personnel (à faire en premier)

Vous allez casser des choses, c'est le but. Travaillez donc dans des **machines virtuelles jetables**.

```bash
# Sur votre Ubuntu (ou sous WSL2), avec Multipass, le plus simple :
sudo snap install multipass
multipass launch 24.04 --name lab1 --cpus 2 --memory 2G --disk 15G
multipass launch 24.04 --name lab2 --cpus 1 --memory 1G --disk 10G
multipass list
multipass shell lab1          # vous êtes dans la VM
multipass snapshot lab1 --name propre     # point de restauration (la VM doit être arrêtée : multipass stop lab1)
multipass restore lab1.propre
multipass delete --purge lab2
```
Autres options : VirtualBox (interface graphique), ou KVM et virt-manager (module A08).

## La méthode d'apprentissage

1. **Lisez** une section, puis **refaites tout** dans la VM, sans copier-coller.
2. **Cassez volontairement** (supprimez un fichier de configuration, remplissez le disque, bloquez SSH), puis réparez.
3. Pour chaque commande nouvelle, ouvrez `man`, puis notez-la dans votre carnet avec **votre** exemple.
4. À la fin de chaque module, faites les tâches correspondantes du **module A12** sans regarder les solutions.
5. Une fois par semaine, refaites de mémoire 10 tâches déjà faites : la répétition espacée fixe les connaissances.
