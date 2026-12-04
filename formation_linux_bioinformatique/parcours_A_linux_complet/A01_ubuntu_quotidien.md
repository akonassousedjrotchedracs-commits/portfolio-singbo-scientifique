# A01 — Ubuntu au quotidien : installer, configurer, utiliser le bureau

## 1. Choisir sa version

- **Ubuntu Desktop LTS** (24.04, puis 26.04 en avril 2026) : 5 ans de mises à jour, à choisir pour un usage sérieux.
- Les versions intermédiaires (24.10, 25.04…) ne sont maintenues que 9 mois.
- **Ubuntu Server** : pas d'interface graphique, conçu pour les serveurs.
- **Variantes officielles** : Kubuntu (bureau KDE), Xubuntu et Lubuntu (légères, pour les vieux PC), Ubuntu MATE, Ubuntu Studio (multimédia).
- Connaître sa version : `lsb_release -a`, `cat /etc/os-release`, `uname -r` (version du noyau).

## 2. Installation en détail

1. Téléchargez l'ISO, vérifiez-la (`sha256sum`) et créez une clé USB (balenaEtcher, Rufus, ou l'outil *Startup Disk Creator* sous Ubuntu).
2. Dans le BIOS/UEFI : démarrez sur la clé (touche F12, F2, Échap ou Suppr selon le fabricant). Le *Secure Boot* peut rester activé avec Ubuntu.
3. Essayez d'abord le mode *Try Ubuntu* : le Wi-Fi, le son et l'écran fonctionnent-ils ?
4. Partitionnement :
   - **Effacer le disque** (le plus simple), en cochant **LVM + chiffrement**,
   - en **dual boot** avec Windows : réduisez d'abord la partition Windows depuis Windows, désactivez le « démarrage rapide » de Windows, puis choisissez « Installer à côté de Windows »,
   - en partitionnement manuel sur UEFI : `/boot/efi` (FAT32, 512 Mo à 1 Go), `/` (ext4, 50 Go ou plus), `/home` séparé (le reste), et un fichier swap créé automatiquement.
5. Une fois l'installation terminée :
   ```bash
   sudo apt update && sudo apt full-upgrade -y
   sudo ubuntu-drivers devices              # pilotes propriétaires recommandés (NVIDIA, Wi-Fi)
   sudo ubuntu-drivers install
   sudo apt install -y ubuntu-restricted-extras   # codecs (MP3, vidéos) et polices Microsoft
   sudo apt install -y gnome-tweaks gnome-shell-extension-manager timeshift
   ```

## 3. Le bureau GNOME

| Raccourci | Action |
|-----------|--------|
| `Super` (touche Windows) | Vue d'ensemble : taper le nom d'une application pour la lancer |
| `Super + A` | Liste des applications |
| `Ctrl + Alt + T` | **Ouvrir un terminal** |
| `Super + L` | Verrouiller l'écran |
| `Alt + Tab` / `Alt + ²` | Changer d'application / de fenêtre de la même application |
| `Super + ←/→/↑` | Coller la fenêtre à gauche, à droite, ou l'agrandir |
| `Super + Page↑/↓` | Changer d'espace de travail |
| `Impr. écran` | Capture d'écran ou vidéo de l'écran |
| `Alt + F2`, puis `r` | Redémarrer GNOME (session X11 seulement) |
| `Ctrl + Alt + F3` | Console texte (TTY), pour secourir un bureau bloqué ; `Ctrl + Alt + F2` ou `F1` pour revenir |

Personnalisation :
- *Paramètres* : affichage, son, Wi-Fi, Bluetooth, utilisateurs, énergie, confidentialité, applications par défaut,
- **Tweaks** (Ajustements) : polices, boutons des fenêtres, démarrage automatique d'applications,
- **Extensions** : avec Extension Manager (Dash to Panel, Clipboard Indicator…).

Les paramètres GNOME se modifient aussi en ligne de commande (pratique pour automatiser) :
```bash
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
gsettings set org.gnome.desktop.interface clock-show-seconds true
gsettings list-recursively org.gnome.desktop.interface | less
dconf dump / > ~/sauvegarde-gnome.ini        # sauvegarder toute la configuration
dconf reset -f /org/gnome/                    # tout réinitialiser si le bureau est cassé
```

## 4. Installer des logiciels : 5 méthodes

| Méthode | Commande | Quand l'utiliser |
|---------|----------|------------------|
| **apt** (dépôts Ubuntu) | `sudo apt install vlc` | En premier choix pour les outils système |
| **snap** (App Center) | `sudo snap install code --classic` | Applications récentes, mises à jour automatiques |
| **flatpak** (Flathub) | `flatpak install flathub org.gimp.GIMP` | Très grand catalogue d'applications de bureau |
| **.deb** téléchargé | `sudo apt install ./fichier.deb` | Logiciel d'un éditeur (Chrome, Zoom…) |
| **AppImage** | `chmod +x app.AppImage && ./app.AppImage` | Application portable, sans installation |

