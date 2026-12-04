# A03 — Fichiers et systèmes de fichiers en profondeur

## 1. Les 7 types de fichiers

`ls -l` affiche le type en premier caractère :

| Caractère | Type | Exemple |
|-----------|------|---------|
| `-` | fichier ordinaire | `/etc/hosts` |
| `d` | dossier | `/etc` |
| `l` | lien symbolique | `/bin -> usr/bin` |
| `c` | périphérique caractère | `/dev/tty`, `/dev/null` |
| `b` | périphérique bloc | `/dev/sda` |
| `p` | tube nommé (FIFO) | `mkfifo tube` |
| `s` | socket | `/run/systemd/notify` |

## 2. inodes : ce qu'est vraiment un fichier

Un **inode** contient les métadonnées d'un fichier : type, droits, propriétaire, taille, dates, emplacement des blocs de données. **Le nom du fichier ne se trouve pas dans l'inode**, il est stocké dans le dossier, qui associe des noms à des numéros d'inode.

```bash
ls -i fichier ; stat fichier
df -i                         # inodes libres (on peut en manquer alors qu'il reste de la place !)
```

### Liens durs et liens symboliques
```bash
echo "salut" > original
ln original dur              # lien dur : un deuxième nom pour le MÊME inode
ln -s original symbolique    # lien symbolique : un petit fichier qui contient un chemin
ls -li original dur symbolique
rm original
cat dur                      # ✅ fonctionne toujours (l'inode existe encore)
cat symbolique               # ❌ lien cassé
```
| | Lien dur | Lien symbolique |
|---|----------|-----------------|
| Peut traverser les systèmes de fichiers | non | oui |
| Peut pointer vers un dossier | non | oui |
| Survit à la suppression de l'original | oui | non |

`readlink -f lien` donne le chemin réel. `find -L . -type l` liste les liens cassés.

## 3. Les dates d'un fichier

- **mtime** : dernière modification du contenu,
- **ctime** : dernier changement de l'inode (droits, propriétaire…),
- **atime** : dernier accès (souvent en mode `relatime` pour limiter les écritures),
- **btime** : date de création (affichée par `stat` sur ext4).

```bash
stat -c '%y %n' *            # mtime
touch -d "2025-01-01 10:00" f
find . -newer reference.txt  # fichiers modifiés après le fichier de référence
```

## 4. Les droits : approfondissement

### Calcul du umask
Les droits de départ sont 666 pour un fichier et 777 pour un dossier, auxquels on **retire** les bits du umask. Avec `umask 027`, les fichiers sont créés en 640 et les dossiers en 750.

### Attributs étendus (chattr)
```bash
sudo chattr +i fichier       # immuable : même root ne peut plus le modifier ou le supprimer
sudo chattr +a journal.log   # ajout seulement (append-only)
lsattr fichier ; sudo chattr -i fichier
```
### ACL et capacités
Voir le module 03 (`setfacl`). Les capacités (`getcap`, `setcap`) sont traitées en A04.

## 5. Monter des systèmes de fichiers

```bash
findmnt                       # arbre de tous les montages
findmnt -T /home              # sur quel système de fichiers se trouve /home ?
mount | column -t
sudo mount -o ro /dev/sdb1 /mnt          # en lecture seule
sudo mount -o remount,rw /               # remonter en lecture-écriture
sudo mount --bind /data/web /var/www     # montage lié : rendre un dossier visible ailleurs
sudo mount -t tmpfs -o size=1G tmpfs /mnt/ram   # disque en mémoire vive
sudo mount -o loop ubuntu.iso /mnt/iso   # ouvrir une image ISO
sudo umount /mnt ; sudo umount -l /mnt   # démontage « paresseux » si la ressource est occupée
fuser -vm /mnt                           # qui utilise ce montage ?
```

### /etc/fstab : les 6 champs
```
# <périphérique>          <point>  <type>  <options>          <dump> <fsck>
UUID=1234-abcd            /data    ext4    defaults,noatime   0      2
/swapfile                 none     swap    sw                 0      0
//nas/partage             /mnt/nas cifs    credentials=/root/.smb,uid=1000,_netdev,nofail  0 0
```
- L'option `nofail` évite que le démarrage bloque si le disque est absent,
- `_netdev` indique un montage réseau,
- `x-systemd.automount` monte le disque à la demande, lors du premier accès.

Testez **toujours** avec `sudo mount -a` avant de redémarrer.

## 6. Les types de systèmes de fichiers

| Type | Points forts | Commandes utiles |
|------|--------------|------------------|
| **ext4** | Robuste, le standard sur Ubuntu | `mkfs.ext4`, `tune2fs -l`, `e2fsck -f`, `resize2fs` |
| **XFS** | Très performant sur de gros fichiers ; ne peut **pas** être réduit | `mkfs.xfs`, `xfs_repair`, `xfs_growfs` |
| **Btrfs** | Instantanés, compression, sommes de contrôle, sous-volumes | `btrfs subvolume`, `btrfs scrub` |
| **ZFS** | Intégrité maximale, RAID intégré, instantanés | `zpool`, `zfs` (`sudo apt install zfsutils-linux`) |
| vfat / exFAT / NTFS | Compatibilité avec Windows | `mkfs.vfat`, `mkfs.exfat`, `ntfs-3g` |
| tmpfs | En mémoire vive | `/tmp`, `/run` |

