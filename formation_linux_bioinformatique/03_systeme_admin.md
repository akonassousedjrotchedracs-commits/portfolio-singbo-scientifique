# Module 03 — Utilisateurs, permissions, processus, paquets, systemd, journaux

## 1. Utilisateurs et groupes

- Chaque utilisateur a un **UID** ; root a l'UID 0. Chaque groupe a un **GID**.
- Les fichiers clés :
  - `/etc/passwd` : liste des comptes,
  - `/etc/shadow` : mots de passe hachés (lisible par root seulement),
  - `/etc/group` : liste des groupes.

```bash
whoami ; id ; groups
sudo adduser alice                 # créer un utilisateur (interactif, propre à Debian/Ubuntu)
sudo useradd -m -s /bin/bash bob   # version bas niveau
sudo passwd bob                    # définir son mot de passe
sudo usermod -aG sudo alice        # ajouter alice au groupe sudo (-a est INDISPENSABLE, sinon ses autres groupes sont retirés)
sudo groupadd bioinfo
sudo usermod -aG bioinfo alice
sudo deluser --remove-home bob
sudo chage -l alice                # politique d'expiration du mot de passe
su - alice                         # devenir alice
sudo -i                            # shell root (à utiliser avec parcimonie)
sudo visudo                        # éditer /etc/sudoers en toute sécurité
last ; lastlog ; who ; w           # qui est connecté, qui s'est connecté
```

### sudo : le principe du moindre privilège
Travaillez toujours avec un compte normal, et préfixez par `sudo` uniquement ce qui l'exige. Pour donner un droit précis, ajoutez un fichier dans `/etc/sudoers.d/` :
```
# /etc/sudoers.d/alice-services  (à créer avec : sudo visudo -f /etc/sudoers.d/alice-services)
alice ALL=(root) /usr/bin/systemctl restart nginx
```

## 2. Permissions

```
-rwxr-x--- 1 alice bioinfo 4096 mars 3 10:00 script.sh
│└┬┘└┬┘└┬┘
│ │  │  └── autres (o)
│ │  └───── groupe (g)
│ └──────── propriétaire (u)
└────────── type : - fichier, d dossier, l lien
```
| Droit | Sur un fichier | Sur un dossier |
|-------|----------------|----------------|
| r (4) | lire | lister le contenu |
| w (2) | modifier | créer ou supprimer des fichiers dedans |
| x (1) | exécuter | y entrer (`cd`) |

```bash
chmod 755 script.sh        # rwxr-xr-x
chmod 640 secret.txt       # rw-r-----
chmod u+x script.sh        # ajouter l'exécution pour le propriétaire
chmod -R g+rw partage/
chown alice:bioinfo f      # changer le propriétaire et le groupe
chown -R alice: dossier/
umask                      # masque par défaut (souvent 0002 ou 0022)
```

### Permissions spéciales
| Bit | Effet | Exemple |
|-----|-------|---------|
| **SUID** (4000) | Le programme s'exécute avec les droits de son propriétaire | `/usr/bin/passwd` |
| **SGID** (2000) | Sur un dossier, les nouveaux fichiers héritent du groupe | dossier de projet partagé |
| **Sticky** (1000) | On ne peut supprimer que ses propres fichiers | `/tmp` (`drwxrwxrwt`) |

```bash
sudo mkdir /data/projet && sudo chown :bioinfo /data/projet
sudo chmod 2775 /data/projet          # dossier partagé idéal pour une équipe
find / -perm -4000 -type f 2>/dev/null   # lister les binaires SUID (vérification de sécurité !)
```

### ACL (droits fins)
```bash
sudo apt install acl
setfacl -m u:bob:rx fichier
setfacl -d -m g:bioinfo:rwx dossier/   # droits par défaut pour les nouveaux fichiers
getfacl fichier
```

## 3. Processus

```bash
ps aux                     # tous les processus
ps -ef --forest            # sous forme d'arbre
pgrep -a spades            # trouver un processus par son nom
top    /   htop            # moniteur interactif (htop est plus lisible)
btop                       # encore plus visuel (sudo apt install btop)
kill PID                   # demander poliment l'arrêt (SIGTERM, 15)
kill -9 PID                # forcer l'arrêt (SIGKILL) : en dernier recours
pkill -f "python train.py"
killall firefox
nice -n 10 commande        # lancer avec une priorité plus basse
renice +5 -p PID
time commande              # mesurer le temps d'exécution
/usr/bin/time -v commande  # temps + mémoire maximale (très utile en bioinfo !)
```

### Avant-plan, arrière-plan, sessions persistantes
```bash
commande &          # lancer en arrière-plan
jobs ; fg %1 ; bg %1
Ctrl+Z              # suspendre la commande au premier plan
nohup ./long.sh > long.log 2>&1 &    # survit à la fermeture du terminal
```
**tmux** est indispensable pour les longues analyses sur un serveur :
```bash
sudo apt install tmux
tmux new -s assemblage     # nouvelle session
# Ctrl+B puis D  → se détacher (l'analyse continue)
tmux ls                    # lister les sessions
tmux attach -t assemblage  # se rattacher
# Ctrl+B "  ou  Ctrl+B %   → découper la fenêtre ; Ctrl+B flèche → changer de panneau
```

