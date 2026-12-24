# Statut des fichiers de résultats

Ce répertoire contient trois générations successives d'analyses, produites par
trois scripts distincts et conservées intégralement. Aucune n'est supprimée : la
comparaison entre elles est l'un des résultats du travail, puisqu'elle montre ce
que la correction de la redondance des dépôts change aux conclusions.

Le lecteur doit pouvoir distinguer sans ambiguïté le test retenu des analyses qui
l'ont précédé. Ce document donne ce statut, fichier par fichier.

## Résultats retenus

Ce sont les valeurs publiées dans la fiche et dans le README du projet.

| Fichier | Produit par | Contenu |
|---|---|---|
| `robustesse_lots.json` | `robustesse.py` | Test retenu. Permutation du label de région au niveau des lots de soumission, 20 000 tirages, toutes les séquences conservées. `p = 0,01075` pour NDM, `p = 0,0821` pour OXA-48-like. |
| `../data/nomenclature.csv` | `approfondir.py` | Les 747 séquences retenues, famille, protéotype, variante d'annotation, variante du catalogue de référence et identité à l'allèle le plus proche. 533 NDM et 214 OXA-48-like. |
| `synthese_approfondie.json` | `approfondir.py` | Effectifs de référence : 747 séquences, 304 lots de soumission, 278 observations par lot, 236 observations par protéotype × pays × année. |
| `qualite_metadonnees.csv`, `conflits_annotation.csv`, `hors_perimetre.csv` | `approfondir.py` | Complétude des métadonnées, désaccords d'étiquetage entre dépôts, séquences écartées du périmètre. |
| `densite_depots.json` | `densite.py` | Densité de dépôt rapportée à la population couverte. |
| `phylogenie.json`, `phylogenie_adn.json` | `phylogenie.py`, `phylo_nucleotides.py` | Paramètres et soutien des rééchantillonnages, protéines puis ADN. |
| `soutien_branches_*.csv`, `soutien_adn_*.csv`, `arbre_*.newick`, `alignement_*.fasta`, `phylogenie*.json` | `phylogenie.py`, `phylo_nucleotides.py`, `arbre_ml.py` | Alignements, arbres et soutien des branches sur 100 rééchantillonnages, protéines puis ADN. |

## Analyses de sensibilité, conservées pour comparaison

Ces tests restent publiés dans la fiche, dans le même tableau que le test retenu.
Ils ne portent pas la conclusion : ils montrent la perte de puissance que provoque
le dégroupage, qui écarte jusqu'à 80 % des observations.

| Fichier | Produit par | Statut |
|---|---|---|
| `tests_par_unite.csv` | `approfondir.py` | Tests par unité d'analyse : séquence, protéotype × pays × année, lot de soumission. Conservés pour comparaison avec le test retenu. |

## Première génération, remplacée

| Fichier | Produit par | Statut |
|---|---|---|
| `tests_association.csv` | `analyse.py` | Première génération. Tests d'association sans correction de la redondance des dépôts. Remplacés par `tests_par_unite.csv` puis par `robustesse_lots.json`. Conservés pour la traçabilité ; ne pas citer comme résultat. |
| `synthese.json` | `analyse.py` | Première génération des effectifs de synthèse. Les valeurs reprises dans la fiche proviennent de `synthese_approfondie.json`. |

## Figures

Les fichiers `fig_*.png` sont régénérés par les scripts ci-dessus. Chaque légende
publiée porte la période d'observation, la source, la nature des données et la
portée de ce que la figure permet de conclure.

Dernière vérification de ce document : 24 décembre 2026.
