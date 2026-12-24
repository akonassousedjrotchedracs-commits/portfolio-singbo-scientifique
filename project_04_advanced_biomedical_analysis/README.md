# Projet 08 — Estimation des proportions de résistance et quantification de leur incertitude statistique

Calcul de proportions descriptives et d’intervalles de Wilson à 95 % sur six groupes synthétiques (n=50 chacun). Les intervalles illustrent l’incertitude des proportions calculées sur des effectifs synthétiques de démonstration. Ils décrivent l’incertitude de chaque estimation ; ils ne constituent pas, à eux seuls, un test statistique de différence entre groupes. Aucune interprétation clinique n’est possible.

## Reproduire

Prérequis : Python 3, aucune dépendance externe. Depuis ce dossier :

```powershell
python scripts/reproduce.py
```

## Fichiers

- [Fiche détaillée](index.html)
- [Script Python](scripts/reproduce.py) · [données synthétiques](data/DEMO_SYNTHETIC_wilson.csv)
- [Estimations CSV](results/amr_estimates_with_wilson_ci.csv) · [audit JSON](results/data_quality_audit.json)
- [Graphique SVG](results/amr_wilson_intervals.svg)

[English version](README_EN.md)
