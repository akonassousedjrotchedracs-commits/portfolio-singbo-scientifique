# A02 — Le shell en profondeur : ce que fait vraiment bash

## 1. Ce qui se passe quand vous appuyez sur Entrée

1. **Lecture** de la ligne (par la bibliothèque *readline* : historique, complétion).
2. **Découpage** en mots et en opérateurs (`|`, `&&`, `;`, `>`…).
3. **Alias** : remplacement du premier mot s'il s'agit d'un alias.
4. **Expansions**, toujours dans cet ordre :
   1. accolades `{a,b}` et `{1..5}`,
   2. tilde `~`,
   3. paramètres et variables `$VAR` / `${VAR}`,
   4. substitution de commande `$(...)`,
   5. arithmétique `$((...))`,
   6. **découpage en mots** (sur les espaces, selon `IFS`) des résultats non protégés par des guillemets,
   7. **globbing** (`*`, `?`, `[...]`),
   8. suppression des guillemets.
5. **Redirections** (`>`, `<`, `2>&1`…).
6. **Recherche de la commande** : fonction → commande interne (*builtin*) → table de hachage → dossiers de `$PATH`.
7. **Exécution** : bash fait un `fork()`, puis un `exec()` du programme, et attend son code de retour (sauf si la commande se termine par `&`).

```bash
type -a ls echo cd        # alias, commande interne ou fichier ?
hash ; hash -r            # cache des chemins des commandes
set -x ; ls ~/*.txt ; set +x   # mode trace : montre la commande APRÈS les expansions
```

