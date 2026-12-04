# Module 04 — Réseau, SSH, transferts, disques, stockage, sauvegardes

## 1. Les notions réseau indispensables

- **Adresse IP** : IPv4 (`192.168.1.10/24`) ou IPv6. Le `/24` est le masque : les 24 premiers bits désignent le réseau.
- **Passerelle** : le routeur par lequel on sort du réseau local. **DNS** : traduit un nom en adresse IP.
- **Port** : identifie un service. Exemples : 22 SSH, 80 HTTP, 443 HTTPS, 53 DNS, 3306 MySQL, 5432 PostgreSQL.
- **TCP** (fiable, avec connexion) et **UDP** (rapide, sans connexion).
- **Modèle OSI/TCP-IP** : liaison (Ethernet, MAC) → réseau (IP) → transport (TCP/UDP) → application (HTTP, SSH).

```bash
ip a                        # interfaces et adresses (remplace ifconfig)
ip r                        # table de routage (passerelle par défaut)
ip link set eth0 up
ping -c 4 8.8.8.8           # le réseau répond-il ?
ping -c 4 google.com        # le DNS fonctionne-t-il ?
traceroute / tracepath ubuntu.com
dig ubuntu.com ; dig +short MX gmail.com ; host ubuntu.com
resolvectl status           # serveurs DNS utilisés
ss -tulpn                   # ports en écoute et processus associés (remplace netstat)
ss -tan state established
curl -I https://ubuntu.com  # en-têtes HTTP
curl -O URL ; wget -c URL   # télécharger (-c pour reprendre un téléchargement interrompu)
nc -zv hote 22              # tester si un port est ouvert
sudo tcpdump -i any port 53 -n   # capturer le trafic (ou Wireshark en interface graphique)
nmcli device status         # NetworkManager (version bureau)
```

### Configuration réseau sur un serveur Ubuntu : Netplan
`/etc/netplan/01-net.yaml` :
```yaml
network:
  version: 2
  ethernets:
    eth0:
      addresses: [192.168.1.50/24]
      routes:
        - to: default
          via: 192.168.1.1
      nameservers:
        addresses: [1.1.1.1, 9.9.9.9]
```
`sudo netplan try` (revient automatiquement en arrière si vous perdez la connexion), puis `sudo netplan apply`.

Fichiers utiles : `/etc/hosts` (résolution locale), `/etc/hostname`.

## 2. SSH : travailler sur un serveur distant

```bash
ssh utilisateur@serveur
ssh -p 2222 user@serveur          # port non standard
ssh user@serveur 'df -h'          # lancer une seule commande
```

### Authentification par clé (indispensable)
```bash
ssh-keygen -t ed25519 -C "votre_nom@labo"     # protégez la clé par une PHRASE DE PASSE
ssh-copy-id user@serveur                      # copier la clé publique sur le serveur
ssh-add ~/.ssh/id_ed25519                     # agent : saisir la phrase de passe une seule fois
```
- La clé **privée** (`id_ed25519`) ne doit **jamais** quitter votre machine (`chmod 600`).
- La clé **publique** (`.pub`) peut être distribuée. Côté serveur, elle va dans `~/.ssh/authorized_keys`.

### Le fichier ~/.ssh/config : la vraie productivité
```
Host cluster
    HostName login.cluster.univ.fr
    User akona
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60

Host noeud
    HostName 10.0.0.5
    User akona
    ProxyJump cluster          # passer par un serveur rebond (bastion)
```
Ensuite, il suffit de taper `ssh cluster` ou `ssh noeud`.

### Tunnels
```bash
ssh -L 8888:localhost:8888 cluster   # ouvrir le Jupyter distant dans votre navigateur local (http://localhost:8888)
ssh -R 9000:localhost:3000 serveur   # tunnel inverse
ssh -D 1080 serveur                  # proxy SOCKS
```

## 3. Transférer des fichiers

```bash
scp fichier.txt cluster:~/data/
scp -r cluster:~/results ./
rsync -avhP data/ cluster:~/data/          # LA commande de référence : incrémentale, reprend après coupure
rsync -avhP --delete src/ dst/             # copie miroir (⚠️ supprime dans dst ce qui n'est plus dans src)
rsync -avhn ...                            # -n = simulation à blanc : testez TOUJOURS avant un --delete
sftp cluster
md5sum fichier ; sha256sum -c checksums.txt  # vérifier l'intégrité après un transfert
```
> La barre oblique finale compte avec rsync : `src/` copie le *contenu* de src, `src` copie le dossier lui-même.

