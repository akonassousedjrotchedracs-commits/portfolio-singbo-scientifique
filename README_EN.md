# Akonassou Sèdjro Tchédrac Singbo · Scientific portfolio

**🌐 Website: [akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique](https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/)**

Health Action Inspector in Biomedical Analysis (IAS/ABM) in the laboratory of the Mother and Child University Hospital (CHU-MEL), Cotonou, Benin. In silico research in bacterial genomics with a team at INRS (Québec, Canada). Professional bachelor’s degree in Medical Biotechnology (ENSBBA–UNSTIM, 2024).

## Projects

### Research and real data

| | Project | Summary |
|---|---|---|
| 07 | Bacterial genomics research collaboration (INRS, ongoing) | Phylogenetics, genome curation and structural modelling; unpublished results are not detailed here. |
| 05 | [Bachelor’s thesis: inflammation and prostate dysfunction](project_05_memoire_soutenance_prostate/README_EN.md) | 81 patients, PSA, CRP and complete blood count; grade 17.67/20. |
| 06 | [Public health in Benin, 2000–2024](project_06_sante_publique/README.md) | Malaria, child mortality and vaccination from WHO, UNICEF and World Bank data (French). |
| 08 | [NDM and OXA-48 carbapenemases](project_08_carbapenemases/README.md) | 747 real NCBI sequences: phylogeny, public-deposit quality, association tests (French). |
| 09 | [Therapeutic need and regulatory availability of reserve antibiotics](project_09_acces_antibiotiques/README.md) | Cross-sectional analysis of 14 national essential medicines lists and of a national register of 8,884 marketing authorisations in West Africa; 1,029 products retained for the 40-molecule panel (French). |

### Technical demonstrations (synthetic data)

| | Project | Summary |
|---|---|---|
| 01 | [Clinical microbiology and susceptibility testing](project_01_antimicrobial_resistance/README_EN.md) | Traceable chain from S/I/R results to resistance proportions. |
| 02 | [Sequence quality control](project_02_bacterial_sequence/README_EN.md) | FASTA/FASTQ: GC content, ambiguous bases, Phred scores. |
| 03 | [SQL and ETL pipeline](project_03_sql_advanced/README_EN.md) | SQLite loading, anomaly log, traceability. |
| 04 | [Proportions and Wilson intervals](project_04_advanced_biomedical_analysis/README_EN.md) | Uncertainty around a resistance proportion. |

Projects 01–04 use synthetic data only: they do not represent patients or CHU-MEL activity. The thesis is presented as aggregated results only.

## Reproduce

```bash
pip install matplotlib numpy
python tools/make_figures.py                         # figures for projects 01-05
python project_06_sante_publique/scripts/analyse.py  # project 06
python -m unittest discover tests                    # automated tests
```

## Repository layout

- `project_0*/`: one folder per project (web page, scripts, data, results).
- `docs/`: detailed methodology, public-data workflow and references.
- `tools/`: figure generation. `tests/`: automated tests.
- Openly licensed laboratory photographs: credits in each `photos/CREDITS.md`.

## Cite and reuse

See [`CITATION.cff`](CITATION.cff) and [`LICENSE`](LICENSE).

**Contact:** [akonassousedjrotchedracs@gmail.com](mailto:akonassousedjrotchedracs@gmail.com) · [Version française](README.md)
