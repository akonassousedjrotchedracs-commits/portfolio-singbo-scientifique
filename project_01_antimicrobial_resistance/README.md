# Projet 05 — Résistance aux antimicrobiens

Démonstration descriptive sur 100 observations synthétiques réparties sur dix couples organisme–antibiotique (10 résultats par couple). Les valeurs illustrent le calcul et ne sont pas représentatives.

## Objectif

Construire une chaîne traçable du résultat d'antibiogramme à la proportion de résistance : montrer comment une suite de résultats S/I/R devient un pourcentage, et quelle incertitude accompagne ce pourcentage.

## Données et méthode

- **Données** : 100 observations entièrement synthétiques, produites par le script du projet à graine fixe. Elles ne proviennent d'aucun patient ni d'aucun laboratoire, et ne sont associées à aucune période d'observation.
- **Structure** : dix couples organisme–antibiotique, dix observations chacun, catégorisées en sensible, intermédiaire ou résistant.
- **Calcul** : pour chaque couple, proportion de résultats R sur le total, puis intervalle de confiance à 95 % par la méthode de Wilson. Cette méthode est retenue parce qu'elle reste valide sur de petits effectifs, là où l'approximation normale échoue.
- **Outils** : Python 3, bibliothèque standard uniquement.

## Reproduire

Prérequis : Python 3, aucune dépendance externe. Depuis ce dossier :

```bash
python3 scripts/reproduce.py
```

Le script relit les observations incluses et reconstruit les résumés CSV et le graphique SVG. La graine étant fixe et aucune dépendance externe n'intervenant, l'exécution rend des valeurs identiques à celles publiées.

## Limites

- Les données sont synthétiques et ne décrivent ni des patients ni une situation épidémiologique réelle.
- Chaque couple ne compte que dix observations : les intervalles de Wilson couvrent trente à cinquante points et se recouvrent tous. Aucun classement entre couples ne peut être tiré du tableau, et aucun test de comparaison n'y serait pertinent.
- La série ne contient ni contexte clinique, ni type de prélèvement, ni date, ni service, ni identifiant patient.
- La catégorie intermédiaire dépend du référentiel d'interprétation employé ; elle ne doit pas être fusionnée automatiquement avec S ou R.
- Ces résultats ne constituent pas une recommandation thérapeutique.

## Fichiers

- [Fiche détaillée](index.html)
- [Script Python](scripts/reproduce.py)
- [Observations synthétiques](results/amr_observations_synthetic_100.csv)
- [Résumé S/I/R](results/amr_summary.csv) · [effectifs par catégorie](results/result_counts.csv)
- [Graphique SVG](results/resistance_proportions.svg)

Le résumé porte les colonnes `resistant_ci95_low_pct` et `resistant_ci95_high_pct`, bornes de l'intervalle de Wilson à 95 %, calculées par `scripts/reproduce.py` avec la même fonction que le projet 08.

[English version](README_EN.md)