### Pourquoi les guillemets sont si importants
```bash
fichier="mon rapport.txt"
touch "$fichier"
rm $fichier        # ❌ bash cherche à supprimer « mon » et « rapport.txt » (découpage en mots)
rm "$fichier"      # ✅
```
| Écriture | Effet |
|----------|-------|
| `"..."` | Expansions de `$`, `` ` `` et `\` ; **pas** de découpage en mots ni de globbing |
| `'...'` | Tout est littéral |
| `$'...'` | Séquences d'échappement C : `$'a\tb\n'` |
| `\x` | Protège un seul caractère |

## 2. Codes de retour et enchaînements

```bash
commande ; echo $?           # 0 = succès, toute autre valeur = échec
cmd1 && cmd2                 # cmd2 seulement si cmd1 réussit
cmd1 || cmd2                 # cmd2 seulement si cmd1 échoue
cmd1 ; cmd2                  # cmd2 dans tous les cas
! cmd                        # inverse le code de retour
true ; false                 # commandes qui renvoient toujours 0 / 1
echo "${PIPESTATUS[@]}"      # codes de retour de chaque commande du dernier pipe
```

## 3. Regrouper des commandes et sous-shells

```bash
( cd /tmp && ls )            # sous-shell : le cd ne vous déplace pas « vraiment »
{ echo a; echo b; } > f.txt  # groupe dans le shell courant (l'espace et le ; final sont obligatoires)
diff <(ls dir1) <(ls dir2)   # substitution de processus : une sortie utilisée comme un fichier
tr a-z A-Z <<< "bonjour"     # here-string
```
Une variable modifiée dans un **sous-shell** ou dans un **pipe** (`cmd | while read`) est perdue ensuite. Contournez le problème avec `while read ... done < <(cmd)`.

## 4. Globbing avancé (options de shopt)

```bash
shopt -s globstar ; ls **/*.conf        # ** = récursif
shopt -s extglob  ; ls !(*.log)         # tout sauf les .log ; aussi +(..) *(..) ?(..) @(..)
shopt -s nullglob                        # un motif sans résultat devient vide (au lieu de rester tel quel)
shopt -s dotglob                         # * inclut aussi les fichiers cachés
shopt -s nocaseglob                      # globbing insensible à la casse
```

## 5. L'historique comme un pro

```bash
history | tail -20
!42           # relancer la commande n°42
!ssh          # relancer la dernière commande qui commence par ssh
!!:s/foo/bar/ # relancer la dernière commande en remplaçant foo par bar
^foo^bar      # même chose, en plus court
!$  !*  !^    # dernier argument / tous les arguments / premier argument de la commande précédente
Alt+.         # insérer le dernier argument (appuyez plusieurs fois pour remonter)
fc            # éditer la dernière commande dans votre éditeur, puis l'exécuter
```
À mettre dans `~/.bashrc` :
```bash
HISTSIZE=100000; HISTFILESIZE=200000
HISTCONTROL=ignoreboth:erasedups     # ignorer les doublons et les commandes qui commencent par un espace
HISTTIMEFORMAT='%F %T '
shopt -s histappend                  # ajouter à l'historique au lieu de l'écraser
PROMPT_COMMAND='history -a'          # écrire l'historique immédiatement
```
Astuce : une commande qui commence par un **espace** n'est pas enregistrée. C'est pratique quand elle contient un secret.

## 6. Les fichiers de démarrage

| Type de shell | Fichiers lus |
|---------------|--------------|
| Shell de **connexion** (SSH, TTY, `bash -l`) | `/etc/profile`, puis le premier de `~/.bash_profile`, `~/.bash_login`, `~/.profile` |
| Shell **interactif** sans connexion (terminal graphique) | `/etc/bash.bashrc`, puis `~/.bashrc` |
| Script | aucun (sauf `$BASH_ENV`) |

Sous Ubuntu, `~/.profile` charge `~/.bashrc`. Règle pratique : mettez les **variables d'environnement** (`PATH`…) dans `~/.profile` et les **alias, fonctions et l'invite** dans `~/.bashrc`.

## 7. Variables du shell et variables d'environnement

```bash
x=1            # variable du shell, invisible pour les programmes lancés
export x       # devient une variable d'environnement, transmise aux processus enfants
env | grep x
X=2 commande   # variable définie seulement pour cette commande
env -i bash --norc   # shell avec un environnement vide (utile pour déboguer)
unset x
declare -p x   # voir le type et la valeur d'une variable
```
Variables utiles : `PATH`, `HOME`, `USER`, `SHELL`, `PWD`, `OLDPWD`, `LANG`, `EDITOR`, `PS1`, `IFS`, `RANDOM`, `SECONDS`, `LINENO`.

## 8. Personnaliser l'invite (PS1)

```bash
# Dans ~/.bashrc : utilisateur@machine:dossier, avec la branche git et la couleur
parse_git() { git branch 2>/dev/null | sed -n 's/^\* //p'; }
PS1='\[\e[32m\]\u@\h\[\e[0m\]:\[\e[34m\]\w\[\e[33m\] $(parse_git)\[\e[0m\]\$ '
```
Codes utiles : `\u` utilisateur, `\h` machine, `\w` dossier, `\t` heure, `\$` (`$` ou `#`).

## 9. readline : ~/.inputrc

```
set completion-ignore-case on
set show-all-if-ambiguous on
"\e[A": history-search-backward
"\e[B": history-search-forward
```
Avec ces deux dernières lignes, tapez `ssh` puis la flèche ↑ : seules les commandes qui commencent par `ssh` défilent.

## 10. Fonctions dans ~/.bashrc

```bash
mkcd() { mkdir -p "$1" && cd "$1"; }
extract() {
  case "$1" in
    *.tar.gz|*.tgz) tar xzf "$1" ;;  *.tar.xz) tar xJf "$1" ;;  *.tar.bz2) tar xjf "$1" ;;
    *.zip) unzip "$1" ;;  *.gz) gunzip "$1" ;;  *.7z) 7z x "$1" ;;
    *) echo "format inconnu : $1" ;;
  esac
}
bak() { cp -a "$1" "$1.$(date +%F_%H%M).bak"; }
```

## 11. Les commandes internes à connaître

`help` (l'aide des commandes internes), `cd`, `pwd`, `echo`, `printf`, `read`, `export`, `source`/`.`, `alias`, `type`, `set`, `shopt`, `trap`, `exec`, `eval` (dangereuse), `wait`, `jobs`, `fg`, `bg`, `kill`, `ulimit`, `umask`, `times`, `declare`, `local`, `mapfile`.

```bash
printf '%-10s %5d\n' "fichiers" 42          # préférez printf à echo pour un formatage fiable
read -rp "Votre nom : " nom ; read -rsp "Mot de passe : " mdp ; echo
read -t 5 -n 1 -p "Continuer ? [o/N] " r     # délai de 5 s, un seul caractère
```

## 12. Les outils modernes de la ligne de commande

```bash
sudo apt install -y fzf ripgrep fd-find bat eza zoxide tldr jq
```
| Outil | Remplace | Exemple |
|-------|----------|---------|
| `fzf` | la recherche manuelle | `Ctrl+R` amélioré, `vim $(fzf)` |
| `rg` (ripgrep) | `grep -r` | `rg "motif" -t py` |
| `fdfind` | `find` | `fdfind '\.conf$' /etc` |
| `batcat` | `cat` | coloration syntaxique |
| `eza` | `ls` | `eza -la --git --tree` |
| `zoxide` | `cd` | `z proj` vous emmène dans le dossier le plus fréquent qui correspond |
| `jq` | — | `curl -s api | jq '.items[].name'` (JSON) |

Autres shells : **zsh** (avec Oh My Zsh) et **fish** (très convivial). Restez quand même à l'aise avec bash : c'est le shell présent sur tous les serveurs.

## Exercices A02

1. Prédisez puis vérifiez la sortie de : `a="1 2"; for x in $a; do echo "[$x]"; done` et de la version avec `"$a"`.
2. Utilisez `set -x` pour observer l'expansion de `echo ~/{a,b}_$((2*3)).txt`.
3. Écrivez une fonction `cherche` qui fait `grep -rn` en ignorant `.git` et colorise les résultats.
4. Comparez deux dossiers avec `diff <(ls -1 A) <(ls -1 B)`.
5. Configurez votre `~/.inputrc` et votre `PS1` avec la branche git.
6. Montrez qu'une variable modifiée dans `cmd | while read` est perdue, puis corrigez le code.
7. Tapez `help`, puis lisez l'aide de 5 commandes internes que vous ne connaissez pas.
