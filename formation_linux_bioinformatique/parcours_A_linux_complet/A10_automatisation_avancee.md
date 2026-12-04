# A10 — Automatisation avancée : 6 projets complets

Prérequis : le module [05 — Bash et automatisation](../05_bash_automatisation.md), pour le mode strict, les fonctions, getopts, cron et les timers systemd.

## 1. Fonctionnalités bash avancées

```bash
# Regex avec capture
if [[ "2026-03-15" =~ ^([0-9]{4})-([0-9]{2})-([0-9]{2})$ ]]; then
    echo "année=${BASH_REMATCH[1]} mois=${BASH_REMATCH[2]}"
fi

# printf : tableaux alignés, dates
printf '%-20s %8s\n' "Service" "État"
printf -v horodatage '%(%F %T)T' -1          # date sans appeler la commande date

# Menu interactif
select choix in "Mettre à jour" "Espace disque" "Quitter"; do
    case $REPLY in 1) sudo apt update ;; 2) df -h ;; 3) break ;; esac
done

# Verrou : empêcher deux exécutions simultanées (indispensable dans cron)
exec 9>/var/lock/monscript.lock
flock -n 9 || { echo "déjà en cours"; exit 1; }

# Écrire dans le journal système
logger -t monscript -p user.warning "Disque presque plein"     # visible avec journalctl -t monscript

# Couleurs, seulement si la sortie est un terminal
if [[ -t 1 ]]; then ROUGE=$'\e[31m'; VERT=$'\e[32m'; RAZ=$'\e[0m'; else ROUGE= VERT= RAZ=; fi

# Attendre plusieurs tâches parallèles et récupérer leurs codes de retour
pids=(); for h in srv1 srv2 srv3; do ssh "$h" uptime & pids+=($!); done
for p in "${pids[@]}"; do wait "$p" || echo "échec du processus $p"; done

# Réessayer une commande avec un délai croissant
reessayer() { local n=0; until "$@"; do (( ++n >= 5 )) && return 1; sleep $(( 2 ** n )); done; }
reessayer curl -fsS https://exemple.org >/dev/null
```

## Projet 1 — Rapport de santé du système

```bash
#!/usr/bin/env bash
# sante.sh — rapport synthétique de l'état de la machine
set -euo pipefail
seuil_disque=85 ; seuil_mem=90
alertes=()

echo "=== Rapport $(hostname) — $(date '+%F %T') ==="
echo "Système : $(lsb_release -ds) | noyau $(uname -r) | allumé depuis $(uptime -p)"
echo "Charge : $(cut -d' ' -f1-3 /proc/loadavg) (sur $(nproc) cœurs)"

mem=$(free | awk '/^Mem/ {printf "%d", ($2 - $7) / $2 * 100}')
echo "Mémoire utilisée : ${mem}%"
(( mem >= seuil_mem )) && alertes+=("mémoire ${mem}%")

while read -r pct mnt; do
    p=${pct%\%}
    (( p >= seuil_disque )) && alertes+=("disque $mnt ${pct}")
done < <(df -P -x tmpfs -x devtmpfs -x squashfs | awk 'NR > 1 {print $5, $6}')

echo "--- Services en échec ---"
systemctl --failed --no-legend || true
[[ -n "$(systemctl --failed --no-legend)" ]] && alertes+=("services en échec")

echo "--- Mises à jour en attente ---"
n=$(apt list --upgradable 2>/dev/null | grep -c upgradable || true)
echo "$n paquets" ; [[ -f /var/run/reboot-required ]] && alertes+=("redémarrage requis")

echo "--- Top 5 processus (mémoire) ---"
ps -eo pid,user,%mem,%cpu,comm --sort=-%mem | head -6

echo "--- Échecs SSH (24 h) ---"
journalctl -u ssh --since "24 hours ago" 2>/dev/null | grep -c "Failed password" || true

if (( ${#alertes[@]} )); then
    printf '⚠️  ALERTES : %s\n' "${alertes[*]}"
    logger -t sante -p user.warning "Alertes : ${alertes[*]}"
    exit 2
fi
echo "✅ Tout va bien"
```

## Projet 2 — Sauvegarde avec rotation

