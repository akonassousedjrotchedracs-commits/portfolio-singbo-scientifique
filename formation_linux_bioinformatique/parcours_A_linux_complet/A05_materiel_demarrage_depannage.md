# A05 — Matériel, démarrage et dépannage

## 1. Connaître son matériel

```bash
sudo lshw -short                 # résumé de tout le matériel
inxi -Fxz                        # résumé lisible (sudo apt install inxi)
lscpu ; nproc
lspci -k                         # cartes PCI et pilote utilisé (« Kernel driver in use »)
lsusb ; lsusb -t
lsblk -o NAME,SIZE,TYPE,MODEL,TRAN
sudo dmidecode -t memory         # barrettes de RAM (type, vitesse, emplacements)
sudo dmidecode -t system         # fabricant, modèle, numéro de série
sensors                          # températures (sudo apt install lm-sensors ; sudo sensors-detect)
sudo smartctl -a /dev/sda        # santé du disque
sudo nvme smart-log /dev/nvme0   # santé d'un SSD NVMe (paquet nvme-cli)
nvidia-smi                       # carte graphique NVIDIA
upower -i $(upower -e | grep BAT)   # état de la batterie
```

## 2. udev : réagir à l'arrivée d'un périphérique

```bash
udevadm monitor --property       # branchez une clé USB et observez les événements
udevadm info -a -n /dev/sdb | less
```
Exemple de règle `/etc/udev/rules.d/99-cle-sauvegarde.rules` : donner un nom fixe à **votre** clé de sauvegarde.
```
SUBSYSTEM=="block", ATTRS{idVendor}=="0781", ATTRS{idProduct}=="5581", SYMLINK+="cle_backup"
```
Puis rechargez les règles : `sudo udevadm control --reload && sudo udevadm trigger`

## 3. Gestion de l'énergie (portable)

```bash
sudo apt install tlp && sudo systemctl enable --now tlp   # optimise automatiquement l'autonomie
sudo powertop                                             # ce qui consomme
systemctl suspend ; systemctl hibernate
```

## 4. Le démarrage, étape par étape

```
UEFI (firmware) → shim (Secure Boot) → GRUB → noyau + initramfs → systemd (PID 1) → cible (graphical / multi-user)
```
- **UEFI** : lit la partition EFI (`/boot/efi`). Voir les entrées de démarrage avec `efibootmgr -v`.
- **Secure Boot** : `mokutil --sb-state`. Les modules non signés (NVIDIA, VirtualBox) demandent d'enregistrer une clé (MOK).
- **GRUB** : configuré par `/etc/default/grub`, puis appliqué avec `sudo update-grub`.
  ```
  GRUB_TIMEOUT=5
  GRUB_TIMEOUT_STYLE=menu
  GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"
  ```
- **initramfs** : un mini-système en RAM qui charge les pilotes nécessaires pour monter `/` (par exemple déverrouiller LUKS ou activer LVM). Il se régénère avec `sudo update-initramfs -u -k all`.
- **systemd** : démarre les unités jusqu'à la cible.
  ```bash
  systemctl get-default ; sudo systemctl set-default multi-user.target   # démarrer sans interface graphique
  systemd-analyze ; systemd-analyze blame ; systemd-analyze critical-chain
  journalctl -b -1 -p err        # erreurs du démarrage PRÉCÉDENT
  journalctl --list-boots
  ```
