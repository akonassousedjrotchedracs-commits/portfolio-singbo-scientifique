# Module 06 — Sécurité Linux : se protéger des attaques, durcir, détecter, réagir

> Cadre légal : tout ce qui est décrit ici sert à **protéger vos propres systèmes**. Les tests offensifs se font uniquement sur vos machines ou sur des plateformes d'entraînement (TryHackMe, HackTheBox, VulnHub), jamais sur un système sans autorisation écrite.

## 1. Comprendre la menace

| Attaque | Comment elle se passe | Protection principale |
|---------|-----------------------|-----------------------|
| Force brute SSH | Des robots essaient des milliers de mots de passe | Clés SSH, pas de mot de passe, fail2ban |
| Exploitation d'une vulnérabilité | Logiciel non à jour (CVE connue) | Mises à jour automatiques |
| Service exposé par erreur | Une base de données ouverte sur Internet | Pare-feu, `ss -tulpn`, écoute sur 127.0.0.1 seulement |
| Élévation de privilèges | Mauvais droits, SUID, sudo trop large | Moindre privilège, audit régulier |
| Malware ou script piégé | `curl ... \| bash` venant d'une source douteuse | Lire avant d'exécuter, sources fiables |
| Vol de secrets | Clé API dans Git, mot de passe en clair | Gestion des secrets, `.gitignore` |
| Chaîne d'approvisionnement | Paquet pip/npm/conda malveillant | Épingler les versions, canaux officiels |
| Phishing ou ingénierie sociale | Vol d'identifiants | 2FA, vigilance |
| Rançongiciel | Chiffrement de vos données | Sauvegardes 3-2-1 **hors ligne** |
| Perte ou vol de l'ordinateur | Accès physique au disque | Chiffrement LUKS |

**La défense en profondeur** consiste à empiler les couches : réseau → système → services → applications → données → surveillance → sauvegardes.

## 2. Les fondamentaux (80 % de la protection)

### 2.1 Mises à jour automatiques
```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
cat /etc/apt/apt.conf.d/50unattended-upgrades       # vérifier la configuration
sudo unattended-upgrade --dry-run --debug
[ -f /var/run/reboot-required ] && echo "Redémarrage nécessaire"
```
Ubuntu Pro (gratuit pour 5 machines personnelles) ajoute le *Livepatch* (correctifs du noyau sans redémarrage) et des correctifs de sécurité étendus : `sudo pro attach`.

### 2.2 Comptes et mots de passe
- Utilisez un gestionnaire de mots de passe (KeePassXC, Bitwarden) et des phrases de passe longues.
- Désactivez les comptes inutiles : `sudo usermod -L compte ; sudo usermod -s /usr/sbin/nologin compte`
- Repérez les comptes avec l'UID 0 (il ne doit y avoir que root) : `awk -F: '$3==0' /etc/passwd`
- Repérez les comptes sans mot de passe : `sudo awk -F: '$2==""' /etc/shadow`
- Imposez une politique de mots de passe : `sudo apt install libpam-pwquality`, puis réglez `/etc/security/pwquality.conf` (par exemple `minlen = 14`).

### 2.3 Pare-feu : UFW
```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH                        # AVANT d'activer, sinon vous vous enfermez dehors !
sudo ufw limit 22/tcp                         # limite le débit (anti force brute)
sudo ufw allow from 192.168.1.0/24 to any port 5432 proto tcp   # PostgreSQL pour le réseau local uniquement
sudo ufw enable
sudo ufw status verbose numbered
sudo ufw delete 3
```
Sous le capot, Ubuntu utilise **nftables** (`sudo nft list ruleset`). Exemple minimal de `/etc/nftables.conf` :
```
table inet filter {
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    iif lo accept
    ip protocol icmp accept
    tcp dport 22 ct state new limit rate 10/minute accept
  }
}
```

### 2.4 Réduire la surface d'attaque
```bash
ss -tulpn                                    # tout ce qui écoute
systemctl list-unit-files --state=enabled    # tout ce qui démarre automatiquement
sudo systemctl disable --now cups avahi-daemon   # exemples de services inutiles sur un serveur
sudo apt purge telnetd rsh-server            # protocoles non chiffrés
```
Règle : une base de données, un Jupyter ou un RStudio Server doit écouter sur **127.0.0.1** et s'utiliser à travers un tunnel SSH (module 04), jamais être exposé directement.

## 3. Durcir SSH (le point d'entrée n°1)

Créez `/etc/ssh/sshd_config.d/99-hardening.conf` :
```
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AuthenticationMethods publickey
MaxAuthTries 3
LoginGraceTime 20
X11Forwarding no
AllowAgentForwarding no
AllowUsers akona
ClientAliveInterval 300
ClientAliveCountMax 2
```
```bash
sudo sshd -t                     # tester la syntaxe (TOUJOURS avant de redémarrer)
sudo systemctl restart ssh
# Gardez votre session actuelle ouverte et testez la connexion depuis un AUTRE terminal !
```
Pour aller plus loin :
- double authentification par TOTP (`libpam-google-authenticator`) ou clé matérielle FIDO2 (`ssh-keygen -t ed25519-sk`),
- accès uniquement par VPN (**WireGuard**, ou Tailscale pour la simplicité),
- audit de la configuration avec `ssh-audit` (`pip install ssh-audit`, puis `ssh-audit localhost`).

