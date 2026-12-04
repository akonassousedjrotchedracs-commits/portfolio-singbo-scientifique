# Module 02 — Manipuler le texte : redirections, pipes, grep, sed, awk, regex, éditeurs

En bioinformatique, 80 % du travail consiste à manipuler des fichiers texte (FASTA, FASTQ, VCF, GFF, TSV). Ce module est **le plus rentable** de toute la formation.

## 1. Flux standards et redirections

Chaque programme dispose de trois flux :
- **stdin** (0) : l'entrée,
- **stdout** (1) : la sortie normale,
- **stderr** (2) : les erreurs.

```bash
commande > fichier        # stdout vers un fichier (écrase son contenu)
commande >> fichier       # ajoute à la fin du fichier
commande 2> erreurs.log   # stderr vers un fichier
commande > out.log 2>&1   # stdout ET stderr dans le même fichier
commande &> out.log       # même chose (raccourci propre à bash)
commande 2>/dev/null      # jeter les erreurs
commande < entree.txt     # lire stdin depuis un fichier
cat <<EOF > config.txt    # « here-document » : écrire plusieurs lignes
ligne 1
ligne 2
EOF
```

## 2. Pipes : la puissance d'Unix

Le pipe `|` envoie le stdout d'une commande dans le stdin de la suivante.

```bash
cat fichier | sort | uniq -c | sort -rn | head
ls -l /etc | grep conf | wc -l
history | grep ssh
```
`tee` écrit à la fois à l'écran et dans un fichier :
```bash
./analyse.sh 2>&1 | tee analyse.log
```

## 3. Les outils de base pour le texte

```bash
sort fichier                 # tri alphabétique
sort -n                      # tri numérique
sort -k2,2nr -t$'\t'         # trier sur la colonne 2, numérique, décroissant, séparateur tabulation
sort -u                      # trier et dédoublonner
uniq -c                      # compter les lignes identiques consécutives (après un sort !)
cut -f1,3 fichier.tsv        # colonnes 1 et 3 (la tabulation est le séparateur par défaut)
cut -d',' -f2 fichier.csv    # séparateur virgule
paste a.txt b.txt            # coller des fichiers côte à côte
tr 'a-z' 'A-Z'               # remplacer des caractères (ici, mettre en majuscules)
tr -d '\r'                   # supprimer les retours chariot Windows
rev ; tac                    # inverser chaque ligne ; inverser l'ordre des lignes
column -t -s$'\t' f.tsv      # aligner un tableau pour l'afficher
join -t$'\t' a.tsv b.tsv     # jointure de deux fichiers triés (comme en SQL)
comm -12 a.txt b.txt         # lignes communes à deux fichiers triés
diff a.txt b.txt ; diff -u a b
split -l 4000000 big.fq part_  # découper un fichier tous les 4 millions de lignes
```

### Exemple bioinfo : le complément inverse d'une séquence
```bash
echo "ATGCGTAA" | rev | tr 'ACGT' 'TGCA'     # → TTACGCAT
```

## 4. Expressions régulières (regex)

| Motif | Signification |
|-------|---------------|
| `.` | n'importe quel caractère |
| `^` / `$` | début / fin de ligne |
| `*` | 0 fois ou plus |
| `+` | 1 fois ou plus (regex étendue) |
| `?` | 0 ou 1 fois (étendue) |
| `{n,m}` | entre n et m fois (étendue) |
| `[ACGT]` | un caractère parmi la liste |
| `[^ACGT]` | n'importe quel caractère sauf ceux-là |
| `\b` | limite de mot |
| `(a\|b)` | alternative (étendue : `(a|b)`) |
| `\d`, `\w`, `\s` | chiffre, caractère de mot, espace (avec `grep -P`, la syntaxe Perl) |

Les regex « étendues » s'activent avec `grep -E`, `sed -E` (awk les utilise par défaut).

## 5. grep : chercher des lignes

