# B05 — De l'hypothèse à l'analyse : faire la science soi-même

> Quand on vous pose une question (ou que vous en posez une), vous devez pouvoir :
> la transformer en hypothèse testable, trouver les données, choisir les outils, analyser,
> tester statistiquement, interpréter avec prudence, puis rédiger.

## 1. La méthode en 10 étapes

| # | Étape | Question à se poser | Livrable |
|---|-------|---------------------|----------|
| 1 | **Question** | Qu'est-ce que je veux savoir exactement ? | une phrase |
| 2 | **État de l'art** | Qu'est-ce qui est déjà connu ? (PubMed, B04) | 5 à 10 références |
| 3 | **Hypothèse** | Quelle affirmation **testable** ? Quelle hypothèse nulle (H0) ? | H0 et H1 |
| 4 | **Variables** | Que mesure-t-on ? Exposition, résultat, facteurs de confusion | une liste |
| 5 | **Données** | Lesquelles ? Les miennes ou des données publiques ? Combien ? Quels biais ? | un plan de données |
| 6 | **Méthodes** | Quels outils (modules 08 à 11), quels paramètres, quel test statistique ? | un plan d'analyse **écrit à l'avance** |
| 7 | **Pilote** | Est-ce que ça marche sur 2 ou 3 échantillons ? | des scripts testés |
| 8 | **Analyse complète** | Analyse reproductible (Git, environnements, Snakemake) | des résultats bruts |
| 9 | **Statistiques et interprétation** | Effet, incertitude, limites, explications alternatives | tableaux et figures |
| 10 | **Communication** | Rapport, article, poster | un document et un dépôt de code |

### Écrire une bonne hypothèse
- ❌ Trop vague : « Les bactéries de l'hôpital sont résistantes. »
- ✅ Testable : « Parmi les isolats de *K. pneumoniae* de l'hôpital X en 2025, la proportion de porteurs d'une carbapénémase est plus élevée en réanimation qu'en médecine générale. »
  - H0 : les proportions sont égales. H1 : elles sont différentes.
  - Variables : le service (exposition) et la présence d'une carbapénémase (résultat). Facteurs de confusion possibles : durée de séjour, antibiothérapie antérieure.

### Les types de questions et l'approche correspondante
| Type de question | Exemple | Approche |
|------------------|---------|----------|
| **Descriptive** | Quels ST et quels gènes AMR circulent ? | Pipeline module 09, puis tableaux de fréquences |
| **Comparative** | Plus de résistance en réanimation ? | Test de proportions, régression logistique |
| **Association génotype-phénotype** | La mutation gyrA S83L explique-t-elle la résistance à la ciprofloxacine ? | Tableau 2×2, test de Fisher, rapport de cotes (OR) |
| **Évolution dans le temps** | blaNDM augmente-t-il depuis 2015 ? | Test de tendance, régression |
| **Transmission** | Ces isolats forment-ils une épidémie ? | Distances en SNP, phylogénie, données épidémiologiques |
| **Évolution / origine** | D'où vient ce plasmide ? | Comparaison de plasmides, phylogénie, datation (BEAST) |

## 2. Les statistiques essentielles (avec R)

```bash
mamba create -n stats -y r-base r-tidyverse r-broom r-epitools
```

### Décrire
- Variables **catégorielles** : effectifs et pourcentages, **avec un intervalle de confiance** (IC à 95 %).
- Variables **quantitatives** : moyenne ± écart-type (si la distribution est normale), sinon médiane [écart interquartile].
```r
binom.test(23, 80)$conf.int        # IC à 95 % d'une proportion : 23 porteurs sur 80
summary(x) ; sd(x) ; IQR(x)
```

### Choisir le bon test
| Situation | Test |
|-----------|------|
| 2 proportions (grands effectifs) | χ² (`chisq.test`) |
| 2 proportions, petits effectifs (effectif attendu < 5) | **Fisher exact** (`fisher.test`) |
| Tendance d'une proportion dans le temps | `prop.trend.test`, ou régression logistique avec l'année |
| 2 moyennes, distribution normale | t de Student (`t.test`) |
| 2 groupes, non normal | **Wilcoxon / Mann-Whitney** (`wilcox.test`) |
| Plus de 2 groupes | ANOVA / Kruskal-Wallis |
| Plusieurs facteurs à la fois (contrôler les facteurs de confusion) | **Régression logistique** (`glm(..., family = binomial)`) ou linéaire |
| Corrélation | Pearson (relation linéaire), Spearman (relation monotone) |
| Beaucoup de tests (par exemple 500 gènes) | **Correction pour tests multiples** : `p.adjust(p, "BH")` (FDR) |