```bash
#!/usr/bin/env bash
# sauvegarde.sh SOURCE... — archives datées, rotation (7 quotidiennes, 4 hebdomadaires), vérification
set -euo pipefail
dest=/srv/sauvegardes ; garder_jours=7 ; garder_semaines=4
exec 9>/var/lock/sauvegarde.lock ; flock -n 9 || exit 0
mkdir -p "$dest"/{quotidien,hebdo}

nom="$(hostname)_$(date +%F_%H%M).tar.zst"
tar --zstd -cpf "$dest/quotidien/$nom" "$@" 2> >(grep -v 'Removing leading' >&2)
zstd -t "$dest/quotidien/$nom"                        # vérifier que l'archive est lisible
sha256sum "$dest/quotidien/$nom" > "$dest/quotidien/$nom.sha256"

[[ $(date +%u) -eq 7 ]] && cp "$dest/quotidien/$nom"{,.sha256} "$dest/hebdo/" 2>/dev/null || true

find "$dest/quotidien" -name '*.tar.zst*' -mtime +"$garder_jours" -delete
find "$dest/hebdo"     -name '*.tar.zst*' -mtime +$(( garder_semaines * 7 )) -delete
logger -t sauvegarde "OK : $nom ($(du -h "$dest/quotidien/$nom" | cut -f1))"
```
À lancer avec un timer systemd quotidien. Envoyez ensuite les archives hors de la machine avec `rsync` ou `rclone`.

## Projet 3 — Créer des comptes en masse depuis un CSV

`utilisateurs.csv` :
```
login;nom_complet;groupes
awa;Awa Dossou;equipe,sudo
koffi;Koffi Agbo;equipe
```
```bash
#!/usr/bin/env bash
# creer_comptes.sh utilisateurs.csv — crée les comptes, les groupes, et un mot de passe à changer à la 1re connexion
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "à lancer avec sudo" >&2; exit 1; }
sortie=/root/comptes_$(date +%F).txt ; umask 077 ; : > "$sortie"

tail -n +2 "$1" | while IFS=';' read -r login nom groupes; do
    [[ -z "$login" ]] && continue
    if id "$login" &>/dev/null; then echo "existe déjà : $login"; continue; fi
    IFS=',' read -ra gs <<< "$groupes"
    for g in "${gs[@]}"; do getent group "$g" >/dev/null || groupadd "$g"; done
    useradd -m -s /bin/bash -c "$nom" -G "$groupes" "$login"
    mdp=$(openssl rand -base64 15)
    echo "$login:$mdp" | chpasswd
    chage -d 0 "$login"                       # changement de mot de passe obligatoire
    echo "$login $mdp" >> "$sortie"
    echo "créé : $login ($groupes)"
done
echo "Mots de passe initiaux dans $sortie (à transmettre de façon sécurisée, puis à supprimer)"
```

## Projet 4 — Surveiller des sites web et alerter

```bash
#!/usr/bin/env bash
# surveille_sites.sh — vérifie le code HTTP, le temps de réponse et l'expiration du certificat
set -euo pipefail
sites=(https://exemple.org https://ubuntu.com)
etat_dir=/var/tmp/surveille ; mkdir -p "$etat_dir"

alerte() {   # n'alerte qu'au changement d'état (évite le spam)
    local site=$1 etat=$2 f="$etat_dir/$(echo "$1" | md5sum | cut -c1-8)"
    [[ "$(cat "$f" 2>/dev/null)" == "$etat" ]] && return
    echo "$etat" > "$f"
    logger -t surveille "$site → $etat"
    # echo "$site → $etat" | mail -s "Surveillance" admin@exemple.org   # avec msmtp
}

for s in "${sites[@]}"; do
    read -r code temps < <(curl -s -o /dev/null -m 10 -w '%{http_code} %{time_total}' "$s" || echo "000 0")
    hote=${s#https://}; hote=${hote%%/*}
    fin=$(echo | openssl s_client -connect "$hote:443" -servername "$hote" 2>/dev/null \
          | openssl x509 -noout -enddate 2>/dev/null | cut -d= -f2)
    jours=$(( ( $(date -d "$fin" +%s 2>/dev/null || echo 0) - $(date +%s) ) / 86400 ))
    printf '%-30s %s %5.2fs  certificat : %s jours\n' "$s" "$code" "$temps" "$jours"
    if [[ "$code" =~ ^(2|3) ]] && (( jours > 14 )); then alerte "$s" OK; else alerte "$s" "PROBLÈME code=$code certificat=${jours}j"; fi
done
```

## Projet 5 — Nettoyage automatique

```bash
#!/usr/bin/env bash
# nettoyage.sh [-n] — supprime les fichiers temporaires et les vieux journaux. -n = simulation
set -euo pipefail
simu=false ; [[ "${1:-}" == "-n" ]] && simu=true
action() { if $simu; then echo "[SIMULATION] $*"; else "$@"; fi; }

while IFS= read -r -d '' f; do action rm -f -- "$f"; done < \
    <(find /tmp /var/tmp -xdev -type f -atime +10 -print0 2>/dev/null)
action journalctl --vacuum-time=30d
action apt-get -y autoremove --purge
action apt-get clean
command -v docker >/dev/null && action docker image prune -af --filter "until=720h"
df -h /
```

