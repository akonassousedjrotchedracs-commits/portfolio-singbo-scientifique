# Module 01 — Fondamentaux : installation, terminal, système de fichiers

## 1. Qu'est-ce que Linux ?

- **Linux** au sens strict est un *noyau* (kernel) : le programme qui parle au matériel (CPU, mémoire, disques, réseau).
- Une **distribution** (Ubuntu, Debian, Fedora, Rocky, Arch…) ajoute au noyau des outils GNU, un gestionnaire de paquets, un bureau, etc.
- **Ubuntu** est basée sur Debian. Les versions **LTS** (Long Term Support : 22.04, 24.04, 26.04…) sont maintenues 5 ans : c'est celles qu'il faut utiliser sur un serveur ou pour de la recherche.
- La plupart des serveurs, des clusters de calcul (HPC) et des outils de bioinformatique tournent sous Linux. C'est pour ça qu'il est incontournable en génomique.

Les grandes familles :

| Famille | Distributions | Gestionnaire de paquets |
|---------|---------------|-------------------------|
| Debian | Debian, Ubuntu, Mint | `apt` / `dpkg` (.deb) |
| Red Hat | RHEL, Rocky, Alma, Fedora | `dnf` / `rpm` (.rpm) |
| Arch | Arch, Manjaro | `pacman` |
| SUSE | openSUSE, SLES | `zypper` |

## 2. Installer Ubuntu

### Option A — WSL2 (si vous êtes sous Windows)
Dans PowerShell, lancé en administrateur :
```powershell
wsl --install -d Ubuntu-24.04
```
Redémarrez, puis créez votre utilisateur et votre mot de passe. Vos fichiers Windows sont accessibles dans `/mnt/c/`.
> Travaillez **dans** le système de fichiers Linux (`~/`) et pas dans `/mnt/c`, qui est 5 à 10 fois plus lent pour la bioinfo.

### Option B — Installation native ou machine virtuelle
1. Téléchargez l'ISO sur ubuntu.com, puis vérifiez son empreinte :
   ```bash
   sha256sum ubuntu-24.04-desktop-amd64.iso   # à comparer avec SHA256SUMS sur le site
   ```
2. Créez une clé USB amorçable (avec Rufus, balenaEtcher ou `dd`).
3. Pendant l'installation, cochez **le chiffrement du disque (LUKS)** : c'est la base de la sécurité si l'ordinateur est volé.

### Premières commandes après l'installation
```bash
sudo apt update && sudo apt full-upgrade -y     # mettre à jour le système
sudo apt install -y build-essential curl wget git vim htop tree unzip
```

## 3. Le terminal et le shell

