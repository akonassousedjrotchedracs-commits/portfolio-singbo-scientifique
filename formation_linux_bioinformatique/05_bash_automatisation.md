# Module 05 — Bash scripting et automatisation

> Objectif : ne plus jamais faire deux fois la même chose à la main.

## 1. Premier script

```bash
#!/usr/bin/env bash
# hello.sh — mon premier script
set -euo pipefail          # mode strict : À METTRE DANS TOUS VOS SCRIPTS
echo "Bonjour $USER, nous sommes le $(date +%F)"
```
```bash
chmod +x hello.sh && ./hello.sh
```
Ce que fait `set -euo pipefail` :
- `-e` : le script s'arrête dès qu'une commande échoue,
- `-u` : une variable non définie provoque une erreur (et non une chaîne vide silencieuse),
- `-o pipefail` : un pipe échoue si **n'importe quelle** de ses commandes échoue.

## 2. Variables, guillemets, substitutions

```bash
nom="Akona"                  # PAS d'espace autour du =
echo "$nom"                  # TOUJOURS entre guillemets doubles
echo '$nom'                  # les guillemets simples empêchent l'expansion : affiche $nom
fichiers=$(ls *.fa)          # substitution de commande
n=$(( 3 * 4 + 1 ))           # arithmétique entière
readonly PI=3.14
echo "${nom}_R1.fastq"       # les accolades délimitent clairement le nom de la variable
```

### Manipulation de chaînes (très utile pour les noms d'échantillons)
```bash
f="data/sample01_R1.fastq.gz"
echo "${f##*/}"          # sample01_R1.fastq.gz   (basename)
echo "${f%/*}"           # data                   (dirname)
echo "${f%.fastq.gz}"    # data/sample01_R1       (retirer le suffixe)
b=${f##*/}; echo "${b%%_*}"   # sample01            (nom de l'échantillon)
echo "${f/R1/R2}"        # data/sample01_R2.fastq.gz   (remplacement)
echo "${#f}"             # longueur de la chaîne
echo "${VAR:-defaut}"    # valeur par défaut si VAR est vide ou non définie
echo "${VAR:?message}"   # erreur si VAR est vide ou non définie
echo "${nom^^} ${nom,,}" # MAJUSCULES et minuscules
```

### Paramètres spéciaux
| Variable | Signification |
|----------|---------------|
| `$0` | nom du script |
| `$1`…`$9`, `${10}` | arguments positionnels |
| `$#` | nombre d'arguments |
| `"$@"` | tous les arguments, chacun gardé séparément (**à préférer**) |
| `$?` | code de retour de la dernière commande (0 = succès) |
| `$$` | PID du script |
| `$!` | PID du dernier processus lancé en arrière-plan |

## 3. Conditions

```bash
if [[ -f "$fichier" ]]; then
    echo "existe"
elif [[ -d "$fichier" ]]; then
    echo "c'est un dossier"
else
    echo "absent" >&2
    exit 1
fi
```
| Test | Vrai si |
|------|---------|
| `-f f` / `-d d` / `-e x` | fichier / dossier / existe |
| `-s f` | le fichier existe et n'est pas vide |
| `-r` `-w` `-x` | lisible / modifiable / exécutable |
| `-z "$s"` / `-n "$s"` | chaîne vide / non vide |
| `"$a" == "$b"` / `!=` | chaînes égales / différentes |
| `"$s" =~ ^SRR[0-9]+$` | correspond à la regex |
| `$a -eq $b` (`-ne -lt -le -gt -ge`) | comparaison d'entiers |
| `(( a > b ))` | arithmétique |
| `&&` `||` `!` | et, ou, non |

```bash
mkdir -p out && cd out || exit 1
command -v samtools >/dev/null || { echo "samtools est introuvable" >&2; exit 1; }

case "$1" in
    start)   echo "démarrage" ;;
    stop)    echo "arrêt" ;;
    *.fastq|*.fq) echo "fichier FASTQ" ;;
    *)       echo "usage: $0 {start|stop}"; exit 1 ;;
esac
```