```bash
grep "motif" fichier
grep -i            # ignorer la casse
grep -v            # inverser : les lignes qui NE contiennent PAS le motif
grep -c            # compter les lignes correspondantes
grep -n            # afficher les numéros de ligne
grep -w            # mot entier
grep -o            # n'afficher que la partie trouvée
grep -r            # récursif dans les dossiers
grep -l            # n'afficher que les noms de fichiers
grep -A2 -B1       # 2 lignes après, 1 ligne avant
grep -E "ATG(...)*?(TAA|TAG|TGA)"   # regex étendue
grep -F -f ids.txt fichier          # chercher une liste de motifs fixes (très rapide)
```

### Exemples bioinfo
```bash
grep -c "^>" genome.fasta                    # nombre de séquences dans un FASTA
grep "^>" proteome.faa | head                # les en-têtes
grep -v "^#" variants.vcf | wc -l            # nombre de variants (sans l'en-tête)
grep -i "beta-lactamase" annotation.gff
zgrep -c "^@" reads.fastq.gz                 # ⚠️ trompeur : la ligne de qualité peut aussi commencer par @
echo $(( $(zcat reads.fastq.gz | wc -l) / 4 ))   # LA bonne façon de compter les lectures
```

## 6. sed : éditer un flux

```bash
sed 's/ancien/nouveau/' f        # remplace la 1re occurrence de chaque ligne
sed 's/ancien/nouveau/g' f       # toutes les occurrences
sed -i 's/foo/bar/g' f           # modifier le fichier en place
sed -i.bak 's/foo/bar/g' f       # modifier en place en gardant une sauvegarde
sed -n '10,20p' f                # afficher les lignes 10 à 20
sed '1d' f                       # supprimer la 1re ligne (un en-tête, par exemple)
sed '/^#/d' f                    # supprimer les commentaires
sed '/^$/d' f                    # supprimer les lignes vides
sed -E 's/^>([^ ]+).*/>\1/' f.fa # garder seulement l'identifiant dans les en-têtes FASTA
sed -n '2~4p' reads.fq           # 1 ligne sur 4 à partir de la 2e : les séquences d'un FASTQ
```

## 7. awk : un vrai langage pour les tableaux

awk lit ligne par ligne et découpe chaque ligne en champs : `$1`, `$2`… (`$0` = la ligne entière).
- `NR` : numéro de ligne,
- `NF` : nombre de champs,
- `FS` / `OFS` : séparateur d'entrée / de sortie.

```bash
awk '{print $1, $3}' f
awk -F'\t' 'BEGIN{OFS="\t"} {print $2, $1}' f.tsv
awk '$3 > 30' f                         # filtrer : colonne 3 > 30
awk 'NR > 1' f                          # sauter l'en-tête
awk '{s += $2} END {print s, s/NR}' f   # somme et moyenne
awk '{c[$1]++} END {for (k in c) print k, c[k]}' f   # compter par catégorie
awk 'length($0) > 100' f
```

### Exemples bioinfo avec awk
```bash
# Longueur de chaque séquence d'un FASTA (y compris sur plusieurs lignes)
awk '/^>/{if (id) print id, len; id=substr($1,2); len=0; next} {len += length($0)} END {print id, len}' genome.fa

# Taux de GC global
awk '!/^>/{s = s $0} END {n = gsub(/[GCgc]/, "", s); print n / (n + length(s))}' genome.fa
#  (gsub supprime les G/C et renvoie leur nombre ; length(s) donne ensuite le nombre de A/T restants)

# Mettre un FASTA multi-lignes sur une seule ligne par séquence
awk '/^>/{if (seq) print seq; print; seq=""; next} {seq = seq $0} END {print seq}' in.fa > out.fa

# FASTQ → FASTA
awk 'NR%4==1{print ">" substr($0,2)} NR%4==2{print}' reads.fq > reads.fa

# Lignes d'un GFF de type CDS sur le brin +
awk -F'\t' '$3=="CDS" && $7=="+"' annot.gff

# Variants de qualité supérieure à 30 dans un VCF
awk -F'\t' '/^#/ || $6 > 30' variants.vcf
```

> En pratique, pour les FASTA/FASTQ, on utilise **seqkit** (module 08), qui est plus rapide et plus sûr. Mais il faut savoir le faire avec awk, ne serait-ce que pour comprendre.

## 8. xargs et parallel