- Paramètres du noyau utiles, à ajouter dans GRUB (touche `e` dans le menu) :
  - `systemd.unit=rescue.target` (mode secours, avec le mot de passe root),
  - `systemd.unit=emergency.target` (encore plus minimal),
  - `nomodeset` (problèmes d'affichage),
  - `single`.

## 5. La méthode de dépannage (à appliquer à TOUT problème)

1. **Décrire** précisément le symptôme : qu'est-ce qui ne marche pas, depuis quand, qu'est-ce qui a changé ?
2. **Reproduire** le problème.
3. **Lire les messages et les journaux** : le message d'erreur exact, `journalctl -xe`, `journalctl -u service`, `dmesg -T`, `/var/log/`.
4. **Formuler une hypothèse** à la fois et la **tester**.
5. **Changer une seule chose à la fois**, en sauvegardant avant (`cp f{,.bak}`).
6. **Vérifier** que c'est réparé et qu'on n'a rien cassé d'autre.
7. **Documenter** : cause, solution, comment éviter que ça se reproduise.

Les questions de diagnostic rapide :
- Le disque est-il plein (`df -h`, `df -i`) ?
- La mémoire est-elle saturée (`free -h`, `dmesg | grep -i oom`) ?
- Le service tourne-t-il (`systemctl status`) ?
- Écoute-t-il (`ss -tulpn`) ?
- Le pare-feu bloque-t-il (`ufw status`) ?
- Les droits sont-ils corrects (`ls -l`, `namei -l /chemin/complet`) ?
- Le DNS répond-il (`dig`) ?
- L'heure est-elle juste (`timedatectl`) ? Une horloge fausse casse le TLS.

## 6. Recettes de dépannage

### Mot de passe oublié (accès physique)
1. Au menu GRUB (maintenez `Shift` ou appuyez sur `Échap` au démarrage), sélectionnez Ubuntu puis appuyez sur **`e`**.
2. Sur la ligne qui commence par `linux`, ajoutez à la fin : `init=/bin/bash`, puis appuyez sur **Ctrl+X**.
3. Tapez :
   ```bash
   mount -o remount,rw /
   passwd alice
   sync ; exec /sbin/init        # ou redémarrage forcé : reboot -f
   ```
> C'est pour cela que **le chiffrement du disque** est indispensable : sans lui, toute personne qui a un accès physique à la machine fait de même.

### Réparer GRUB ou un système qui ne démarre plus (depuis une clé live)
```bash
# Démarrez sur la clé Ubuntu (« Try Ubuntu »), ouvrez un terminal
lsblk -f                                  # repérez / (ex. nvme0n1p2) et EFI (ex. nvme0n1p1)
sudo mount /dev/nvme0n1p2 /mnt
sudo mount /dev/nvme0n1p1 /mnt/boot/efi
for d in dev proc sys run; do sudo mount --bind /$d /mnt/$d; done
sudo chroot /mnt                          # vous êtes « dans » le système installé
grub-install && update-grub               # réparer GRUB
apt install --reinstall linux-image-generic   # réinstaller le noyau si besoin
exit ; sudo reboot
```
Avec LUKS, ouvrez d'abord le volume (`sudo cryptsetup open /dev/nvme0n1p3 crypt`, puis `sudo vgchange -ay`), puis montez `/dev/mapper/ubuntu--vg-ubuntu--lv`.

### fstab cassé (le démarrage s'arrête en mode « emergency »)
```bash
mount -o remount,rw /
nano /etc/fstab          # commentez la ligne fautive avec #
mount -a && systemctl default
```

### Disque plein
```bash
df -h ; sudo du -xh --max-depth=1 / | sort -h
sudo journalctl --vacuum-size=200M
sudo apt clean ; sudo apt autoremove --purge
snap list --all | awk '/désactivé|disabled/{print $1, $3}' | while read n r; do sudo snap remove "$n" --revision="$r"; done
docker system prune -a          # si Docker est installé
sudo lsof +L1                   # fichiers supprimés mais encore ouverts : redémarrez le processus concerné
```

### Paquets cassés (apt bloqué)
```bash
sudo dpkg --configure -a
sudo apt -f install
sudo apt update --fix-missing
sudo rm /var/lib/dpkg/lock-frontend   # UNIQUEMENT si aucun apt/dpkg ne tourne (vérifiez : ps aux | grep -E 'apt|dpkg')
```

### L'interface graphique ne démarre plus
`Ctrl+Alt+F3` → connexion → `journalctl -b -p err` → `df -h` → `sudo apt full-upgrade` → `sudo ubuntu-drivers install` (pilote graphique), ou `sudo apt purge 'nvidia-*'` pour revenir au pilote libre → `sudo systemctl restart gdm3`.

### Le réseau ne fonctionne plus
```bash
ip a                         # l'interface a-t-elle une adresse IP ?
ip r                         # y a-t-il une route par défaut ?
ping -c2 <passerelle> ; ping -c2 1.1.1.1 ; ping -c2 ubuntu.com   # trouver la couche en panne
resolvectl status ; sudo systemctl restart systemd-resolved NetworkManager
```

### Machine très lente ou charge élevée
Voir le module A11 (analyse en 60 secondes). Le plus souvent, la cause est l'une de celles-ci : processus en boucle (`top`), swap saturé (`vmstat 1`, colonnes si/so), disque saturé (`iostat -xz 1`, `%util`), ou nombreux processus en état D (`ps -eo stat,cmd | grep ^D`).

## 7. Restaurer en dernier recours

- Instantané Timeshift ou Btrfs, sauvegarde restic.
- Réinstaller Ubuntu en **gardant `/home`** si c'est une partition séparée (choisissez « Autre chose » dans l'installateur et ne formatez pas `/home`).

## Exercices A05 (dans une VM avec un instantané !)

1. Faites un inventaire complet du matériel (CPU, RAM, disques, réseau, pilotes) dans un fichier texte.
2. Démarrez en `rescue.target` depuis GRUB, puis revenez au mode normal.
3. « Oubliez » le mot de passe d'un utilisateur et récupérez l'accès.
4. Cassez GRUB (`sudo rm /boot/grub/grub.cfg`), puis réparez-le depuis une ISO live en chroot.
5. Ajoutez une ligne erronée dans `/etc/fstab`, redémarrez et réparez en mode emergency.
6. Remplissez le disque (`fallocate -l 50G gros`) et appliquez la recette « disque plein ».
7. Mesurez le temps de démarrage avec `systemd-analyze`, désactivez un service inutile et mesurez de nouveau.
