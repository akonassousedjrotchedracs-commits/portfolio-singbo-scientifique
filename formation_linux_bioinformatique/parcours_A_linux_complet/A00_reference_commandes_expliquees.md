# A00 — Référence : chaque commande expliquée (niveau expert)

> Ce module est le « pourquoi » derrière les autres. Pour chaque commande importante, vous trouverez :
> **Définition** (ce que c'est) · **Rôle** (ce que ça fait exactement) · **Syntaxe et options clés** ·
> **Contexte** (quand s'en servir) · **Pourquoi celle-ci et pas une autre** · **Pièges**.
>
> Lisez-le lentement. Une commande comprise vaut dix commandes copiées.

---

## Comment lire une commande (le modèle mental)

Une commande Unix est un **petit programme qui fait une seule chose**, lit un flux d'entrée et écrit un flux de sortie. La puissance ne vient pas d'une commande géante, mais de **l'assemblage** de petits outils par des `|` (pipes). C'est la *philosophie Unix*. Quand vous cherchez « comment faire X », la bonne question est : « quelle suite de petits outils transforme mon entrée en ma sortie ? »

Trois flux : **stdin** (entrée, 0), **stdout** (sortie, 1), **stderr** (erreurs, 2). Un **code de retour** (0 = succès) dit si ça a marché. Tout le reste en découle.

---

## 1. Se repérer et lire

### `ls` — lister le contenu d'un dossier
- **Définition.** Affiche les fichiers et dossiers.
- **Rôle exact.** Lit les entrées d'un dossier (nom → inode) et, avec `-l`, va chercher les métadonnées de chaque inode (droits, propriétaire, taille, date).
- **Options clés.** `-l` format long · `-a` fichiers cachés · `-h` tailles lisibles (Ko, Mo) · `-t` tri par date · `-S` tri par taille · `-r` ordre inverse · `-d` le dossier lui-même et non son contenu.
- **Contexte.** Premier réflexe pour « qu'y a-t-il ici ? » et « ce fichier a-t-il les bons droits / la bonne taille / la bonne date ? ».
- **Pourquoi `ls` et pas autre chose.** Pour explorer à l'œil. Mais dès que vous voulez **traiter** le résultat par un script, n'analysez **jamais** la sortie de `ls` (elle est faite pour les humains, les noms avec espaces la cassent) : utilisez `find` ou un glob (`for f in *.txt`).
- **Pièges.** `ls` trie et formate différemment selon les options et la locale ; sa sortie n'est pas un format stable. `ls -l` montre la taille **du fichier**, pas la place occupée sur le disque (voir `du`).

### `cd` / `pwd` — se déplacer
- **Définition.** `cd` change de dossier courant ; `pwd` affiche où vous êtes.
- **Rôle exact.** Ce sont des commandes **internes** au shell (pas des programmes) : elles modifient l'état du shell lui-même (`$PWD`, `$OLDPWD`).
- **Astuces.** `cd -` revient au dossier précédent · `cd` seul ramène à `~`.
- **Pourquoi interne.** Un programme externe ne **peut pas** changer le dossier de son parent (le shell) : d'où l'obligation que `cd` soit interne. C'est pour la même raison qu'un `cd` dans un sous-shell `( … )` ne vous déplace pas « vraiment ».

### `cat`, `less`, `head`, `tail` — afficher un fichier
- **`cat`** : affiche tout le fichier d'un coup (*conCATenate*). **Contexte** : petits fichiers, ou coller plusieurs fichiers (`cat a b > c`). **Piège** : sur un fichier de 10 Go, il inonde le terminal — utilisez `less`.
- **`less`** : affiche page par page, sans tout charger en mémoire. `/motif` cherche, `n` répète, `G` va à la fin, `q` quitte. **Pourquoi `less` et pas `more`** : `less` recule aussi (`b`), cherche, et ne charge pas tout. **Contexte** : lire un gros journal, explorer un fichier inconnu.
- **`head -n 20`** / **`tail -n 20`** : début / fin. **`tail -f`** suit en **temps réel** (indispensable pour regarder un journal pendant qu'un service tourne). **`tail -F`** survit à la rotation du fichier.
- **Pourquoi se limiter au début/fin.** Pour inspecter la structure d'un fichier (en-tête) ou les derniers événements (erreurs récentes) sans tout lire.

### `man`, `--help`, `tldr`, `apropos` — l'aide (la compétence n°1)
- **`man commande`** : le manuel complet et faisant autorité. Sections : 1 commandes, 5 formats de fichiers, 8 admin. `man 5 crontab` ≠ `man 1 crontab`. Dans `man`, allez à `EXAMPLES` avec `/EXAMPLES`.
- **`commande --help`** : rappel court, immédiat.
- **`tldr commande`** : uniquement des **exemples concrets** (à installer). **Pourquoi** : `man` explique tout mais noie le débutant ; `tldr` montre les 5 usages réels.
- **`apropos mot`** / `man -k` : « je ne connais pas le nom de la commande » → cherche par mot-clé.
- **Règle d'expert.** Devant une erreur ou un doute : message d'erreur en entier → `man` (section EXAMPLES) → doc officielle → forums. Dans cet ordre.

---

## 2. Manipuler fichiers et dossiers

### `cp`, `mv`, `rm` — copier, déplacer, supprimer
- **`cp`** copie. `-r` récursif (dossiers), `-a` « archive » (conserve droits, dates, liens — le bon choix pour une vraie copie fidèle), `-i` demande avant d'écraser, `-u` copie seulement si plus récent.
- **`mv`** déplace **et** renomme (c'est la même opération : changer le chemin). Sur le même système de fichiers, c'est instantané (on ne déplace que l'entrée de dossier) ; entre deux disques, c'est une copie puis une suppression.
- **`rm`** supprime. `-r` dossiers, `-f` sans confirmation, `-i` avec confirmation. **Il n'y a pas de corbeille.**
- **Pourquoi `cp -a` et pas `cp -r`.** `-r` copie le contenu mais peut perdre les droits, les dates et les liens symboliques ; `-a` préserve tout — essentiel pour une sauvegarde ou un déploiement.
- **Pièges mortels.** `rm -rf /chemin/$VAR/` : si `$VAR` est vide, vous visez `/`. Toujours : `ls` la cible d'abord, utiliser `set -u` dans les scripts, et préférer `rm -rf -- "$dir"/` avec `$dir` vérifié. Sur un serveur, pensez `trash-cli` (une vraie corbeille) pour l'interactif.

### `mkdir`, `touch`, `ln`
- **`mkdir -p a/b/c`** : crée toute l'arborescence d'un coup, sans erreur si elle existe déjà. **Pourquoi `-p`** : rend le script *idempotent* (relançable sans casse).
- **`touch f`** : crée un fichier vide, ou **met à jour sa date** (utile comme marqueur « fait », par exemple en Make).
- **`ln -s cible lien`** : lien symbolique (un panneau indicateur vers un chemin). `ln cible dur` : lien dur (un deuxième nom pour le **même** inode). **Pourquoi symbolique le plus souvent** : il traverse les disques et pointe vers des dossiers ; le lien dur, non. Voir A03 pour le détail inode.

### `find` — le couteau suisse de la recherche de fichiers
- **Définition.** Parcourt récursivement une arborescence et agit selon des critères.
- **Rôle exact.** Pour chaque fichier, teste des conditions (nom, type, taille, date, droits) et exécute une action (afficher, supprimer, lancer une commande).
- **Syntaxe.** `find POINT_DE_DÉPART  CRITÈRES  ACTION`.
  - Critères : `-name "*.log"` (`-iname` insensible à la casse), `-type f|d|l`, `-size +1G`, `-mtime -7` (modifié il y a moins de 7 jours), `-user alice`, `-perm -4000`, `-empty`, `-newer ref`.
  - Actions : `-print` (défaut), `-delete`, `-exec cmd {} \;` (une exécution par fichier) ou `-exec cmd {} +` (regroupe, bien plus rapide).
- **Contexte.** Nettoyage, audit de sécurité, traitement par lots, « où est ce fichier ? ».
- **Pourquoi `find` et pas `ls` + grep.** `find` descend dans l'arborescence, filtre sur des métadonnées et agit — ce que `ls` ne sait pas faire. Et il gère proprement les noms avec espaces avec `-print0`.
- **Pièges.** `-exec ... \;` lance la commande N fois (lent) ; préférez `+`. Pour passer à `xargs` sans danger : `find … -print0 | xargs -0`. Pour la vitesse pure sur un index déjà construit, `locate`/`plocate` est plus rapide mais peut être périmé (`sudo updatedb`).

### `tar`, `gzip`/`zstd` — archiver et compresser
- **`tar`** regroupe plusieurs fichiers en **un seul** (une archive), sans forcément compresser. `-c` créer, `-x` extraire, `-t` lister, `-f` fichier, `-v` verbeux, `-z` gzip, `-J` xz, `--zstd` zstd.
- **Pourquoi séparer archivage et compression.** Historiquement, `tar` empaquette, un autre outil compresse. On combine : `tar -czf a.tgz dir/`.
- **Choisir le compresseur** : `gzip` rapide et universel ; `xz` compresse plus mais lent ; **`zstd`** offre le meilleur compromis moderne (rapide **et** compact, multi-cœur avec `-T0`). **Pourquoi zstd aujourd'hui** : il remplace avantageusement gzip pour les gros volumes.
- **Piège.** `tar -xf archive.tgz` extrait **dans le dossier courant** : placez-vous au bon endroit, ou utilisez `-C /cible`.

---

## 3. Le texte : le vrai pouvoir d'Unix

> En administration comme en bioinformatique, l'essentiel du travail est de transformer du texte. Ces cinq outils forment le socle.

### `grep` — filtrer des lignes
- **Définition.** Affiche les lignes qui correspondent à un motif (regex).
- **Rôle exact.** Lit ligne par ligne, teste le motif, imprime (ou non) la ligne.
- **Options clés.** `-i` ignore la casse · `-v` inverse (lignes qui **ne** correspondent **pas**) · `-c` compte · `-n` numéro de ligne · `-w` mot entier · `-o` n'affiche que la partie trouvée · `-r` récursif · `-l` noms de fichiers seulement · `-E` regex étendue · `-F` chaîne fixe (rapide) · `-f motifs.txt` une liste de motifs · `-A/-B/-C` contexte.
- **Contexte.** « Cette ligne existe-t-elle ? », filtrer un journal, compter des occurrences, extraire des identifiants.
- **Pourquoi `grep` et pas `sed`/`awk`.** Pour **sélectionner** des lignes, `grep` est le plus simple et le plus rapide. Dès qu'il faut **transformer** le contenu, passez à `sed` ; dès qu'il faut raisonner **par colonnes** ou calculer, passez à `awk`.
- **Pourquoi `-F` parfois.** Chercher une IP `192.168.1.1` : les `.` sont des métacaractères regex ; `-F` traite le motif littéralement et va plus vite (utile avec une grosse liste `-f`).
- **Pièges.** Sans `-w`, `grep cat` trouve aussi « concaténer ». `grep -r` suit des fichiers binaires (ajoutez `-I` pour les ignorer). `ripgrep` (`rg`) est un grep moderne bien plus rapide qui respecte `.gitignore`.

### `sed` — éditer un flux
- **Définition.** Éditeur « non interactif » : applique des transformations ligne par ligne.
- **Rôle exact.** Le plus courant : `s/motif/remplacement/flags` (substitution).
- **Options/usages clés.** `s/a/b/g` (toutes les occurrences de la ligne) · `-i` modifie **le fichier en place** · `-i.bak` en gardant une sauvegarde · `-n '10,20p'` affiche les lignes 10 à 20 · `'/^#/d'` supprime les commentaires · `-E` regex étendue · `\1` réutilise un groupe capturé.
- **Contexte.** Remplacer une valeur dans un fichier de config, nettoyer des en-têtes, extraire une plage de lignes, éditer des centaines de fichiers par script.
- **Pourquoi `sed -i` et pas ouvrir un éditeur.** Pour automatiser un changement identique sur beaucoup de fichiers, ou dans un script non interactif.
- **Pièges.** `-i` est **destructif** : testez d'abord sans `-i` (il affiche le résultat), puis utilisez `-i.bak`. La syntaxe `-i` diffère entre GNU (Linux) et BSD (macOS).

### `awk` — un langage pour les colonnes
- **Définition.** Mini-langage qui traite un fichier **ligne par ligne, champ par champ**.
- **Rôle exact.** Découpe chaque ligne en champs (`$1`, `$2`…, `$0` = ligne entière) et exécute `motif { action }`. Variables : `NR` (n° de ligne), `NF` (nb de champs), `FS`/`OFS` (séparateurs).
- **Usages clés.** `awk '{print $1,$3}'` · `awk -F'\t' '$3>30'` (filtre numérique) · `awk '{s+=$2} END{print s}'` (somme) · `awk '{c[$1]++} END{for(k in c) print k,c[k]}'` (compter par catégorie, un mini « GROUP BY »).
- **Contexte.** Tout fichier en colonnes : TSV, CSV, logs, et en bioinfo les formats VCF/GFF/BED. Calculs, filtres conditionnels, reformatage.
- **Pourquoi `awk` et pas `cut`.** `cut` extrait des colonnes, point. `awk` **raisonne** : conditions, calculs, mémoire (tableaux associatifs), plusieurs champs réordonnés. Pour « colonne 2 où colonne 3 > 30 et compter par colonne 1 », seul `awk` le fait simplement.
- **Pièges.** Le séparateur par défaut est « une suite d'espaces/tabulations » ; pour un TSV strict ou un CSV, précisez `-F'\t'` (et gérez les virgules dans les champs CSV avec un vrai outil comme `csvkit`/`csvtk`).

### `cut`, `sort`, `uniq`, `tr`, `wc` — la chaîne de montage
- **`cut -f1,3`** (TSV) / **`cut -d',' -f2`** (CSV) : extraire des colonnes. Simple et rapide ; incapable de réordonner (`cut -f3,1` sort quand même 1 puis 3).
- **`sort`** : trie. `-n` numérique (sinon « 10 » < « 2 » !), `-k2,2` sur la colonne 2, `-t$'\t'` séparateur, `-r` inverse, `-u` dédoublonne, `-h` tailles lisibles (`2K` < `1M`). **Pourquoi trier** : indispensable **avant** `uniq`, et pour les classements.
- **`uniq`** : fusionne les lignes identiques **consécutives** → **toujours `sort | uniq`**. `uniq -c` compte (le « combien de fois ? »). **Pourquoi pas `sort -u`** : `sort -u` dédoublonne mais ne **compte** pas ; pour compter, c'est `sort | uniq -c`.
- **`tr`** : remplace/supprime des caractères (`tr 'a-z' 'A-Z'`, `tr -d '\r'`). Travaille sur des **caractères**, pas des motifs.
- **`wc`** : compte lignes (`-l`), mots (`-w`), octets/caractères (`-c`/`-m`).
- **L'idiome à connaître par cœur** : `… | sort | uniq -c | sort -rn | head` = « classement des valeurs les plus fréquentes ». Vous l'utiliserez partout (top IP d'un log, top gènes, top erreurs).

### `|`, `>`, `>>`, `2>`, `tee` — brancher les flux
- **`|`** : la sortie de gauche devient l'entrée de droite. C'est **le** mécanisme central.
- **`>`** écrit (écrase) ; **`>>`** ajoute ; **`2>`** redirige les erreurs ; **`&>`** tout ; **`2>&1`** « les erreurs vont où va la sortie ».
- **`tee fichier`** : écrit à l'écran **et** dans un fichier (`… |& tee run.log` pour tout journaliser tout en voyant).
- **Pourquoi `2>&1` après `> f`.** L'ordre compte : `> f 2>&1` envoie sortie puis erreurs dans f ; `2>&1 > f` envoie les erreurs à l'ancien stdout (l'écran). C'est une source classique de bugs.

---

## 4. Processus et système (les commandes de décision)

### `ps`, `top`/`htop`, `pgrep` — voir les processus
- **`ps aux`** : photo instantanée de tous les processus (`a` tous, `u` format lisible, `x` sans terminal). `ps -ef --forest` montre l'arbre parent/enfant.
- **`top`** / **`htop`** : vue **vivante**, triée par CPU ou mémoire. `htop` est interactif (tuer, filtrer, trier à la souris). **Pourquoi htop** : lisibilité, actions directes.
- **`pgrep -a nom`** : trouver un PID par nom.
- **Contexte.** « Qu'est-ce qui consomme ? », « ce service tourne-t-il ? », « quel est le PID à tuer ? ».
- **Colonne décisive : STAT.** `R` tourne, `S` dort (normal), `D` attend le disque (ne peut être tué — signe d'un problème d'E/S), `Z` zombie (parent défaillant).

### `kill`, `pkill` — envoyer un signal
- **Définition.** `kill` envoie un **signal** à un processus (il ne « tue » pas forcément).
- **Signaux clés.** `TERM` (15, demande polie d'arrêt — le défaut), `KILL` (9, arrêt brutal non interceptable — **dernier recours**), `HUP` (1, souvent « recharge ta config »), `STOP`/`CONT` (suspendre/reprendre).
- **Pourquoi TERM avant KILL.** `TERM` laisse le programme fermer ses fichiers, finir ses écritures, nettoyer. `KILL` coupe net et peut corrompre des données. On n'utilise `-9` que si `-15` ne répond pas.
- **`pkill -f "python train.py"`** : tuer par motif de ligne de commande. **Piège** : `-f` peut viser trop large — vérifiez d'abord avec `pgrep -af`.

### `systemctl`, `journalctl` — services et journaux (systemd)
- **`systemctl`** pilote les **services** : `status`, `start`, `stop`, `restart`, `reload` (recharge sans couper), `enable --now` (démarrer maintenant **et** au boot), `disable`.
- **Pourquoi `enable` ≠ `start`.** `start` démarre maintenant ; `enable` fait démarrer au prochain boot. `enable --now` fait les deux. Confondre les deux est l'erreur n°1 des débutants (« j'ai démarré nginx mais après reboot il est mort »).
- **`journalctl`** lit les journaux centralisés de systemd : `-u ssh` (un service), `-f` (temps réel), `-p err` (erreurs), `-b` (ce boot), `--since "1 hour ago"`. **Pourquoi journalctl et pas `/var/log`** : journaux structurés, filtrables par service/priorité/temps, et liés aux unités.
- **Contexte.** Tout ce qui tourne en arrière-plan sur un serveur : web, base de données, vos propres scripts transformés en service.

### `df`, `du`, `free` — ressources
- **`df -h`** : place **libre par système de fichiers** (vue « disque »). `df -i` : inodes (on peut manquer d'inodes avec du disque libre !).
- **`du -sh *`** : place **occupée par chaque élément** (vue « dossier »). `du -xh --max-depth=1` + `sort -h` = « qui remplit ce dossier ? ». `ncdu` est la version interactive.
- **Pourquoi deux outils.** `df` regarde le système de fichiers globalement ; `du` additionne la taille des fichiers d'une arborescence. Un « disque plein » se diagnostique avec `df` puis se localise avec `du`/`ncdu`.
- **`free -h`** : mémoire. **La seule colonne qui compte** est `available` (réellement disponible). `buff/cache` est de la RAM utilisée comme cache, **libérable** : ce n'est pas « manquer de RAM ».

### `chmod`, `chown`, `sudo` — droits et privilèges
- **`chmod`** change les droits (r=4, w=2, x=1 ; `755` = rwxr-xr-x). `chmod u+x` ajoute juste l'exécution au propriétaire.
- **`chown alice:groupe f`** change propriétaire et groupe.
- **`sudo`** exécute **une** commande avec les droits de root. **Pourquoi `sudo` et pas se connecter en root.** Principe du **moindre privilège** : on travaille en utilisateur normal (une faute de frappe ne détruit pas le système) et on n'élève les droits que pour l'action qui l'exige. Chaque `sudo` est aussi **journalisé** (traçabilité). `sudo -i` ouvre un shell root — à éviter sauf nécessité.
- **Pièges.** `chmod -R 777` « pour que ça marche » est une faille de sécurité, presque jamais la vraie solution : cherchez le bon propriétaire/groupe. `x` sur un **dossier** = « pouvoir y entrer », pas l'exécuter.

### `apt` — les logiciels (Ubuntu/Debian)
- **`apt update`** rafraîchit la **liste** des paquets disponibles ; **`apt upgrade`** installe les mises à jour ; **`full-upgrade`** accepte d'ajouter/retirer des dépendances si besoin.
- **Pourquoi `update` **avant** `upgrade`.** Sans `update`, `apt` travaille sur un catalogue périmé.
- `install`, `remove` (garde la config), `purge` (supprime aussi la config), `autoremove` (nettoie les dépendances orphelines), `search`, `show`.
- **Pourquoi pas `apt` pour la bioinfo.** `apt` fournit **une** version système-large ; en bioinfo il faut des versions précises et des environnements isolés → conda/mamba (module 07). Mélanger les deux crée des conflits.

---

## 5. La règle de décision : quel outil pour quoi ?

| Vous voulez… | Outil | Pourquoi pas l'autre |
|--------------|-------|----------------------|
| Sélectionner des lignes | `grep` | `awk` possible mais plus lourd |
| Remplacer du texte | `sed` | `grep` ne transforme pas |
| Raisonner par colonnes, calculer | `awk` | `cut` n'a ni condition ni calcul |
| Extraire des colonnes simples | `cut` | `awk` surdimensionné ici |
| Trier | `sort` | — |
| Compter les occurrences | `sort \| uniq -c` | `sort -u` ne compte pas |
| Trouver des fichiers | `find` | ne pas parser `ls` |
| Chercher dans des fichiers, vite | `rg`/`grep -r` | — |
| Copier fidèlement | `cp -a` / `rsync` | `cp -r` perd des métadonnées |
| Copier sur le réseau, reprenable | `rsync` | `scp` ne reprend pas |
| Voir un gros fichier | `less` | `cat` inonde le terminal |
| Suivre un journal vivant | `tail -f` / `journalctl -f` | — |
| Arrêter un processus | `kill -TERM` puis `-KILL` | `-9` d'emblée corrompt |
| Place libre vs qui remplit | `df` puis `du`/`ncdu` | ce ne sont pas les mêmes questions |

## Exercice de synthèse A00

Pour chacune de ces phrases, dites **quel(s) outil(s)** et **pourquoi**, puis écrivez la commande :
1. « Les 10 adresses IP les plus fréquentes dans ce journal. »
2. « Remplacer `http:` par `https:` dans 200 fichiers de config, en gardant une sauvegarde. »
3. « Tous les `.fastq` de plus de 1 Go modifiés cette semaine, puis les compresser. »
4. « La moyenne de la 3ᵉ colonne d'un TSV, en ignorant l'en-tête. »
5. « Pourquoi le disque `/` est plein, et libérer sans rien casser. »
6. « Ce service redémarre-t-il tout seul après un reboot ? Comment m'en assurer ? »

(Chaque réponse se construit avec les règles de la table ci-dessus. C'est **ce raisonnement**, pas la mémoire des options, qui fait l'expert.)