## 4. fail2ban : bannir les attaquants

```bash
sudo apt install fail2ban
sudo tee /etc/fail2ban/jail.local >/dev/null <<'EOF'
[DEFAULT]
bantime  = 1h
findtime = 10m
maxretry = 5
bantime.increment = true
ignoreip = 127.0.0.1/8 ::1

[sshd]
enabled = true
backend = systemd
EOF
sudo systemctl enable --now fail2ban
sudo fail2ban-client status sshd
sudo fail2ban-client set sshd unbanip 1.2.3.4
```

## 5. Durcir le noyau (sysctl)

`/etc/sysctl.d/99-hardening.conf` :
```
# Réseau
net.ipv4.conf.all.rp_filter = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.tcp_syncookies = 1
net.ipv4.icmp_echo_ignore_broadcasts = 1
net.ipv4.conf.all.log_martians = 1
# Noyau
kernel.kptr_restrict = 2
kernel.dmesg_restrict = 1
kernel.yama.ptrace_scope = 1
fs.protected_symlinks = 1
fs.protected_hardlinks = 1
fs.suid_dumpable = 0
```
Appliquez avec `sudo sysctl --system`.

Options de montage : `/tmp` et `/dev/shm` peuvent être montés en `nodev,nosuid,noexec` dans `/etc/fstab` (à tester : certains installateurs ont besoin d'exécuter des fichiers dans /tmp).

## 6. Contrôle d'accès obligatoire : AppArmor

Ubuntu utilise **AppArmor** (RHEL utilise SELinux). Il confine les programmes même s'ils sont compromis.
```bash
sudo aa-status
sudo apt install apparmor-utils
sudo aa-enforce /etc/apparmor.d/usr.sbin.nginx
sudo aa-complain /etc/apparmor.d/...      # mode apprentissage : journalise sans bloquer
sudo aa-genprof /chemin/programme         # générer un profil
```
Les directives de durcissement systemd (voir module 03) sont un excellent complément : `ProtectSystem=strict`, `ProtectHome=true`, `NoNewPrivileges=true`, `PrivateTmp=true`, `CapabilityBoundingSet=`. Évaluez un service avec `systemd-analyze security nom.service`.

## 7. Auditer son système

```bash
sudo apt install lynis
sudo lynis audit system            # audit complet avec un score et des recommandations : visez plus de 80
```
Vérifications manuelles régulières :
```bash
find / -perm -4000 -type f 2>/dev/null          # binaires SUID
find / -xdev -type f -perm -0002 2>/dev/null    # fichiers modifiables par tout le monde
find / -nouser -o -nogroup 2>/dev/null          # fichiers sans propriétaire
sudo -l                                         # ce que je peux faire avec sudo
cat /etc/sudoers /etc/sudoers.d/*
ls -la /etc/cron* /var/spool/cron/crontabs      # tâches planifiées (lieu classique de persistance)
cat ~/.ssh/authorized_keys                      # y a-t-il des clés inconnues ?
last -a | head ; sudo lastb | head              # connexions réussies et échouées
```
Rootkits et malwares : `sudo apt install rkhunter chkrootkit clamav`, puis `sudo rkhunter --check` et `clamscan -r /home`.

## 8. Intégrité des fichiers et journal d'audit

**AIDE** détecte la modification de fichiers système :
```bash
sudo apt install aide
sudo aideinit                                       # crée la base de référence
sudo cp /var/lib/aide/aide.db.new /var/lib/aide/aide.db
sudo aide --check -c /etc/aide/aide.conf
```
**auditd** trace les actions sensibles :
```bash
sudo apt install auditd
sudo auditctl -w /etc/passwd -p wa -k identite       # surveiller les écritures sur /etc/passwd
sudo auditctl -w /etc/ssh/sshd_config -p wa -k ssh
sudo ausearch -k identite ; sudo aureport --summary
```
Règles permanentes : `/etc/audit/rules.d/*.rules`.

## 9. Surveiller et détecter

- Centralisez les journaux : `rsyslog` vers un serveur distant (un attaquant efface les journaux locaux).
- Lisez les journaux régulièrement : `sudo journalctl -u ssh | grep -i "failed\|invalid"`
- Rapports quotidiens par e-mail : `logwatch`.
- **HIDS / SIEM** : Wazuh (complet et gratuit), CrowdSec (fail2ban collaboratif).
- Supervision : Netdata, ou Prometheus + Grafana.

## 10. Chiffrement et gestion des secrets

```bash
# GPG : chiffrer un fichier
gpg --full-generate-key
gpg -e -r vous@exemple.org donnees.tsv     # chiffrement asymétrique
gpg -c fichier                             # chiffrement symétrique (avec une phrase de passe)
gpg -d fichier.gpg > fichier

# age : alternative moderne et simple
age-keygen -o cle.txt
age -r age1... -o secret.age secret.txt
```
- **Jamais** de mot de passe ni de clé API dans un script ou dans Git. Utilisez un fichier `.env` en `chmod 600` exclu de Git, `pass`, ou un coffre (Vault, Bitwarden CLI).
- Si un secret a fuité sur GitHub : **révoquez-le immédiatement**. Le supprimer de l'historique ne suffit pas.
- Détectez les secrets dans un dépôt avec `gitleaks detect` ou `trufflehog`.

## 11. Sécurité web et conteneurs (si vous hébergez des services)

- Mettez un reverse proxy (nginx ou Caddy) avec HTTPS automatique (Let's Encrypt, `certbot`).
- Ajoutez les en-têtes de sécurité (HSTS, CSP) et masquez la version du serveur (`server_tokens off`).
- Docker : n'exécutez pas les conteneurs en root, utilisez des images officielles minimales, analysez-les (`trivy image monimage`). Attention : **appartenir au groupe `docker` équivaut à être root**. Privilégiez Docker en mode rootless ou Podman.
- Python et conda : épinglez les versions, vérifiez les paquets (`pip-audit`), et utilisez uniquement les canaux conda-forge et bioconda.

## 12. Réagir à un incident

1. **Ne paniquez pas et n'éteignez pas tout de suite** : la mémoire vive contient des preuves. Isolez d'abord la machine du réseau.
2. **Préservez** : faites des copies des journaux (`/var/log`, `journalctl`), de `ps auxf`, `ss -tupan`, `lsof -i`, `last`, des crontabs et des `authorized_keys`.
3. **Analysez** : utilisateurs récents, processus inconnus, connexions sortantes étranges, fichiers récemment modifiés (`find / -xdev -mtime -2 -type f`), `/tmp`, `/dev/shm`.
4. **Éradiquez** : réinstallez proprement. On ne fait **jamais** confiance à un système compromis.
5. **Restaurez** à partir d'une sauvegarde saine, changez **tous** les secrets, puis corrigez la cause.
6. **Documentez** : rédigez un post-mortem et tirez les leçons de l'incident.

## 13. Apprendre l'offensif pour mieux défendre (en laboratoire légal)

- Installez **Kali Linux** dans une VM, et seulement dans un réseau isolé avec vos propres VM cibles.
- Outils à connaître : `nmap` (cartographie de ports), Wireshark, `nikto`, Burp Suite, `hydra` (sur vos services de test), `linpeas` (audit d'élévation de privilèges).
  ```bash
  nmap -sV -sC -p- 192.168.56.101      # scanner VOTRE VM de test
  ```
- Parcours conseillé : TryHackMe (« Pre Security », « Linux Fundamentals », « Jr Penetration Tester »), puis HackTheBox. Côté défense : le parcours « SOC Level 1 ».
- Référentiels : CIS Benchmarks Ubuntu (la liste de contrôle de référence), ANSSI « Recommandations de configuration d'un système GNU/Linux », MITRE ATT&CK.

## 14. Checklist de durcissement d'un serveur Ubuntu

- [ ] Système à jour et `unattended-upgrades` actif
- [ ] Utilisateur non-root avec sudo ; connexion root désactivée
- [ ] SSH : clés uniquement, root interdit, `AllowUsers`, configuration testée avec `sshd -t`
- [ ] UFW actif en politique *deny incoming*
- [ ] fail2ban (ou CrowdSec) actif sur sshd
- [ ] Aucun service inutile ; `ss -tulpn` vérifié
- [ ] Paramètres sysctl durcis
- [ ] AppArmor en mode *enforce*
- [ ] auditd et AIDE configurés
- [ ] Journaux envoyés hors de la machine
- [ ] Disques chiffrés (LUKS) si les données sont sensibles
- [ ] Sauvegardes chiffrées, hors site, restauration **testée**
- [ ] Score Lynis supérieur à 80
- [ ] Secrets hors de Git, scan gitleaks propre
- [ ] Le tout codé dans un playbook Ansible (reproductible)

## Exercices du module 06

1. Créez une VM Ubuntu Server et appliquez **toute** la checklist. Notez le score Lynis avant et après.
2. Depuis une autre VM, tentez des connexions SSH avec un mauvais mot de passe et vérifiez le bannissement par fail2ban.
3. Ajoutez une règle auditd sur `/etc/sudoers`, modifiez le fichier avec `visudo`, puis retrouvez l'événement avec `ausearch`.
4. Chiffrez un fichier TSV de données avec GPG, puis avec age.
5. Automatisez le durcissement avec un playbook Ansible et appliquez-le à une nouvelle VM « vierge ».
6. Terminez la salle TryHackMe « Linux Fundamentals 1-3 », puis une salle de durcissement (« Linux System Hardening »).