## 4. Boucles

```bash
for f in raw/*_R1.fastq.gz; do
    s=$(basename "$f" _R1.fastq.gz)
    echo "Traitement de $s"
done

for i in {1..10}; do echo "$i"; done
for ((i = 0; i < 5; i++)); do echo "$i"; done

# Lire un fichier ligne par ligne (la seule bonne façon de faire)
while IFS=$'\t' read -r id espece pays; do
    echo "$id → $espece ($pays)"
done < echantillons.tsv

# Lire la sortie d'une commande
find . -name "*.fa" -print0 | while IFS= read -r -d '' f; do echo "$f"; done

until ping -c1 serveur &>/dev/null; do sleep 5; done
```
`break` sort de la boucle, `continue` passe à l'itération suivante.

## 5. Tableaux

```bash
echantillons=(S1 S2 S3)
echantillons+=(S4)
echo "${echantillons[0]}"     # S1
echo "${echantillons[@]}"     # tous les éléments
echo "${#echantillons[@]}"    # nombre d'éléments
for s in "${echantillons[@]}"; do echo "$s"; done
mapfile -t ids < ids.txt      # charger un fichier dans un tableau

declare -A espece             # tableau associatif (dictionnaire)
espece[S1]="E. coli"; espece[S2]="K. pneumoniae"
for k in "${!espece[@]}"; do echo "$k: ${espece[$k]}"; done
```

## 6. Fonctions

```bash
log() { printf '[%s] %s\n' "$(date '+%F %T')" "$*" >&2; }
die() { log "ERREUR: $*"; exit 1; }

compter_reads() {
    local fq="$1"               # local : variable propre à la fonction
    local n
    n=$(zcat "$fq" | wc -l)
    echo $(( n / 4 ))           # on « renvoie » une valeur avec echo
}
nb=$(compter_reads sample.fastq.gz)
log "Le fichier contient $nb lectures"
```
`return N` sert seulement à renvoyer un **code de statut** (0 à 255), pas une valeur.

## 7. Options en ligne de commande avec getopts

```bash
usage() { echo "Usage: $0 -i entree -o sortie [-t threads]" >&2; exit 1; }
threads=4
while getopts ":i:o:t:h" opt; do
    case $opt in
        i) entree=$OPTARG ;;
        o) sortie=$OPTARG ;;
        t) threads=$OPTARG ;;
        h|*) usage ;;
    esac
done
shift $((OPTIND - 1))
[[ -z "${entree:-}" || -z "${sortie:-}" ]] && usage
```

## 8. Robustesse : trap, fichiers temporaires, journalisation

```bash
tmpdir=$(mktemp -d)
trap 'rm -rf "$tmpdir"' EXIT                       # nettoyage, même en cas d'erreur
trap 'echo "Erreur ligne $LINENO" >&2' ERR
exec > >(tee -a "run_$(date +%F).log") 2>&1        # tout journaliser automatiquement
```

### Modèle de script professionnel (à réutiliser)
```bash
#!/usr/bin/env bash
#
# qc_reads.sh — contrôle qualité de toutes les paires de FASTQ d'un dossier
# Usage : qc_reads.sh -i raw/ -o qc/ [-t 8]
#
set -euo pipefail
IFS=$'\n\t'

readonly SCRIPT_NAME=$(basename "$0")
log()  { printf '[%s] %s\n' "$(date '+%F %T')" "$*" >&2; }
die()  { log "ERREUR: $*"; exit 1; }
need() { command -v "$1" >/dev/null || die "outil manquant : $1"; }

usage() { sed -n '3,5p' "$0"; exit 1; }

main() {
    local in="" out="" threads=4
    while getopts ":i:o:t:h" opt; do
        case $opt in
            i) in=$OPTARG ;; o) out=$OPTARG ;; t) threads=$OPTARG ;; *) usage ;;
        esac
    done
    [[ -d "$in" ]] || usage
    need fastp
    mkdir -p "$out"

    local r1 r2 s
    for r1 in "$in"/*_R1*.fastq.gz; do
        r2=${r1/_R1/_R2}
        s=$(basename "$r1"); s=${s%%_R1*}
        [[ -f "$out/$s.json" ]] && { log "$s déjà fait, on passe"; continue; }   # idempotent
        log "fastp : $s"
        fastp -i "$r1" -I "$r2" \
              -o "$out/${s}_R1.clean.fq.gz" -O "$out/${s}_R2.clean.fq.gz" \
              -h "$out/$s.html" -j "$out/$s.json" -w "$threads" 2>"$out/$s.log"
    done
    log "Terminé"
}
main "$@"
```