### Interpréter
- **p < 0,05** signifie : « si H0 était vraie, un résultat au moins aussi extrême serait rare ». Cela ne veut **pas** dire « l'effet est grand » ni « H1 est prouvée ».
- Donnez **toujours la taille de l'effet** (une différence de proportions, un OR, un RR) **avec son IC à 95 %**.
- **Corrélation n'est pas causalité.**
- **Puissance** : avec 15 isolats, on ne peut pas montrer grand-chose. Calculez l'effectif nécessaire **avant** l'étude avec `power.prop.test()`.
- **Biais** : de sélection (on ne séquence que les souches résistantes), de confusion, de classement, de publication.
- **Pseudo-réplication** : plusieurs isolats d'un même patient ou d'un même clone ne sont pas indépendants. Dédoublonnez ou modélisez-le.

## 3. Étude complète n°1 — Association génotype-phénotype

**Question :** la mutation GyrA S83L est-elle associée à la résistance à la ciprofloxacine chez *E. coli* ?

**H0 :** la proportion de souches résistantes est la même avec ou sans la mutation.

**Données :** vos génomes (ou des génomes publics avec phénotype, par exemple BV-BRC AMR phenotypes), plus un tableau des CMI.

```bash
# 1. Détecter les mutations ponctuelles pour chaque génome
for f in asm/*.fasta; do
  s=$(basename "$f" .fasta)
  amrfinder -n "$f" -O Escherichia --plus --name "$s" -o amr/"$s".tsv
done
# 2. Fusionner et repérer gyrA_S83L
head -1 amr/$(ls amr | head -1) > amr_tous.tsv
tail -q -n +2 amr/*.tsv >> amr_tous.tsv
awk -F'\t' 'NR > 1 && $0 ~ /gyrA_S83L/ {print $1}' amr_tous.tsv | sort -u > avec_S83L.txt
```
`phenotypes.tsv` : `echantillon<TAB>cipro_SIR` (S ou R, selon les seuils EUCAST).

```r
library(tidyverse); library(broom)
ph  <- read_tsv("phenotypes.tsv")
mut <- read_lines("avec_S83L.txt")
d <- ph |> mutate(S83L = echantillon %in% mut, resistant = cipro_SIR == "R")
t <- table(Mutation = d$S83L, Resistant = d$resistant); t
fisher.test(t)                      # p et rapport de cotes (OR) avec son IC à 95 %
# Sensibilité et valeur prédictive positive du marqueur
sens <- sum(d$S83L & d$resistant) / sum(d$resistant)
vpp  <- sum(d$S83L & d$resistant) / sum(d$S83L)
cat(sprintf("Sensibilité = %.2f ; VPP = %.2f\n", sens, vpp))
# Contrôler d'autres mécanismes (parC, qnr…) avec une régression logistique
# glm(resistant ~ S83L + parC_S80I + qnr, data = d, family = binomial) |> tidy(exponentiate = TRUE, conf.int = TRUE)
```
**Interprétation attendue :** un OR élevé avec un IC qui ne contient pas 1 indique une association forte. Analysez ensuite les **discordances** : des souches résistantes sans la mutation (un autre mécanisme ? qnr, efflux ?) et des souches sensibles avec la mutation (une seule mutation peut donner seulement une baisse de sensibilité ; les hauts niveaux de résistance exigent souvent gyrA **et** parC).

## 4. Étude complète n°2 — Investigation d'une épidémie (transmission)

**Question :** les 12 *K. pneumoniae* productrices de KPC isolées en réanimation entre mars et mai forment-elles une épidémie hospitalière ?

**H0 :** ce sont des introductions indépendantes (des souches non apparentées).

**Démarche :**
1. Réaliser le pipeline du module 09 : QC, assemblage, MLST, AMR, plasmides.
2. Si toutes les souches ont le **même ST** (par exemple ST147), c'est un premier argument, mais il ne suffit pas.
3. **Snippy** contre une référence de même ST, `snippy-core`, Gubbins (pour retirer la recombinaison), puis `snp-dists`.
4. **Seuil** : chez *K. pneumoniae*, moins d'environ 20 SNP sur le génome core suggère une transmission récente. Ce seuil dépend de l'espèce et de l'étude, et il faut le justifier par la littérature.
5. **Phylogénie** (IQ-TREE) annotée par date, service et chambre (iTOL ou Microreact).
6. **Croiser avec l'épidémiologie** : les patients se sont-ils chevauchés dans le temps et dans l'espace ? Ont-ils partagé un équipement ?
7. Vérifier si le **plasmide** porteur de *blaKPC* est identique (MOB-suite, comparaison des plasmides). Une épidémie **de plasmide** peut toucher des espèces différentes !

