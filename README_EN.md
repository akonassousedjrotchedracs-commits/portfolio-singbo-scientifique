# Akonassou Sèdjro Tchédrac Singbo · Scientific portfolio

**🌐 Website: [akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique](https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/)**

Health Action Inspector in Biomedical Analysis (IAS/ABM) in the laboratory of the Mother and Child University Hospital (CHU-MEL), Cotonou, Benin. In silico research in bacterial genomics with a team at INRS (Québec, Canada). Bachelor’s degree in Medical Biotechnology (2021–2024), ENSBBA–UNSTIM, Dassa-Zoumè, Benin.

## Projects

### Research work — real data

| | Project | Summary |
|---|---|---|
| 01 | [Evolutionary genomics of manganese transporters in lactic acid bacteria](project_07_genomique_evolutive/README_EN.md) | Ongoing collaboration with a team at INRS (Québec): phylogenomics, comparative genomics, metagenomic screening and structural modelling. Unpublished work: the page sets out the question, the framework, the methods and the progress, with no numerical result. Project page in French. |
| 02 | [Genomic epidemiology of NDM and OXA-48-like carbapenemases](project_08_carbapenemases/README_EN.md) | 747 NCBI sequences and 955 long genomic records: allelic diversity, genetic context, representativeness bias. Project page in French. |
| 03 | [Therapeutic need and regulatory availability of reserve antibiotics](project_09_acces_antibiotiques/README_EN.md) | Cross-sectional analysis of 14 national essential medicines lists and of a national register of 8,884 marketing authorisations in West Africa; 1,029 products retained for the 40-molecule panel. Project page in French. |
| 04 | [Bachelor’s thesis: inflammatory biomarkers and prostate dysfunction](project_05_memoire_soutenance_prostate/README_EN.md) | 81 patients, PSA, CRP and complete blood count; grade 17.67/20. |
| 05 | [Public health in Benin, 2000–2024](project_06_sante_publique/README_EN.md) | Malaria, child mortality and vaccination coverage, from estimates produced by WHO, the UN IGME and WHO/UNICEF (WUENIC) and distributed through the World Bank API. Project page in French. |

### Technical and methodological demonstrations — synthetic data

| | Project | Summary |
|---|---|---|
| 06 | [Clinical microbiology and susceptibility testing](project_01_antimicrobial_resistance/README_EN.md) | Traceable chain from S/I/R results to resistance proportions. |
| 07 | [Sequence quality control](project_02_bacterial_sequence/README_EN.md) | FASTA/FASTQ: GC content, ambiguous bases, Phred scores. |
| 08 | [SQL and ETL pipeline](project_03_sql_advanced/README_EN.md) | SQLite loading, anomaly log, traceability. |
| 09 | [Proportions and Wilson intervals](project_04_advanced_biomedical_analysis/README_EN.md) | Uncertainty around a resistance proportion. |

Projects 06–09 use synthetic data only: they do not represent patients or CHU-MEL activity. The thesis is presented as aggregated results only.

## Reproduce

```bash
pip install matplotlib numpy
python tools/make_figures.py                         # figures for projects 04 and 06-09
python project_06_sante_publique/scripts/analyse.py  # project 05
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