- Le **terminal** est la fenêtre. Le **shell** est le programme qui interprète vos commandes. Par défaut, c'est **bash** (il en existe d'autres : zsh, fish).
- Voici à quoi ressemble l'invite (le *prompt*) : `utilisateur@machine:~$`
  - `~` désigne votre dossier personnel (`/home/utilisateur`),
  - `$` indique un utilisateur normal, `#` indique root (l'administrateur).

Structure d'une commande :
```
commande  -options  arguments
ls        -l -h     /etc
ls        -lh       /etc       # on peut regrouper les options courtes
ls        --all                # les options longues commencent par --
```

### Raccourcis clavier indispensables
| Raccourci | Action |
|-----------|--------|
| `Tab` | Complétion automatique (à utiliser **tout le temps**) |
| `↑` / `↓` | Parcourir l'historique |
| `Ctrl+R` | Rechercher dans l'historique |
| `Ctrl+C` | Interrompre la commande en cours |
| `Ctrl+D` | Fin d'entrée ; ferme le shell |
| `Ctrl+L` | Effacer l'écran |
| `Ctrl+A` / `Ctrl+E` | Aller au début / à la fin de la ligne |
| `Ctrl+U` / `Ctrl+K` | Effacer avant / après le curseur |
| `Ctrl+W` | Effacer le mot précédent |
| `!!` | Relancer la dernière commande (ex. `sudo !!`) |
| `!$` | Reprendre le dernier argument de la commande précédente |

## 4. Obtenir de l'aide (la compétence n°1)

```bash
man ls            # le manuel complet (q pour quitter, / pour chercher)
ls --help         # aide courte
tldr tar          # exemples concrets (sudo apt install tldr ; puis tldr --update)
apropos copier    # chercher une commande par mot-clé
type cd           # cd est-il une commande interne, un alias ou un programme ?
which python3     # où se trouve l'exécutable
whatis grep       # description en une ligne
```
Les sections du manuel : 1 = commandes, 5 = formats de fichiers, 8 = administration. Par exemple, `man 5 passwd` décrit le fichier `/etc/passwd`.

## 5. L'arborescence (FHS)

Sous Linux, tout part de la racine `/`. Il n'y a pas de `C:` ni de `D:`.

| Dossier | Contenu |
|---------|---------|
| `/` | Racine |
| `/home/` | Dossiers personnels des utilisateurs |
| `/root/` | Dossier personnel de root |
| `/etc/` | Fichiers de **configuration** (texte) |
| `/bin`, `/usr/bin` | Programmes utilisateur |
| `/sbin`, `/usr/sbin` | Programmes d'administration |
| `/usr/local/` | Logiciels installés à la main |
| `/opt/` | Logiciels tiers |
| `/var/` | Données variables : **logs** (`/var/log`), caches, bases de données |
| `/tmp/` | Fichiers temporaires (vidé au redémarrage) |
| `/dev/` | Périphériques (`/dev/sda`, `/dev/null`) |
| `/proc/`, `/sys/` | Fichiers virtuels qui exposent l'état du noyau |
| `/mnt/`, `/media/` | Points de montage (clés USB, disques) |
| `/boot/` | Noyau et chargeur de démarrage |

> Philosophie Unix : **« tout est fichier »**. Un disque, un processus ou un port série se lisent comme des fichiers.

## 6. Navigation

```bash
pwd                 # où suis-je ?
ls                  # lister le contenu
ls -la              # format long + fichiers cachés (ceux qui commencent par .)
ls -lhS             # tailles lisibles, triées par taille
ls -lt              # triés par date
cd /etc             # chemin absolu (il commence par /)
cd documents        # chemin relatif (par rapport au dossier courant)
cd ..               # remonter d'un niveau
cd ~   ou   cd      # revenir au dossier personnel
cd -                # revenir au dossier précédent
tree -L 2           # afficher l'arborescence sur 2 niveaux
```
`.` désigne le dossier courant et `..` le dossier parent.

## 7. Gérer les fichiers et les dossiers

```bash
mkdir projet                    # créer un dossier
mkdir -p projet/{data,results,scripts}   # créer l'arborescence d'un coup
touch notes.txt                 # créer un fichier vide (ou mettre à jour sa date)
cp a.txt b.txt                  # copier
cp -r dossier/ copie/           # copier un dossier entier
cp -av src/ dst/                # archive : conserve droits, dates et liens
mv a.txt data/                  # déplacer
mv ancien.txt nouveau.txt       # renommer
rm fichier.txt                  # supprimer (DÉFINITIF, il n'y a pas de corbeille)
rm -r dossier/                  # supprimer un dossier
rm -i *.tmp                     # demander une confirmation pour chaque fichier
rmdir dossier_vide
ln -s /chemin/cible lien        # lien symbolique (raccourci)
```

> ⚠️ `rm -rf` ne pardonne pas. Ne lancez **jamais** `rm -rf /` ni `rm -rf $VAR/` si `$VAR` risque d'être vide. Vérifiez toujours d'abord avec `ls`.

### Caractères génériques (globbing)
```bash
ls *.fasta           # tous les fichiers qui finissent par .fasta
ls sample?.fq        # ? remplace exactement un caractère
ls sample[1-3].fq    # sample1, sample2, sample3
ls {R1,R2}.fastq.gz  # expansion d'accolades
echo {1..10}         # 1 2 3 ... 10
```

## 8. Lire des fichiers

```bash
cat fichier.txt          # afficher tout le fichier
less gros_fichier.txt    # parcourir page par page (/motif pour chercher, q pour quitter)
head -n 20 fichier       # les 20 premières lignes
tail -n 20 fichier       # les 20 dernières
tail -f /var/log/syslog  # suivre en temps réel
wc -l fichier            # nombre de lignes
file inconnu             # quel type de fichier est-ce ?
zcat reads.fastq.gz | head   # lire un fichier compressé sans le décompresser
```

## 9. Rechercher

```bash
find . -name "*.fasta"                 # par nom
find /data -type f -size +1G           # fichiers de plus de 1 Go
find . -mtime -7                       # modifiés il y a moins de 7 jours
find . -name "*.tmp" -delete           # trouver puis supprimer
find . -name "*.fq" -exec gzip {} \;   # lancer une commande sur chaque résultat
locate passwd                          # recherche rapide dans un index (sudo apt install plocate)
grep -r "TODO" scripts/                # chercher dans le contenu des fichiers
```

## 10. Archives et compression

```bash
tar -czvf archive.tar.gz dossier/     # créer une archive (c=create, z=gzip, v=verbose, f=file)
tar -xzvf archive.tar.gz              # extraire
tar -tzvf archive.tar.gz              # lister le contenu sans extraire
tar -cJf archive.tar.xz dossier/      # xz : plus compact, mais plus lent
gzip fichier ; gunzip fichier.gz
pigz -p 8 gros.fastq                  # gzip parallèle (très utile pour les FASTQ)
zip -r a.zip dossier/ ; unzip a.zip
```

## 11. Espace disque et informations système

```bash
df -h            # espace libre sur chaque système de fichiers
du -sh *         # taille de chaque élément du dossier courant
du -sh * | sort -h
free -h          # mémoire
uname -a         # version du noyau
lsb_release -a   # version d'Ubuntu
hostnamectl
lscpu ; nproc    # processeur et nombre de cœurs
lsblk            # disques et partitions
uptime
```

## 12. Variables d'environnement et personnalisation

```bash
echo $HOME $USER $SHELL
echo $PATH                    # dossiers où le shell cherche les commandes
export MA_VAR="bonjour"       # variable transmise aux programmes lancés ensuite
env                           # lister toutes les variables
```
Le fichier `~/.bashrc` est lu à chaque ouverture d'un shell interactif :
```bash
# à ajouter à la fin de ~/.bashrc
alias ll='ls -lah'
alias ..='cd ..'
alias update='sudo apt update && sudo apt full-upgrade -y'
export PATH="$HOME/bin:$PATH"
HISTSIZE=50000
HISTTIMEFORMAT='%F %T '
```
Puis rechargez-le : `source ~/.bashrc`

## Exercices du module 01

1. Créez cette arborescence en **une seule commande** :
   `~/bioinfo/{projet1,projet2}/{raw,clean,results,scripts,logs}`
2. Dans `projet1/raw`, créez les fichiers `sample1_R1.fastq` à `sample5_R2.fastq` (10 fichiers) avec une seule commande `touch` et des accolades.
3. Listez uniquement les fichiers R1, puis renommez `sample1_R1.fastq` en `S1_R1.fastq`.
4. Trouvez tous les fichiers de `/etc` qui finissent par `.conf` et comptez-les.
5. Affichez les 5 plus gros dossiers de `/usr` (`du` + `sort` + `head`).
6. Créez une archive `projet1.tar.gz`, supprimez le dossier, puis restaurez-le.
7. Ajoutez trois alias utiles à votre `~/.bashrc` et vérifiez qu'ils fonctionnent dans un nouveau terminal.
8. Avec `man`, trouvez l'option de `ls` qui affiche les tailles en unités lisibles **et** celle qui inverse le tri.

<details><summary>Solutions (1, 2, 4, 5)</summary>

```bash
mkdir -p ~/bioinfo/{projet1,projet2}/{raw,clean,results,scripts,logs}
cd ~/bioinfo/projet1/raw && touch sample{1..5}_R{1,2}.fastq
find /etc -name "*.conf" 2>/dev/null | wc -l
sudo du -sh /usr/* 2>/dev/null | sort -rh | head -5
```
</details>