## Projet 6 — Menu d'administration interactif

```bash
#!/usr/bin/env bash
# admin.sh — boîte à outils interactive
set -uo pipefail
PS3=$'\nVotre choix : '
options=("État du système" "Mettre à jour" "Services en échec" "Ports ouverts" \
         "Dernières connexions" "Espace disque" "Redémarrer un service" "Quitter")
select o in "${options[@]}"; do
    case $REPLY in
        1) uptime; free -h; df -h / ;;
        2) sudo apt update && sudo apt full-upgrade -y ;;
        3) systemctl --failed ;;
        4) sudo ss -tulpn ;;
        5) last -n 10 ;;
        6) sudo du -xh --max-depth=1 / 2>/dev/null | sort -h | tail ;;
        7) read -rp "Nom du service : " s && sudo systemctl restart "$s" && systemctl status "$s" --no-pager ;;
        8) break ;;
        *) echo "Choix invalide" ;;
    esac
done
```

## 2. Python pour l'administration système

Quand un script bash dépasse 100 lignes, ou qu'il manipule du JSON, des API ou des structures complexes, passez à Python.
```python
#!/usr/bin/env python3
"""Liste les processus qui consomment le plus de mémoire et les fichiers récents de plus de 100 Mo."""
import subprocess, shutil, time
from pathlib import Path
import psutil          # pip install psutil (dans un venv)

total, used, free = shutil.disk_usage("/")
print(f"Disque / : {used / total:.0%} utilisé")

for p in sorted(psutil.process_iter(["pid", "name", "memory_info"]),
                key=lambda p: p.info["memory_info"].rss, reverse=True)[:5]:
    print(p.info["pid"], p.info["name"], p.info["memory_info"].rss // 2**20, "Mo")

limite = time.time() - 7 * 86400
for f in Path("/var/log").rglob("*"):
    try:
        if f.is_file() and f.stat().st_size > 100 * 2**20 and f.stat().st_mtime > limite:
            print("gros journal récent :", f)
    except PermissionError:
        pass

r = subprocess.run(["systemctl", "--failed", "--no-legend"], capture_output=True, text=True, check=False)
print("Services en échec :", r.stdout.strip() or "aucun")
```

## 3. Ansible avancé : rôles, modèles, coffre-fort

Structure d'un projet Ansible :
```
ansible/
├── inventaire.yml
├── site.yml
├── group_vars/all.yml
└── roles/
    └── web/
        ├── tasks/main.yml
        ├── handlers/main.yml
        ├── templates/site.conf.j2
        └── defaults/main.yml
```
`roles/web/tasks/main.yml` :
```yaml
- name: Installer nginx
  ansible.builtin.apt: { name: nginx, state: present, update_cache: true }
- name: Déployer la configuration du site
  ansible.builtin.template: { src: site.conf.j2, dest: "/etc/nginx/sites-available/{{ domaine }}" }
  notify: recharger nginx
- name: Activer le site
  ansible.builtin.file:
    src: "/etc/nginx/sites-available/{{ domaine }}"
    dest: "/etc/nginx/sites-enabled/{{ domaine }}"
    state: link
  notify: recharger nginx
```
`roles/web/templates/site.conf.j2` :
```
server {
    listen 80;
    server_name {{ domaine }};
    root /var/www/{{ domaine }};
}
```
`roles/web/handlers/main.yml` :
```yaml
- name: recharger nginx
  ansible.builtin.service: { name: nginx, state: reloaded }
```
`site.yml` :
```yaml
- hosts: web
  become: true
  vars: { domaine: monsite.exemple.org }
  roles: [web]
```
Commandes :
```bash
ansible-playbook -i inventaire.yml site.yml --check --diff     # voir ce qui changerait
ansible-vault create group_vars/all/secret.yml                 # secrets chiffrés
ansible-playbook -i inventaire.yml site.yml --ask-vault-pass
ansible-galaxy init roles/monrole ; ansible-lint site.yml
```

## Exercices A10

1. Installez les 6 projets, faites-les passer ShellCheck et programmez les projets 1, 2 et 4 avec des timers systemd.
2. Ajoutez au projet 1 une sortie JSON (`--json`) exploitable par `jq`.
3. Étendez le projet 3 pour supprimer (ou verrouiller) les comptes qui ont disparu du CSV, avec un mode simulation.
4. Ajoutez au projet 4 un envoi d'e-mail réel avec msmtp et un compte SMTP de test.
5. Transformez votre durcissement (module 06) et votre serveur web (A07) en rôles Ansible, et appliquez-les à une VM vierge.
6. Réécrivez le projet 1 en Python avec `psutil`, puis comparez la lisibilité des deux versions.
