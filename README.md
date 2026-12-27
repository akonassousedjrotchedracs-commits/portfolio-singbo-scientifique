# Akonassou Sèdjro Tchédrac Singbo · Portfolio scientifique

**🌐 Site : [akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique](https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/)**

Inspecteur d’actions sanitaires en analyse biomédicale (IAS/ABM) au laboratoire du CHU de la Mère et de l’Enfant-Lagune (CHU-MEL), Cotonou, Bénin. Recherche in silico en génomique bactérienne avec une équipe de l’INRS (Québec). Licence en Biotechnologie médicale (2021–2024), ENSBBA–UNSTIM, Dassa-Zoumè, Bénin.

## Projets

### Travaux de recherche — données réelles

| | Projet | En bref |
|---|---|---|
| 01 | [Génomique évolutive des transporteurs de manganèse chez les bactéries lactiques](project_07_genomique_evolutive/README.md) | Collaboration en cours avec une équipe de l'INRS (Québec) : phylogénomique, génomique comparative, criblage métagénomique et modélisation structurale. Travaux non publiés : la fiche expose la question, le cadre, les méthodes et l'avancement, sans résultat chiffré. |
| 02 | [Épidémiologie génomique des carbapénémases NDM et OXA-48-like](project_08_carbapenemases/README.md) | 747 séquences du NCBI et 955 enregistrements génomiques longs : diversité allélique, contexte génétique, biais de représentativité. |
| 03 | [Mémoire : biomarqueurs inflammatoires et dysfonctionnement prostatique](project_05_memoire_soutenance_prostate/README.md) | 81 patients, PSA, CRP et NFS ; note 17,67/20. |
| 04 | [Santé publique au Bénin, 2000–2024](project_06_sante_publique/README.md) | Paludisme, mortalité des moins de cinq ans et couverture vaccinale sur données OMS, UNICEF et Banque mondiale. |
| 05 | [Prédire la résistance aux carbapénèmes depuis le génotype](project_11_ai_amr_intelligence/README.md) | 2 498 génomes de *Klebsiella pneumoniae* et leurs antibiogrammes de laboratoire (BV-BRC) : apprentissage automatique, représentations ESM-2, modèle génératif et interprétabilité, sous un découpage groupé par lignée clonale. |

### Démonstrations techniques et méthodologiques — données synthétiques

| | Projet | En bref |
|---|---|---|
| 06 | [Microbiologie clinique et antibiogramme](project_01_antimicrobial_resistance/README.md) | Chaîne traçable du résultat S/I/R à la proportion de résistance. |
| 07 | [Contrôle qualité de séquences](project_02_bacterial_sequence/README.md) | FASTA/FASTQ : contenu GC, bases ambiguës, scores Phred. |
| 08 | [SQL et pipeline ETL](project_03_sql_advanced/README.md) | Chargement SQLite, journal d’anomalies, traçabilité. |
| 09 | [Proportions et intervalles de Wilson](project_04_advanced_biomedical_analysis/README.md) | Incertitude autour d’une proportion de résistance. |

Les projets 06 à 09 utilisent uniquement des données synthétiques : ils ne représentent ni des patients ni l’activité du CHU-MEL. Le mémoire n’est présenté que sous forme de résultats agrégés.

## Reproduire

```bash
pip install matplotlib numpy
python tools/make_figures.py                         # figures des projets 03 et 06 à 09
python project_06_sante_publique/scripts/analyse.py  # projet 04
python -m unittest discover tests                    # tests automatisés
```

## Organisation du dépôt

- `project_0*/` : une fiche par projet (page web, scripts, données, résultats).
- `docs/` : méthodologie détaillée, procédure pour les données publiques et références.
- `tools/` : génération des figures. `tests/` : tests automatisés.
- [`ETAT_ACTUEL.md`](ETAT_ACTUEL.md) : état vérifié du dépôt, daté. Document de référence.
- [`docs/INVENTAIRE_FIGURES.md`](docs/INVENTAIRE_FIGURES.md) : provenance de chaque figure.
- Photographies de laboratoire sous licence libre : crédits dans chaque dossier `photos/CREDITS.md`.

## Citer et réutiliser

Voir [`CITATION.cff`](CITATION.cff) (bouton « Cite this repository ») et [`LICENSE`](LICENSE).

**Contact :** [akonassousedjrotchedracs@gmail.com](mailto:akonassousedjrotchedracs@gmail.com) · [LinkedIn](https://www.linkedin.com/in/akonassou-tchedrac-singbo-1740ab390) · [English version](README_EN.md)
