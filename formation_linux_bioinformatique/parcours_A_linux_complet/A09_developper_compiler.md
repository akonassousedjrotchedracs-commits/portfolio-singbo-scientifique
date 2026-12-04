# A09 — Développer et compiler sous Linux

Linux est l'environnement de développement par excellence. Comprendre la compilation vous permet d'installer n'importe quel logiciel et de comprendre les erreurs.

## 1. Compiler un programme C

```bash
sudo apt install build-essential gdb valgrind
```
`bonjour.c` :
```c
#include <stdio.h>
int main(int argc, char *argv[]) {
    printf("Bonjour %s !\n", argc > 1 ? argv[1] : "monde");
    return 0;
}
```
```bash
gcc -Wall -Wextra -O2 -o bonjour bonjour.c
./bonjour Akona ; echo $?
```
Les étapes de la compilation :
1. **préprocesseur** (`gcc -E`), qui traite les `#include` et les `#define`,
2. **compilation** en assembleur (`-S`),
3. **assemblage** en fichier objet `.o` (`-c`),
4. **édition de liens** avec les bibliothèques, qui produit l'exécutable (au format ELF).

```bash
gcc -c util.c -o util.o ; gcc -c main.c -o main.o ; gcc main.o util.o -o prog -lm   # -lm = libm (bibliothèque mathématique)
file prog ; readelf -h prog ; nm prog ; objdump -d prog | less
```

## 2. Les bibliothèques

- **Statique** (`.a`) : copiée dans l'exécutable.
- **Dynamique** (`.so`) : chargée au démarrage du programme.

```bash
ldd /bin/ls                              # bibliothèques nécessaires
ldconfig -p | grep ssl                   # cache des bibliothèques disponibles
export LD_LIBRARY_PATH=$HOME/lib         # chercher aussi dans ce dossier (à éviter en production)
pkg-config --cflags --libs openssl       # options de compilation pour une bibliothèque
```
L'erreur classique `error while loading shared libraries: libxyz.so.1` signifie qu'il faut installer le paquet `libxyz…` (cherchez-le avec `apt-file search libxyz.so.1`) ou exécuter `ldconfig`.

Pour compiler contre une bibliothèque, il faut les paquets **-dev** (`libssl-dev`, `zlib1g-dev`…), qui contiennent les fichiers d'en-tête `.h`.

## 3. Make

```make
CC      = gcc
CFLAGS  = -Wall -Wextra -O2
OBJ     = main.o util.o

prog: $(OBJ)
	$(CC) $(CFLAGS) -o $@ $^ -lm

%.o: %.c
	$(CC) $(CFLAGS) -c $<

clean:
	rm -f prog $(OBJ)
.PHONY: clean
```
Variables automatiques : `$@` désigne la cible, `$^` toutes les dépendances, `$<` la première dépendance. `make -j$(nproc)` compile en parallèle.

## 4. Compiler un logiciel depuis ses sources