### Btrfs : instantanés en pratique
```bash
sudo mkfs.btrfs /dev/sdc && sudo mount /dev/sdc /mnt/b
sudo btrfs subvolume create /mnt/b/donnees
sudo btrfs subvolume snapshot -r /mnt/b/donnees /mnt/b/snap_$(date +%F)
sudo mount -o remount,compress=zstd /mnt/b
sudo btrfs filesystem usage /mnt/b ; sudo btrfs scrub start /mnt/b
```

## 7. Vérifier et réparer

```bash
sudo umount /dev/sdb1 && sudo e2fsck -f /dev/sdb1    # JAMAIS sur un système de fichiers monté
sudo xfs_repair /dev/sdc1
sudo tune2fs -l /dev/sda2 | grep -i -E 'mount count|state'
sudo e2label /dev/sdb1 DONNEES ; sudo blkid
```

## 8. Espace disque : savoir ce qui prend de la place

```bash
df -hT ; df -i
du -xh --max-depth=1 / 2>/dev/null | sort -h       # -x : rester sur le même système de fichiers
sudo apt install ncdu && sudo ncdu -x /            # explorateur interactif, très pratique
find / -xdev -type f -size +500M -exec ls -lh {} + 2>/dev/null
sudo lsof +L1                                      # fichiers supprimés mais encore ouverts (espace pas libéré !)
```
Les quotas par utilisateur se gèrent avec le paquet `quota` : `usrquota` dans fstab, `quotacheck`, `edquota`, `repquota`.

## 9. find en profondeur

```bash
find /var/log -type f -name "*.gz" -mtime +30 -delete
find /home -user alice -perm -o+w                     # fichiers d'alice modifiables par tout le monde
find . -type f -empty ; find . -type d -empty -delete
find . -maxdepth 2 -iname "*rapport*"
find . -type f -printf '%s\t%p\n' | sort -n | tail    # taille et chemin
find . -name "*.txt" -exec grep -l "urgent" {} +      # + : une seule commande pour beaucoup de fichiers
find . \( -name "*.tmp" -o -name "*.bak" \) -print
find /etc -newermt "2026-01-01" -type f
```

## 10. Compression : comparaison

| Outil | Vitesse | Taux de compression | Commande |
|-------|---------|---------------------|----------|
| gzip | rapide | moyen | `gzip -k f` ; `tar czf` |
| bzip2 | lent | bon | `tar cjf` |
| xz | très lent | très bon | `tar cJf` ; `xz -T0` (multi-cœur) |
| **zstd** | très rapide | très bon | `zstd -T0 f` ; `tar --zstd -cf a.tar.zst dir/` |
| zip / 7z | — | — | échanges avec Windows |

## 11. Images disque, clonage, effacement sécurisé

```bash
sudo dd if=/dev/sdb of=cle.img bs=4M status=progress     # ⚠️ if = source, of = destination. Une inversion efface tout.
sudo dd if=ubuntu.iso of=/dev/sdb bs=4M status=progress conv=fsync   # écrire une ISO sur une clé
sudo wipefs -a /dev/sdb                                   # effacer les signatures (table des partitions)
shred -u -n 3 secret.txt                                  # écraser puis supprimer (peu efficace sur SSD ; préférez le chiffrement)
sudo blkdiscard /dev/sdX                                  # effacer complètement un SSD
```

## 12. Les systèmes de fichiers virtuels

```bash
cat /proc/version /proc/uptime /proc/mounts
cat /proc/sys/vm/swappiness           # = sysctl vm.swappiness
ls /sys/class/net/                    # interfaces réseau
cat /sys/class/power_supply/BAT0/capacity 2>/dev/null   # niveau de la batterie
cat /sys/block/sda/queue/rotational   # 1 = disque dur, 0 = SSD
```

## Exercices A03

1. Créez un fichier, deux liens durs et un lien symbolique. Supprimez l'original et expliquez avec `ls -li` ce qui se passe.
2. Montrez qu'un disque peut être « plein » alors que `df -h` indique de la place : créez un petit système de fichiers dans un fichier (`dd` + `mkfs.ext4` + `mount -o loop`), puis épuisez ses inodes avec beaucoup de petits fichiers.
3. Ajoutez une entrée fstab avec `nofail`, cassez-la volontairement et réparez-la avec `mount -a`.
4. Rendez un fichier immuable avec `chattr +i`, essayez de le supprimer en root, puis retirez l'attribut.
5. Trouvez les 10 plus gros fichiers de votre système, puis tous les fichiers de `/var/log` de plus de 7 jours.
6. Créez un volume Btrfs, prenez un instantané, modifiez des fichiers et restaurez-les depuis l'instantané.
7. Supprimez un gros fichier encore ouvert (`tail -f gros &`), constatez que l'espace n'est pas libéré, trouvez le fichier avec `lsof +L1` et libérez l'espace.