### Le système de fichiers /proc
```bash
cat /proc/cpuinfo ; cat /proc/meminfo
ls /proc/PID/              # tout sur un processus : cmdline, environ, fd/, status
cat /proc/loadavg
```

## 4. Paquets (apt)

```bash
sudo apt update                    # rafraîchir la liste des paquets
sudo apt upgrade                   # mettre à jour
sudo apt full-upgrade              # mise à jour, y compris quand des dépendances changent
sudo apt install paquet
sudo apt remove paquet ; sudo apt purge paquet   # purge supprime aussi la configuration
sudo apt autoremove                # supprimer les dépendances devenues inutiles
apt search samtools
apt show samtools
apt list --installed | grep python
dpkg -l | grep ssh
dpkg -L coreutils                  # quels fichiers ce paquet a-t-il installés ?
dpkg -S /usr/bin/ls                # à quel paquet appartient ce fichier ?
sudo dpkg -i fichier.deb ; sudo apt -f install
```
Autres sources de logiciels : `snap`, `flatpak`, un PPA (`sudo add-apt-repository ppa:...`, à n'utiliser que pour des sources de confiance), ou la compilation depuis les sources :
```bash
./configure --prefix=$HOME/.local && make -j$(nproc) && make install
```

> En bioinformatique, **n'installez pas vos outils avec apt** : utilisez conda/mamba (module 07), qui gère des versions précises et des environnements séparés.

## 5. systemd : services et démarrage

```bash
systemctl status ssh
sudo systemctl start|stop|restart|reload nginx
sudo systemctl enable --now nginx      # démarrer maintenant ET à chaque démarrage
sudo systemctl disable nginx
systemctl list-units --type=service --state=running
systemctl --failed
systemctl list-timers
sudo systemctl daemon-reload           # après avoir modifié un fichier d'unité
systemd-analyze blame                  # qu'est-ce qui ralentit le démarrage ?
```

### Créer votre propre service
`/etc/systemd/system/monapp.service` :
```ini
[Unit]
Description=Mon application
After=network.target

[Service]
Type=simple
User=alice
WorkingDirectory=/home/alice/app
ExecStart=/home/alice/app/run.sh
Restart=on-failure
# Durcissement (voir module 06)
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=/home/alice/app/data
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```
Puis : `sudo systemctl daemon-reload && sudo systemctl enable --now monapp`

## 6. Journaux (logs)

```bash
journalctl -xe                       # dernières entrées, avec des explications
journalctl -u ssh --since "1 hour ago"
journalctl -f                        # suivre en temps réel
journalctl -p err -b                 # erreurs depuis le dernier démarrage
journalctl --disk-usage ; sudo journalctl --vacuum-time=2weeks
ls /var/log/                         # auth.log, syslog, kern.log, apt/, dpkg.log
sudo tail -f /var/log/auth.log       # connexions et sudo
dmesg -T | tail                      # messages du noyau (matériel, disques, OOM killer)
```
La rotation des journaux est gérée par **logrotate** (`/etc/logrotate.d/`).

## 7. Démarrage du système et noyau

- Séquence de démarrage : firmware (UEFI) → GRUB → noyau + initramfs → systemd (PID 1) → *targets*.
- `systemctl get-default` (graphical.target ou multi-user.target).
- Modules du noyau : `lsmod`, `modprobe`, `modinfo`.
- Paramètres du noyau : `sysctl -a`, configurés de façon permanente dans `/etc/sysctl.d/*.conf`.
- En cas de panne au démarrage : dans le menu GRUB, choisissez « Advanced options » → *recovery mode*.

## 8. Surveiller les ressources

```bash
vmstat 1 ; iostat -xz 1 (sysstat) ; iotop ; free -h
sar -u 1 5                 # historique du CPU (paquet sysstat)
lsof -i :22                # quel processus utilise le port 22 ?
lsof +D /data              # quels fichiers sont ouverts dans /data ?
ulimit -a                  # limites par processus (fichiers ouverts…)
```
Le **OOM killer** (*Out Of Memory*) tue des processus quand la mémoire est pleine. Voyez-le avec `dmesg -T | grep -i oom`. C'est un problème très fréquent avec les assembleurs de génomes.

## Exercices du module 03

1. Créez le groupe `labo`, les utilisateurs `ana` et `ben` dans ce groupe, et un dossier `/srv/labo` où chacun peut créer des fichiers que l'autre peut modifier (SGID + umask, ou ACL).
2. Lancez `sleep 1000` en arrière-plan, retrouvez son PID de trois façons différentes, puis arrêtez-le proprement.
3. Écrivez un service systemd qui exécute un script ajoutant la date dans `/tmp/heartbeat.log` toutes les 60 secondes (boucle `while`), avec `Restart=always`. Vérifiez-le avec `journalctl -u`.
4. Listez les 10 processus qui consomment le plus de mémoire (`ps aux --sort=-%mem | head -11`).
5. Trouvez tous les binaires SUID du système et identifiez à quel paquet appartient chacun (`dpkg -S`).
6. Lancez une session tmux, démarrez `htop` dedans, détachez-vous, déconnectez-vous puis rattachez-vous.
