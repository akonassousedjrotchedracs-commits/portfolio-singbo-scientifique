# A04 — Processus, mémoire et noyau

## 1. Programme et processus

- Un **programme** est un fichier exécutable sur le disque. Un **processus** est un programme *en cours d'exécution*. Il a un PID, un parent (PPID), un utilisateur, de la mémoire et des fichiers ouverts.
- Création d'un processus : le parent fait un **fork()** (il se copie lui-même), puis l'enfant fait un **exec()** (il se remplace par le nouveau programme).
- Le premier processus est **systemd**, avec le PID 1 : tous les autres en descendent (`pstree -p`).

```bash
echo $$ ; echo $PPID
ps -o pid,ppid,user,stat,ni,%cpu,%mem,etime,cmd -p $$
pstree -p | less
ps -eo pid,ppid,stat,cmd --sort=-%cpu | head
```

### États d'un processus (colonne STAT)
| État | Signification |
|------|---------------|
| R | en cours d'exécution ou prêt à s'exécuter |
| S | endormi (en attente d'un événement), c'est le cas le plus fréquent |
| D | sommeil **non interruptible** (en attente d'entrées-sorties : disque, NFS). Ne peut pas être tué |
| T | arrêté (Ctrl+Z, ou SIGSTOP) |
| Z | **zombie** : terminé, mais son parent n'a pas encore lu son code de retour |

Un **zombie** ne consomme rien, mais il signale un parent défaillant : on tue ou on corrige le parent. Un **orphelin**, dont le parent est mort, est adopté par systemd.

## 2. Les signaux

| N° | Nom | Rôle | Peut être intercepté |
|----|-----|------|----------------------|
| 1 | SIGHUP | Terminal fermé ; souvent « recharger la configuration » | oui |
| 2 | SIGINT | Ctrl+C | oui |
| 3 | SIGQUIT | Ctrl+\ (avec vidage mémoire, *core dump*) | oui |
| 9 | SIGKILL | Arrêt immédiat, imposé par le noyau | **non** |
| 15 | SIGTERM | Demande d'arrêt propre (le signal par défaut de `kill`) | oui |
| 18 | SIGCONT | Reprendre | — |
| 19 | SIGSTOP | Suspendre | **non** |
| 20 | SIGTSTP | Ctrl+Z | oui |
| 10/12 | SIGUSR1/2 | Usage libre pour les applications | oui |

```bash
kill -l                         # liste des signaux
kill -HUP $(pidof nginx)        # recharger nginx (ou : systemctl reload nginx)
kill -STOP 1234 ; kill -CONT 1234
trap 'echo "Ctrl+C reçu"; exit' INT ; sleep 100     # intercepter un signal dans un script
```
Bonne pratique : envoyez d'abord **TERM**, attendez, puis **KILL** seulement si nécessaire. KILL empêche le programme de faire son nettoyage.

## 3. Priorités CPU et disque

```bash
nice -n 19 tar czf sauvegarde.tgz /home       # priorité minimale (de -20, la plus haute, à 19)
sudo renice -n -5 -p 1234
ionice -c 3 rsync -a src/ dst/                 # entrées-sorties seulement quand le disque est libre
chrt -p 1234                                   # politique d'ordonnancement (temps réel…)
taskset -c 0,1 programme                       # fixer un processus sur les cœurs 0 et 1
```

## 4. La mémoire

```bash
free -h
```
```
               total   used   free   shared  buff/cache   available
Mem:            15Gi   4.1Gi  1.2Gi  300Mi    10Gi         11Gi
```
- **buff/cache** : le noyau utilise la RAM libre comme cache disque. C'est normal et elle est libérable.
- **available** : la mémoire réellement disponible pour de nouveaux programmes. **C'est la colonne à regarder.**
- « Linux mange ma RAM » est une idée fausse : une RAM inutilisée est une RAM gaspillée.

Quelques notions :
- **Mémoire virtuelle** (VSZ) : ce que le processus a réservé. **RSS** : ce qu'il occupe réellement en RAM.
- **Swap** : de l'espace disque utilisé quand la RAM manque. `vm.swappiness` (60 par défaut) règle la tendance à l'utiliser.
- **OOM killer** : quand toute la mémoire est épuisée, le noyau tue le processus qui a le plus gros score.
  ```bash
  dmesg -T | grep -i -E 'killed process|out of memory'
  cat /proc/1234/oom_score ; echo -500 | sudo tee /proc/1234/oom_score_adj   # protéger un processus
  ```
- Outils : `ps aux --sort=-rss | head`, `pmap -x PID`, `smem -tk` (paquet smem), `cat /proc/meminfo`, `vmstat 1`.

```bash
sync; echo 3 | sudo tee /proc/sys/vm/drop_caches    # vider le cache (pour un test seulement ; inutile en temps normal)
```

## 5. Les descripteurs de fichiers

Chaque processus a une table de fichiers ouverts : 0 (stdin), 1 (stdout), 2 (stderr), puis 3, 4…
```bash
ls -l /proc/$$/fd
lsof -p 1234                # fichiers ouverts par un processus
lsof /var/log/syslog        # qui a ouvert ce fichier ?
lsof -i :443                # qui utilise le port 443 ?
ulimit -n                   # nombre maximum de fichiers ouverts (souvent 1024)
```
Pour relever cette limite de façon permanente : utilisez `/etc/security/limits.d/` ou `LimitNOFILE=` dans un service systemd.

## 6. Observer ce que fait un programme

```bash
strace -f -e trace=openat,read,write ls            # appels système
strace -c ls                                       # statistiques par appel système
strace -p 1234                                     # s'attacher à un processus bloqué : sur quoi attend-il ?
ltrace ls                                          # appels aux bibliothèques
sudo perf top                                      # profilage CPU de tout le système (paquet linux-tools-$(uname -r))
sudo perf record -g programme && sudo perf report
gdb -p 1234                                        # débogueur (voir A09)
```
Quand un programme « ne fait rien » ou plante sans message, `strace` révèle très souvent la cause : un fichier introuvable (`ENOENT`) ou un droit manquant (`EACCES`).

## 7. Communication entre processus

| Moyen | Exemple |
|-------|---------|
| pipe anonyme | `ls \| wc -l` |
| tube nommé (FIFO) | `mkfifo t ; cat t & echo hi > t` |
| socket Unix ou réseau | `ss -x`, `ss -t` |
| mémoire partagée | `ls /dev/shm`, `ipcs` |
| signaux | `kill` |
| D-Bus (bureau et systemd) | `busctl list` |

## 8. Le noyau

Le noyau gère le CPU (ordonnanceur), la mémoire, les périphériques (pilotes), les systèmes de fichiers, le réseau et la sécurité. Les programmes lui parlent par des **appels système** (`open`, `read`, `fork`…).

```bash
uname -r                           # par ex. 6.8.0-xx-generic
ls /boot ; dpkg -l 'linux-image*' | grep ^ii
sudo apt install linux-generic-hwe-24.04   # noyau HWE, plus récent, pour le matériel récent
```

### Modules du noyau (pilotes chargeables)
```bash
lsmod | head
modinfo e1000e
sudo modprobe vfat ; sudo modprobe -r vfat
echo "blacklist nouveau" | sudo tee /etc/modprobe.d/blacklist-nouveau.conf && sudo update-initramfs -u
```
**DKMS** recompile automatiquement les modules externes (NVIDIA, VirtualBox) à chaque nouveau noyau : `dkms status`.

### Paramètres du noyau à chaud
```bash
sysctl -a | grep -i forward
sudo sysctl -w net.ipv4.ip_forward=1                    # temporaire
echo 'vm.swappiness=10' | sudo tee /etc/sysctl.d/90-perso.conf && sudo sysctl --system   # permanent
```

## 9. cgroups : limiter les ressources

Les cgroups (v2) regroupent des processus et limitent leur CPU, leur mémoire et leurs entrées-sorties. systemd les utilise pour **chaque** service.
```bash
systemd-cgls                         # arbre des cgroups
systemd-cgtop                        # consommation par groupe
sudo systemd-run --scope -p MemoryMax=500M -p CPUQuota=50% stress-ng --vm 1 --vm-bytes 1G
sudo systemctl set-property nginx.service MemoryMax=1G CPUQuota=200%
cat /sys/fs/cgroup/system.slice/nginx.service/memory.current
```

## 10. Namespaces : la base des conteneurs

Les namespaces isolent ce qu'un processus « voit » : les PID, le réseau, les montages, le nom de la machine, les utilisateurs, la communication entre processus.
```bash
lsns
sudo unshare --pid --fork --mount-proc bash     # nouveau namespace PID
ps aux                                           # → seulement bash et ps, avec bash en PID 1 !
exit
sudo unshare --uts bash -c 'hostname conteneur; hostname'   # le nom de la machine change uniquement à l'intérieur
```
**Un conteneur Docker = des namespaces + des cgroups + un système de fichiers en couches.** Il n'y a aucune magie.

## 11. Capacités : découper les pouvoirs de root

Au lieu de donner tous les droits de root, on accorde une capacité précise :
```bash
getcap -r /usr/bin 2>/dev/null
sudo setcap 'cap_net_bind_service=+ep' ./monserveur   # autoriser l'écoute sur le port 80 sans être root
capsh --print
```
Les plus importantes : `CAP_NET_BIND_SERVICE`, `CAP_NET_ADMIN`, `CAP_SYS_ADMIN` (presque équivalente à root), `CAP_DAC_OVERRIDE`.

## Exercices A04

1. Créez un processus zombie (un petit script Python dont le parent dort sans appeler `wait`) et observez l'état `Z`.
2. Écrivez un script qui intercepte SIGTERM et SIGINT pour se terminer proprement, et testez-le avec `kill`.
3. Lancez `stress-ng --vm 1 --vm-bytes 90%` dans une VM et observez l'OOM killer dans `dmesg`.
4. Limitez `stress-ng --cpu 4` à 50 % d'un cœur avec `systemd-run` et vérifiez dans `htop`.
5. Avec `strace`, trouvez quels fichiers de configuration lit `ssh` au démarrage.
6. Créez un namespace PID et réseau avec `unshare` et montrez qu'il ne voit pas les autres processus ni le réseau.
7. Mettez le module `pcspkr` sur liste noire, puis vérifiez avec `lsmod` après un redémarrage.