### Le schéma classique (autotools)
```bash
sudo apt build-dep <paquet>      # dépendances de compilation d'un paquet Ubuntu (activez deb-src)
tar xf logiciel-1.2.tar.gz && cd logiciel-1.2
less README INSTALL
./configure --prefix=$HOME/.local        # installation dans votre dossier : pas besoin de sudo
make -j"$(nproc)"
make check                               # tests, s'ils existent
make install
```
### CMake (le plus courant aujourd'hui)
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$HOME/.local
cmake --build build -j
cmake --install build
```
### Meson et Ninja
```bash
meson setup build && ninja -C build && ninja -C build install
```
N'oubliez pas d'ajouter `export PATH="$HOME/.local/bin:$PATH"` dans `~/.profile`.

## 5. Déboguer

```bash
gcc -g -O0 -o prog prog.c            # -g ajoute les symboles de débogage
gdb ./prog
```
| Commande gdb | Action |
|--------------|--------|
| `run arg1` | lancer le programme |
| `break main` / `break fichier.c:42` | point d'arrêt |
| `next` / `step` | ligne suivante / entrer dans la fonction |
| `print x` / `display x` | afficher une variable |
| `bt` | pile d'appels, la première chose à regarder après un plantage |
| `continue`, `finish`, `quit` | continuer, sortir de la fonction, quitter |

```bash
valgrind --leak-check=full ./prog    # fuites mémoire, accès invalides
ulimit -c unlimited ; coredumpctl list ; coredumpctl gdb   # analyser un plantage après coup
```

## 6. Python côté système

```bash
python3 -m venv .venv && source .venv/bin/activate     # un environnement isolé par projet
pip install requests ; pip freeze > requirements.txt
deactivate
sudo apt install pipx && pipx install ruff             # outils en ligne de commande isolés
# uv : un gestionnaire Python ultra-rapide (venv + pip + versions de Python)
curl -LsSf https://astral.sh/uv/install.sh | less      # LISEZ le script avant de l'exécuter
uv venv ; uv pip install pandas ; uv run script.py
```
> Sous Ubuntu 24.04, `pip install` hors d'un environnement virtuel est **refusé** (protection PEP 668). C'est voulu : utilisez un venv ou pipx, jamais `--break-system-packages`.

## 7. Autres langages

| Langage | Installation | Commandes |
|---------|--------------|-----------|
| Rust | `curl https://sh.rustup.rs -sSf \| sh` (lisez-le d'abord) | `cargo new p && cargo run` |
| Go | `sudo snap install go --classic` | `go mod init p && go run .` |
| Node.js | nvm, ou `sudo snap install node --classic` | `npm init -y` |
| Java | `sudo apt install openjdk-21-jdk` | `javac`, `java` |

## 8. Git en profondeur

```bash
git log --oneline --graph --all --decorate
git switch -c fonctionnalite ; git add -p        # ajouter morceau par morceau
git commit --amend                               # corriger le dernier commit (s'il n'est pas encore poussé)
git rebase -i HEAD~3                             # réécrire l'historique local (non poussé)
git merge fonctionnalite                         # en cas de conflit : éditer les fichiers, git add, git commit
git bisect start ; git bisect bad ; git bisect good v1.0   # trouver le commit qui a introduit un bug
git reflog                                       # « filet de sécurité » : retrouver un commit perdu
git tag -a v1.0 -m "version 1.0" ; git push --tags
git blame fichier ; git show <commit>
git worktree add ../correctif correctif          # deux branches ouvertes en même temps
```

## 9. Créer son propre paquet .deb (simple)

```bash
mkdir -p monoutil_1.0_all/{DEBIAN,usr/local/bin}
cp monoutil.sh monoutil_1.0_all/usr/local/bin/monoutil && chmod 755 monoutil_1.0_all/usr/local/bin/monoutil
cat > monoutil_1.0_all/DEBIAN/control <<'EOF'
Package: monoutil
Version: 1.0
Architecture: all
Maintainer: Votre Nom <vous@exemple.org>
Depends: bash, curl
Description: Mon outil d'administration
EOF
dpkg-deb --build --root-owner-group monoutil_1.0_all
sudo apt install ./monoutil_1.0_all.deb ; dpkg -L monoutil
```

## 10. Les pages de manuel du développeur

`man 2 open` (appels système), `man 3 printf` (fonctions de la bibliothèque C), `man 7 signal`, `man 7 socket`, `man 5 crontab`.

## Exercices A09

1. Écrivez un petit programme C qui compte les lignes d'un fichier (comme `wc -l`), compilez-le avec un Makefile et vérifiez-le avec valgrind.
2. Provoquez un plantage (pointeur NULL), puis trouvez la ligne fautive avec `gdb` et `bt`.
3. Compilez depuis les sources une version récente de `htop` ou de `jq` dans `~/.local`, et vérifiez avec `which`.
4. Utilisez `strace` et `ldd` pour expliquer pourquoi un binaire copié depuis une autre machine ne démarre pas.
5. Créez un paquet `.deb` pour un de vos scripts, installez-le puis désinstallez-le.
6. Simulez un bug introduit 10 commits plus tôt dans un dépôt Git, et trouvez-le avec `git bisect`.
