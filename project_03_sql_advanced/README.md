# Projet 07 — Conception d’un pipeline de gestion, de validation et d’analyse de données microbiologiques par Python et SQL

Pipeline reproductible pour valider des observations synthétiques S/I/R, charger un modèle relationnel SQLite en mémoire, conserver les anomalies et produire les agrégations avec SQL. Aucune source clinique n’est utilisée.

La fixture principale contient 191 lignes valides et ne produit aucune anomalie dans son journal. Une fixture de test séparée, `data/TEST_FIXTURE_with_anomalies.csv`, vérifie les rejets de champs manquants, de catégorie invalide et de doublon; elle n’est pas mélangée aux données principales.

## Reproduire

Prérequis : Python 3 (module SQLite inclus dans les distributions standard courantes), aucune dépendance Python externe. Depuis ce dossier :

```powershell
python scripts/run_pipeline.py
```

## Fichiers

- [Fiche détaillée](index.html)
- [Pipeline Python](scripts/run_pipeline.py) · [requête SQL](sql/summary.sql)
- [Données synthétiques](data/DEMO_SYNTHETIC_amr_sql.csv)
- [Résumé CSV](results/sql_amr_summary.csv) · [audit CSV](results/data_quality_issues.csv)

Le journal d'anomalies publié ne contient que son en-tête, et cela ne signifie pas que le contrôle est
inactif : le jeu de démonstration de 191 observations a été construit sans défaut, de sorte qu'aucune ligne
n'est rejetée. Pour que le contrôle soit vérifiable, une fixture de cinq observations porte trois défauts
délibérés — valeur manquante, catégorie invalide et doublon. La commande suivante la traite et produit
les trois lignes correspondantes :

```bash
python3 scripts/run_pipeline.py \
  --input data/TEST_FIXTURE_with_anomalies.csv \
  --output-dir /tmp/demo
# Loaded 2/5 synthetic rows; exported 2 SQL groups and 3 issue(s).
```
- [Manifeste](results/provenance_manifest.json) · [graphique SVG](results/sql_amr_summary.svg)

[English version](README_EN.md)