Pour les très gros volumes (données de séquençage) : `aria2c` (téléchargement en plusieurs connexions), Aspera, Globus, ou les outils propres à chaque base de données (module 08).

## 4. Disques, partitions et systèmes de fichiers

```bash
lsblk -f                     # disques, partitions et systèmes de fichiers
sudo fdisk -l
sudo blkid                   # UUID de chaque partition
df -hT
```
Ajouter un nouveau disque (par exemple `/dev/sdb`) :
```bash
sudo parted /dev/sdb mklabel gpt
sudo parted -a optimal /dev/sdb mkpart primary ext4 0% 100%
sudo mkfs.ext4 /dev/sdb1                 # ou mkfs.xfs
sudo mkdir /data
sudo mount /dev/sdb1 /data
# Montage permanent : ajoutez une ligne dans /etc/fstab (utilisez l'UUID, pas /dev/sdb1)
echo 'UUID=xxxx-xxxx  /data  ext4  defaults,noatime  0 2' | sudo tee -a /etc/fstab
sudo mount -a                            # tester le fstab AVANT de redémarrer
```
Les systèmes de fichiers : **ext4** (standard), **XFS** (gros fichiers, le choix par défaut sur RHEL), **Btrfs**/**ZFS** (instantanés, sommes de contrôle).

### LVM : des volumes flexibles
```bash
sudo pvcreate /dev/sdb /dev/sdc
sudo vgcreate vg_data /dev/sdb /dev/sdc
sudo lvcreate -L 500G -n lv_seq vg_data
sudo mkfs.xfs /dev/vg_data/lv_seq
sudo lvextend -r -L +200G /dev/vg_data/lv_seq   # agrandir à chaud (-r redimensionne aussi le système de fichiers)
sudo lvcreate -s -L 20G -n snap /dev/vg_data/lv_seq   # instantané
pvs ; vgs ; lvs
```

### RAID logiciel, swap, santé des disques
```bash
sudo mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/sdb /dev/sdc   # RAID 1 (miroir)
cat /proc/mdstat
sudo fallocate -l 8G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
sudo smartctl -a /dev/sda      # santé du disque (paquet smartmontools)
```

### Chiffrement d'un disque de données (LUKS)
```bash
sudo cryptsetup luksFormat /dev/sdb1
sudo cryptsetup open /dev/sdb1 donnees
sudo mkfs.ext4 /dev/mapper/donnees && sudo mount /dev/mapper/donnees /data
```
> Les données de patients (génomes humains, données cliniques) **doivent** être chiffrées et à accès restreint (RGPD).

## 5. Sauvegardes : la règle 3-2-1

**3** copies, sur **2** supports différents, dont **1** hors site. Une sauvegarde n'existe vraiment que si vous avez **testé la restauration**.

```bash
# Sauvegarde incrémentale avec des liens durs (style Time Machine)
rsync -a --delete --link-dest=/backup/latest /home/ /backup/$(date +%F)/
ln -sfn /backup/$(date +%F) /backup/latest
```
Outils modernes recommandés : **restic** ou **borg** (dédupliqués, chiffrés, avec instantanés).
```bash
sudo apt install restic
restic init --repo /mnt/backup/restic
restic -r /mnt/backup/restic backup ~/bioinfo --exclude="*.tmp"
restic -r /mnt/backup/restic snapshots
restic -r /mnt/backup/restic restore latest --target /tmp/restore
restic -r /mnt/backup/restic forget --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune
```
En bioinfo : sauvegardez **les données brutes (FASTQ), les scripts et les fichiers d'environnement**. Les résultats intermédiaires se régénèrent.

## Exercices du module 04

1. Générez une clé ed25519 et configurez la connexion par clé vers une seconde machine (VM ou WSL avec `openssh-server`). Créez un alias dans `~/.ssh/config`.
2. Listez les ports en écoute sur votre machine et identifiez chaque service.
3. Synchronisez un dossier de 1 Go avec `rsync -P`, interrompez le transfert (Ctrl+C), relancez-le et constatez la reprise.
4. Dans une VM, ajoutez un disque virtuel, créez un LV de 2 Go, formatez-le et montez-le de façon permanente par UUID.
5. Mettez en place une sauvegarde restic de `~/bioinfo`, supprimez un fichier, puis restaurez-le.
6. Ouvrez un Jupyter (`python3 -m http.server 8000` suffit pour tester) sur la machine distante et accédez-y par un tunnel `ssh -L`.
