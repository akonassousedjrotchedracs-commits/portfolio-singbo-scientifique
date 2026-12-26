# Projet 06 — Contrôle qualité de séquences bactériennes

Contrôle exploratoire de trois séquences FASTA synthétiques : longueur, fraction GC, bases ambiguës et recherche simple d'ORF sur le brin avant. Aucun résultat n'identifie un organisme ou n'annote un gène.

## Objectif

Contrôler la qualité de séquences avant analyse : montrer quels indicateurs se calculent sur un fichier brut, et ce qu'ils permettent ou non de conclure.

## Données et méthode

- **Données** : trois séquences FASTA et un jeu FASTQ, entièrement synthétiques, inclus dans le dépôt. Elles ne proviennent d'aucun séquençage réel.
- **Indicateurs FASTA** : longueur en paires de bases, fraction GC, nombre et proportion de bases ambiguës, plus long cadre de lecture ouvert simple sur le brin avant.
- **Indicateurs FASTQ** : scores Phred+33, proportions Q20 et Q30, par lecture puis par cycle.
- **Outils** : Python 3, bibliothèque standard uniquement.

## Reproduire

Prérequis : Python 3, aucune dépendance externe. Depuis ce dossier :

```bash
python3 scripts/reproduce.py
python3 scripts/reproduce_fastq_qc.py
```

Les entrées étant versionnées et aucune dépendance externe n'intervenant, l'exécution rend des valeurs identiques à celles publiées.

## Limites

- Un cadre de lecture ouvert n'est pas une preuve de fonction : la recherche d'ORF est un repérage de motif, pas une annotation.
- Le jeu FASTQ ne compte que trois lectures artificielles, sans calibration instrumentale, sans adaptateur, sans contrôle de contamination ni de couverture.
- Pour de vraies données de séquençage, employer un outil validé tel que FastQC ou MultiQC, conserver les fichiers bruts et documenter le séquenceur et la librairie.
- Aucun résultat de ce projet n'identifie une espèce, ne valide un assemblage ni n'annote un gène.

## Fichiers

- [Fiche détaillée](index.html)
- [Script Python](scripts/reproduce.py) · [entrée FASTA synthétique](data/DEMO_SYNTHETIC_sequences.fasta)
- [Script FASTQ](scripts/reproduce_fastq_qc.py)
- [Résultats CSV](results/sequence_qc.csv) · [résumé JSON](results/sequence_qc_summary.json)
- [Graphique SVG](results/sequence_qc_overview.svg)

[English version](README_EN.md)