```bash
snp-dists -m core.aln > distances_longues.tsv        # format long : paire, distance
awk '$3 <= 20 && $1 != $2' distances_longues.tsv | sort -u | head
```
**Conclusion type :** « 9 isolats sur 12 sont séparés par moins de 15 SNP, partagent le ST147 et le même plasmide porteur de *blaKPC-2* ; leurs patients ont séjourné en réanimation sur une période qui se chevauche. Cela appuie l'hypothèse d'une transmission au sein du service. Les 3 autres isolats, éloignés de plus de 60 SNP, sont probablement des introductions indépendantes. » On signale alors l'équipe d'hygiène hospitalière.

> Rappel de prudence : la génomique **appuie** une hypothèse de transmission, elle ne la **prouve** pas seule. Il faut toujours la croiser avec l'enquête épidémiologique de terrain. Et une faible distance en SNP dit « compatible avec une transmission », pas « A a contaminé B » (le sens de la transmission n'est pas donné par l'arbre).

## 5. Étude complète n°3 — Description et tendance temporelle

**Question :** quelles carbapénémases circulent dans une région, et leur fréquence augmente-t-elle avec le temps ?

**Données :** le tableau téléchargé depuis NCBI Pathogen Detection ou ENA (module B04), filtré sur l'espèce, le pays et la période.

```r
library(tidyverse)
d <- read_tsv("pathogens_export.tsv") |>
  filter(!is.na(collection_date)) |>
  mutate(annee = as.integer(str_sub(collection_date, 1, 4)),
         carba = str_extract(AMR_genotypes, "bla(KPC|NDM|OXA-48|VIM|IMP)[^,]*"))

# Répartition des carbapénémases
d |> filter(!is.na(carba)) |> count(carba, sort = TRUE)

# Proportion d'isolats porteurs d'une carbapénémase, par année
tend <- d |> group_by(annee) |>
  summarise(n = n(), positifs = sum(!is.na(carba)), prop = positifs / n)
print(tend)

# Test de tendance
prop.trend.test(tend$positifs, tend$n)

ggplot(tend, aes(annee, prop)) + geom_line() + geom_point() +
  scale_y_continuous(labels = scales::percent) +
  labs(x = "Année", y = "Isolats porteurs d'une carbapénémase", title = "Tendance temporelle") +
  theme_minimal()
ggsave("tendance_carba.png", width = 8, height = 5, dpi = 300)
```
**Interprétation et limites :** une tendance croissante peut refléter une vraie augmentation **ou** un biais d'échantillonnage (on séquence de plus en plus, et surtout les cas problématiques). Dites-le explicitement : les données publiques ne sont **pas** un échantillon représentatif de la population.

## 6. Reproductibilité : la marque d'un travail sérieux

- **Tout dans Git** : le code, les métadonnées (pas les données lourdes), le plan d'analyse.
- **Environnements figés** (conda ou conteneurs, voir module 07) et versions des bases notées.
- **Un workflow** (Snakemake/Nextflow, module 11) qui régénère tout, des données brutes aux figures.
- **Un README** : la question, les données (numéros d'accession), comment relancer, les versions.
- **Un cahier de laboratoire électronique** daté (un simple fichier Markdown, ou un carnet Jupyter/Quarto).
- Déposer données et code (ENA + Zenodo, avec un DOI) : principes **FAIR**.

## 7. Rédiger : la structure IMRaD

| Section | Contenu |
|---------|---------|
| **Introduction** | Le contexte, le manque de connaissance, la question et l'hypothèse |
| **Méthodes** | Les échantillons, le séquençage, les outils **avec leurs versions et paramètres**, les statistiques. Assez précis pour être reproduit |
| **Résultats** | Les faits, avec des tableaux et des figures. Pas d'interprétation ici |
| **Discussion** | Ce que ça veut dire, la comparaison à la littérature, **les limites**, les perspectives |
| + | Résumé, disponibilité des données, contributions, financements, éthique, références |

Conseils : une figure doit se comprendre seule ; donnez toujours l'incertitude ; distinguez ce que vous montrez de ce que vous supposez ; citez vos sources et vos outils.

## Exercices B05

1. Pour une question qui vous intéresse, rédigez la fiche des 10 étapes (question, H0/H1, variables, données, plan d'analyse) **avant** toute analyse.
2. Réalisez l'étude n°1 (génotype-phénotype) sur un jeu de données (le vôtre, ou des génomes publics avec phénotype). Donnez l'OR, son IC à 95 %, la sensibilité et la VPP du marqueur, et analysez les discordances.
3. Réalisez l'étude n°3 sur un export de Pathogen Detection pour un pays, avec une figure et un test de tendance. Rédigez un paragraphe de limites.
4. Pour un jeu d'isolats, calculez les distances en SNP et proposez (avec prudence) des clusters de transmission, puis listez ce qu'il faudrait de plus pour confirmer.
5. Reprenez une étude publiée proche de votre sujet et refaites sa figure principale à partir des données publiques : c'est le meilleur entraînement.
6. Rédigez, pour l'une de vos analyses, une section « Méthodes » reproductible, avec les versions des outils et des bases.