### Vérifier la qualité de vos scripts : ShellCheck
```bash
sudo apt install shellcheck
shellcheck mon_script.sh      # détecte les guillemets oubliés, les bugs classiques, etc.
```
Pour formater le code : `shfmt -i 4 -w script.sh`.

## 9. Planifier des tâches : cron

`crontab -e` (tâches de l'utilisateur), `sudo crontab -e` (tâches de root), `crontab -l` (lister).
```
# ┌ minute (0-59)
# │ ┌ heure (0-23)
# │ │ ┌ jour du mois (1-31)
# │ │ │ ┌ mois (1-12)
# │ │ │ │ ┌ jour de la semaine (0-7, 0 et 7 = dimanche)
# │ │ │ │ │
  0 2 * * *   /home/akona/bin/backup.sh >> /home/akona/logs/backup.log 2>&1
  */15 * * * * /home/akona/bin/check_disk.sh
  0 8 * * 1   /home/akona/bin/rapport_hebdo.sh
  @reboot     /home/akona/bin/au_demarrage.sh
```
> cron dispose d'un `PATH` minimal : utilisez des **chemins absolus** partout et redirigez la sortie vers un journal. Pour vérifier une expression, utilisez crontab.guru.

## 10. Planifier avec les timers systemd (l'alternative moderne)

`/etc/systemd/system/backup.service` :
```ini
[Unit]
Description=Sauvegarde restic

[Service]
Type=oneshot
User=akona
ExecStart=/home/akona/bin/backup.sh
```
`/etc/systemd/system/backup.timer` :
```ini
[Unit]
Description=Sauvegarde quotidienne

[Timer]
OnCalendar=*-*-* 02:00:00
Persistent=true          # rattrape l'exécution si la machine était éteinte
RandomizedDelaySec=10m

[Install]
WantedBy=timers.target
```
```bash
sudo systemctl daemon-reload && sudo systemctl enable --now backup.timer
systemctl list-timers ; journalctl -u backup.service
```
Avantages par rapport à cron : journalisation intégrée, gestion des dépendances, rattrapage, limitation des ressources.

## 11. Exemples d'automatisation concrets

### Alerte quand le disque est presque plein
```bash
#!/usr/bin/env bash
set -euo pipefail
seuil=90
df -P | awk 'NR>1 {gsub("%", "", $5); print $5, $6}' | while read -r usage mnt; do
    if (( usage >= seuil )); then
        echo "ALERTE : $mnt rempli à ${usage}% sur $(hostname)" | \
            mail -s "Disque plein" moi@exemple.org   # nécessite un MTA (msmtp, postfix)
    fi
done
```

### Surveiller un dossier et lancer une analyse dès qu'un fichier arrive
```bash
sudo apt install inotify-tools
inotifywait -m -e close_write --format '%w%f' /data/incoming | while read -r f; do
    [[ "$f" == *.fastq.gz ]] && ./qc_reads.sh -i "$(dirname "$f")" -o /data/qc
done
```

## 12. Make : un pipeline qui ne refait que ce qui est nécessaire

`Makefile` (⚠️ les lignes de commande doivent être indentées par une **tabulation**) :
```make
SAMPLES := S1 S2 S3
THREADS ?= 8

all: $(foreach s,$(SAMPLES),qc/$(s).json)

qc/%.json: raw/%_R1.fastq.gz raw/%_R2.fastq.gz
	mkdir -p qc
	fastp -i $(word 1,$^) -I $(word 2,$^) \
	      -o qc/$*_R1.fq.gz -O qc/$*_R2.fq.gz -j $@ -h qc/$*.html -w $(THREADS)

clean:
	rm -rf qc

.PHONY: all clean
```
Lancez `make -j 3` : 3 échantillons traités en parallèle, et seuls les fichiers manquants sont recalculés. Pour aller plus loin, passez à **Snakemake**, qui reprend le même principe (module 11).

## 13. Git : versionner tout votre code

```bash
git config --global user.name "Votre Nom"
git config --global user.email "vous@exemple.org"
git init ; git status ; git add script.sh ; git commit -m "Ajoute le contrôle qualité"
git log --oneline --graph
git diff ; git diff --staged
git branch nouvelle-analyse ; git switch nouvelle-analyse
git merge nouvelle-analyse
git remote add origin git@github.com:utilisateur/projet.git
git push -u origin main ; git pull
git restore fichier ; git revert <commit>
git stash ; git stash pop
```
Le fichier `.gitignore` d'un projet bioinfo — **ne versionnez jamais** les données lourdes ni les secrets :
```
*.fastq.gz
*.bam
*.bai
data/raw/
results/
.env
*.key
```

## 14. Ansible : automatiser plusieurs machines

```bash
sudo apt install ansible
```
`inventaire.ini` :
```ini
[serveurs]
srv1 ansible_host=192.168.1.50 ansible_user=akona
srv2 ansible_host=192.168.1.51 ansible_user=akona
```
`durcissement.yml` :
```yaml
- hosts: serveurs
  become: true
  tasks:
    - name: Mettre à jour le système
      apt: { update_cache: yes, upgrade: dist }
    - name: Installer les paquets de sécurité
      apt: { name: [ufw, fail2ban, unattended-upgrades], state: present }
    - name: Interdire la connexion SSH par mot de passe
      lineinfile:
        path: /etc/ssh/sshd_config.d/99-hardening.conf
        line: "PasswordAuthentication no"
        create: yes
      notify: restart ssh
    - name: Autoriser SSH dans le pare-feu
      ufw: { rule: allow, name: OpenSSH }
    - name: Activer le pare-feu
      ufw: { state: enabled, policy: deny }
  handlers:
    - name: restart ssh
      service: { name: ssh, state: restarted }
```
```bash
ansible -i inventaire.ini serveurs -m ping
ansible-playbook -i inventaire.ini durcissement.yml --check   # simulation
ansible-playbook -i inventaire.ini durcissement.yml
```
Principe clé : **l'idempotence**. Relancer le playbook ne change rien si l'état voulu est déjà atteint.

## Exercices du module 05

1. Écrivez `fasta_stats.sh FICHIER` qui affiche le nombre de séquences, la longueur totale, la séquence la plus longue et la plus courte, ainsi que le taux de GC. Le script doit gérer les erreurs (fichier absent, aucun argument) et passer ShellCheck sans avertissement.
2. Écrivez `renommer.sh` qui renomme des fichiers `Sample-01_S1_L001_R1_001.fastq.gz` en `Sample-01_R1.fastq.gz` (avec les mêmes règles pour R2), avec une option `-n` de simulation à blanc.
3. Programmez une sauvegarde restic quotidienne avec un timer systemd, puis vérifiez-la avec `systemctl list-timers`.
4. Créez un Makefile qui compresse tous les `.fastq` d'un dossier en `.fastq.gz` et calcule leurs sommes MD5, avec `make -j`.
5. Versionnez vos scripts dans un dépôt Git, avec un `.gitignore` adapté, et poussez-le sur GitHub.
6. Écrivez un playbook Ansible qui installe vos outils de base (git, tmux, htop, vim) et déploie votre `.bashrc` sur une VM.