```bash
find . -name "*.fastq" | xargs gzip                        # passer les résultats en arguments
find . -name "*.fq" -print0 | xargs -0 -P 4 -n 1 gzip      # 4 en parallèle, robuste aux espaces
ls *.fastq.gz | parallel -j 8 'fastqc {}'                  # GNU parallel (sudo apt install parallel)
parallel -j4 'echo {1} {2}' ::: A B ::: 1 2                # produit cartésien
```

## 9. Éditeurs de texte

### nano (simple)
`nano fichier` → `Ctrl+O` pour sauvegarder, `Ctrl+X` pour quitter, `Ctrl+W` pour chercher.

### vim (incontournable sur les serveurs)
vim fonctionne avec des **modes** : *Normal* (navigation et commandes), *Insertion*, *Visuel*, *Commande* (`:`).

| Touches | Action |
|---------|--------|
| `i`, `a`, `o` | Passer en insertion (avant, après, nouvelle ligne) |
| `Échap` | Revenir au mode Normal |
| `:w` / `:q` / `:wq` / `:q!` | Sauver / quitter / sauver et quitter / quitter sans sauver |
| `h j k l` | Gauche, bas, haut, droite |
| `w` / `b` | Mot suivant / précédent |
| `0` / `$` | Début / fin de ligne |
| `gg` / `G` | Début / fin du fichier |
| `dd` / `yy` / `p` | Couper / copier la ligne / coller |
| `u` / `Ctrl+R` | Annuler / rétablir |
| `/motif`, `n` | Chercher, occurrence suivante |
| `:%s/a/b/g` | Remplacer partout |
| `v`, `V`, `Ctrl+V` | Sélection par caractère, par ligne, en bloc |
| `:set number` | Afficher les numéros de ligne |

Apprenez-le avec `vimtutor` (30 minutes) : c'est le meilleur investissement possible.

Un `~/.vimrc` minimal :
```vim
syntax on
set number relativenumber
set tabstop=4 shiftwidth=4 expandtab
set incsearch hlsearch ignorecase smartcase
```

### VS Code
Pour les gros projets, installez VS Code avec l'extension **Remote - SSH** (ou **WSL**) : vous éditez à distance sur le serveur comme si c'était en local.

## Exercices du module 02

Préparez d'abord un petit FASTA de test :
```bash
cat > test.fa <<'EOF'
>seq1 Escherichia coli blaTEM-1
ATGAGTATTCAACATTTCCGTGTCGCCCTTATTCCC
TTTTTTGCGGCATTTTGCCTTCCTGTTTTTGCT
>seq2 Klebsiella pneumoniae blaKPC-2
ATGTCACTGTATCGCCGTCTAGTTCTGCTGTCTTG
>seq3 Escherichia coli gyrA
ATGAGCGACCTTGCGAGAGAAATTACACCGGTCAAC
EOF
```
1. Comptez le nombre de séquences.
2. Extrayez la liste des espèces (les 2e et 3e mots de l'en-tête), sans doublons.
3. Calculez la longueur de chaque séquence.
4. Ne gardez que les séquences d'*E. coli* (indice : linéarisez d'abord, puis utilisez `grep -A1`).
5. Remplacez tous les en-têtes par `>ID_numéro` (`>ID_1`, `>ID_2`…) avec awk.
6. Dans `/var/log/auth.log` (ou avec `journalctl -u ssh`), comptez les tentatives de connexion SSH échouées par adresse IP et affichez le top 10.
7. Faites tout le tutoriel `vimtutor`.

<details><summary>Solutions</summary>

```bash
grep -c '^>' test.fa
grep '^>' test.fa | cut -d' ' -f2,3 | sort -u
awk '/^>/{if (id) print id, l; id=$1; l=0; next} {l += length} END {print id, l}' test.fa
awk '/^>/{if (s) print s; print; s=""; next} {s = s $0} END {print s}' test.fa | grep -A1 --no-group-separator "Escherichia"
awk '/^>/{print ">ID_" ++i; next} 1' test.fa
sudo grep "Failed password" /var/log/auth.log | grep -oE 'from [0-9.]+' | awk '{print $2}' | sort | uniq -c | sort -rn | head
```
</details>