```bash
# Activer flatpak
sudo apt install flatpak gnome-software-plugin-flatpak
flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
# Gérer les snaps
snap list ; snap refresh ; snap info firefox ; sudo snap remove nom
snap connections firefox        # permissions (confinement)
```
Logiciels utiles :

| Usage | Logiciel |
|-------|----------|
| Bureautique | LibreOffice, OnlyOffice |
| Navigateur, messagerie | Firefox, Thunderbird |
| Multimédia | VLC, OBS Studio, Audacity, Kdenlive |
| Graphisme | GIMP, Inkscape |
| Sécurité | KeePassXC |
| Sauvegardes | Déjà Dup, Timeshift |
| Code | VS Code |
| Gestionnaire de références | Zotero |

## 5. Fichiers, clés USB et disques

- **Fichiers** (Nautilus) : `Ctrl+H` affiche les fichiers cachés, `Ctrl+L` permet de taper un chemin.
- **Disques** (`gnome-disks`) : formater une clé, créer une image disque, voir l'état SMART.
- Formats : **exFAT** pour une clé partagée avec Windows ou Mac, **ext4** pour un usage Linux seul.
  ```bash
  lsblk                                   # repérer la clé (par ex. sdb). ATTENTION à ne pas se tromper de disque !
  sudo umount /dev/sdb1
  sudo mkfs.exfat -n CLE /dev/sdb1
  ```
- Accéder à un serveur depuis Fichiers : *Autres emplacements* → `sftp://serveur`, `smb://serveur/partage`.

## 6. Imprimer, scanner, utiliser des périphériques

- Les imprimantes sont généralement détectées automatiquement (protocole IPP Everywhere). L'administration avancée se fait dans **CUPS**, à l'adresse http://localhost:631.
  ```bash
  lpstat -p ; lp -d imprimante fichier.pdf ; lpq ; cancel -a
  ```
- Scanner : *Document Scanner* (`simple-scan`).
- Bluetooth : avec les Paramètres, ou en ligne de commande avec `bluetoothctl` (`power on`, `scan on`, `pair XX:XX`, `connect XX:XX`).
- Son (PipeWire) : `pactl list short sinks`, `wpctl status`, et `pavucontrol` pour l'interface graphique.

## 7. Langue, clavier, heure

```bash
localectl status
sudo localectl set-keymap fr ; sudo localectl set-x11-keymap fr
timedatectl ; sudo timedatectl set-timezone Africa/Porto-Novo
sudo dpkg-reconfigure locales
```
Pour taper les caractères accentués sur un clavier QWERTY, choisissez la disposition « English (US, intl., with dead keys) ».

## 8. Mises à jour et changement de version

```bash
sudo apt update && sudo apt full-upgrade
sudo snap refresh ; flatpak update
sudo do-release-upgrade            # passer à la LTS suivante (sauvegardez avant !)
cat /var/run/reboot-required 2>/dev/null   # un redémarrage est-il nécessaire ?
```

## 9. Sauvegarder son poste de travail

- **Timeshift** prend des instantanés du **système** (pas de `/home`) : c'est l'idéal avant une grosse mise à jour.
  ```bash
  sudo timeshift --create --comments "avant mise à jour"
  sudo timeshift --list
  sudo timeshift --restore
  ```
- **Déjà Dup** (l'application *Sauvegardes*) sauvegarde vos **documents**, de façon chiffrée, vers un disque externe ou le cloud.

## 10. Problèmes fréquents sur un poste de travail

| Problème | Solution |
|----------|----------|
| Écran noir après la connexion | `Ctrl+Alt+F3`, connexion en mode texte, `sudo apt full-upgrade`, vérifier les pilotes NVIDIA (`sudo ubuntu-drivers install`) |
| Boucle à la connexion | `ls -l ~/.Xauthority` (doit vous appartenir) ; vérifier que le disque n'est pas plein (`df -h`) |
| Wi-Fi absent | `lspci -k \| grep -A3 -i network`, `sudo ubuntu-drivers devices`, `rfkill list` (`rfkill unblock all`) |
| Pas de son | `wpctl status`, `pavucontrol`, `systemctl --user restart pipewire wireplumber` |
| Application bloquée | `xkill` (puis cliquer sur la fenêtre), ou `pkill nom` |
| Ubuntu lent | `htop`, `df -h`, applications au démarrage, `systemd-analyze blame` |
| Disque plein | `ncdu /` (voir A05) ; `sudo apt clean` ; `journalctl --vacuum-size=200M` ; anciens snaps |

## Exercices A01

1. Installez Ubuntu dans une VM avec LVM et chiffrement. Notez chaque étape.
2. Installez VLC avec apt, GIMP avec flatpak et VS Code avec snap. Désinstallez-les ensuite proprement.
3. Passez le thème en sombre avec `gsettings`, puis exportez votre configuration avec `dconf dump`.
4. Formatez une clé USB en exFAT en ligne de commande.
5. Créez un instantané Timeshift, installez un paquet, puis restaurez l'instantané.
6. Provoquez une « panne » (renommez `~/.config/dconf`), réparez-la, puis expliquez ce qui s'est passé.
