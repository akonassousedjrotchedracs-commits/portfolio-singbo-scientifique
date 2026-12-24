# Detailed methodology and results — SINGBO portfolio

## Scope and traceability

This document summarizes the methods and outputs included in the public project folders. Reproduction scripts are included and use the Python standard library, except for projects 01 and 02, which require the external phylogenetics tools named on their pages.

The projects fall into two sets that must not be conflated. **Projects 06 to 09 use synthetic fixtures**: their results are computational outputs on a fixture, not clinical prevalence estimates or surveillance findings. **Projects 01 to 05 use real data**: aggregate results from a defended thesis (05), public indicators from international organisations (06), an ongoing research collaboration with no published result (07), public sequence repositories (08), public regulatory documents (09).

## Project 01 — Evolutionary genomics of manganese transporters

**Question.** How have manganese transporters evolved in lactic acid bacteria, and what does their distribution reveal about these bacteria's adaptation to their niche?

**Nature of the work.** Ongoing research collaboration with a team at INRS (Québec, Canada). **The work is unpublished and the page carries no numerical result.** It sets out the question, the framework, the methods used and the tasks completed.

**Methods used.** Phylogenomics, comparative genomics, metagenomic screening and structural modelling.

**Interpretation.** None. A page with no result allows no interpretation, and this is deliberate: publishing a partial result from an unfinished collaborative study would commit the team conducting it.

## Project 02 — Genomic epidemiology of NDM and OXA-48-like carbapenemases

**Question.** What do public sequence repositories establish about the allelic diversity, genetic context and distribution of NDM and OXA-48-like carbapenemases — and what do they not establish?

**Nature of the data.** Real public data, downloaded from the NCBI.

**Data chain.** 1,797 records downloaded; 1,138 retained after filtering for a single coding sequence of 700 to 900 base pairs; 747 retained after family assignment — 533 for NDM and 214 for OXA-48-like, with 391 records out of scope. Separately, 955 long genomic records carry the same alleles: 885 for NDM, of which 707 plasmids and 178 contigs, and 70 for OXA-48-like, of which 52 plasmids, 1 chromosome and 17 contigs.

**Nomenclature.** Of the 747 sequences, 687 carry an exact depositor annotation, i.e. 92.0%. Two annotations are corrected and two unnamed sequences receive a name from the reference catalogue, which brings to 691, i.e. 92.5%, the share of names established exactly. Thirteen complete proteins remain without an exact match in the catalogue.

**Association tests.** Four treatments of the variant–region association are published. The first three appear in `results/tests_par_unite.csv`, the fourth in `results/robustesse_lots.json`. Without correction: 371 sequences, χ² = 73.68, p = 3.8 × 10⁻¹⁵, Cramér's V = 0.446. By proteotype × country × year: 34 sequences, χ² = 2.78, p = 0.249, V = 0.286. One sequence per submission batch: 69 sequences, χ² = 7.91, p = 0.048, V = 0.338. Permutation of the label between submission batches, 20,000 draws, seed 2027, over 60 batches: 371 sequences, χ² = 73.68, p = 0.01075 — rounded to 0.011 on the project page —, V = 0.446 (`results/robustesse_lots.json`). This last treatment is the one retained, announced in advance. For OXA-48-like, p = 0.0821: no association is established, and the page says so.

**Measured redundancy.** Intra-class correlation of 0.505 for NDM, design effect of 2.43, i.e. 219 effective observations out of 371; 0.975 for OXA-48-like, design effect of 2.73, i.e. 78.3 effective observations.

**Phylogeny.** LG + Γ model on proteins, codon-guided GTR + Γ on DNA, FastTree 2, 100 to 200 resamplings.

**Two sets of tests.** `scripts/analyse.py` tests on depositor annotations and produces `results/tests_association.csv` and `results/synthese.json`; `scripts/approfondir.py` runs after the nomenclature step and tests on names confirmed by the catalogue, producing `results/tests_par_unite.csv` and `results/synthese_approfondie.json`. The differences in counts — 375 against 371, 35 against 34 — come from the nomenclature correction. The values reported on the project page are those of the second set.

**Interpretation.** Public repositories establish the genetic support of both genes, their circulation across species and their nomenclature. They do not establish their geographical distribution: at equal population, deposit density varies by a considerable factor between countries, which measures sequencing capacity before it measures strain circulation. The collection year is recorded for only 20.3% of NDM sequences and 22.0% of OXA-48-like ones, which rules out any temporal reading. No evolutionary model ranks the NDM variants, because 86% of the observed variation is carried by a single sequence.

## Project 03 — Therapeutic need and regulatory availability of reserve antibiotics

**Question.** What gap separates, resistance phenotype by phenotype, the therapeutic need documented by the treatment literature and the regulatory availability of the corresponding molecules in West Africa?

**Nature of the data.** Real public data: national regulatory documents.

**Corpus.** 15 national essential medicines lists sought, of which 14 usable. 40 molecules in the panel, 7 resistance phenotypes matched to treatment by the international literature. Only one register of marketing authorisations could be queried, the Nigerian one (NAFDAC Green Book), the Ghanaian register having proved unreachable.

**Extraction chain for the Nigerian register.** The register holds 8,884 products across all therapeutic classes. The 67 search terms returned 1,411 occurrences, i.e. 1,132 distinct products, with 278 products returned by more than one term. After filtering by category, actual presence of the term, systemic route and required components, then de-duplication by registration number, 1,029 products were retained for the panel, of which 604 active and 980 carrying an anti-infective ATC code. **The availability counts reported bear on these 1,029 products, not on the 8,884 records of the register, which only constitute the frame queried.**

**Results.** The mean share of countries listing a molecule declines from 85.7% for first-line agents to 72.4% for broad-spectrum molecules and 5.4% for agents of last resort against carbapenemases. None of the 14 countries assembles the molecules required against NDM metallo-beta-lactamases. Ten countries have no option against carbapenem-resistant *A. baumannii*. Nine molecules are absent from both instruments studied, among them aztreonam, temocillin and teicoplanin, all old and off-patent.

**Interpretation.** Three distinct notions must be kept apart. Listing on a national essential medicines list is measured, across 14 countries. Marketing authorisation is measured, in a single country. Physical and financial availability at the patient's bedside is **not measured** by this work. A molecule that is not listed is out of reach; a molecule that is listed is only potentially accessible. The gap measured is therefore a lower bound on the real gap. The absences found in the Nigerian register further rest on the exhaustiveness of the 67 search terms, which query the product name only and not the therapeutic class: exhaustiveness cannot be demonstrated. The counts of authorised products are sums of per-molecule counts, not numbers of distinct products.

## Public repository artefacts

The scripts, tables, figures and manifests linked from the project pages are included in this repository. The synthetic fixtures of projects 06 to 09 are neither CHU-MEL data nor patient records. No page in the portfolio carries data originating from CHU-MEL.

## Checks required before analysing real data

1. Preserve the original source file as read-only and calculate its SHA-256.
2. Record URL, retrieval date, query, terms of use, data dictionary and S/I/R breakpoint version.
3. Document exclusions and reasons rather than silently dropping them.
4. Define the unit of analysis and check repeated isolates.
5. Confirm denominators represent tests actually performed.
6. Manually compare a sample of source rows with curated rows.
7. Rerun tests on real files and archive software versions.

## Project 04 — Thesis: inflammatory biomarkers and prostate dysfunction

**Question.** Do biological markers associated with inflammation vary with the level of total PSA in patients presenting prostate disorders?

**Nature of the data.** Real data, reported in aggregate form only. The thesis covers 81 patients aged 40 and over at CHUD Ouémé-Plateau: 61 retrospective records (1 January 2023 – 20 March 2024) and 20 prospective participants (25 March – 22 June 2024), the latter on dialysis. Individual data are not published, for confidentiality.

**Reported methods.** Total PSA, CRP and complete blood count. Results given as mean ± standard error of the mean, comparison by Mann–Whitney test, 5% significance threshold. No cytokine measurement is reported.

**Reported results.** 69 patients (85.2%) with normal PSA, 12 (14.8%) with abnormal PSA. Lymphocytes: 2.12 against 1.87 G/L, significant at the 5% threshold. Leukocytes (5.61 against 5.39), neutrophils (2.94 against 2.73) and CRP (4.48 against 4.61): no significant difference. The figure is produced by `tools/make_figures.py`, function `project_05()`, from these aggregate values.

**Interpretation.** A lymphocyte mean difference of about 0.25 G/L is an association of modest magnitude. Four markers are compared with no correction for multiple comparisons: with four independent tests at the 5% threshold, the probability of at least one significant result by chance alone is close to 18%. Without histological confirmation, the study population conflates benign prostatic hyperplasia, prostatitis and prostate cancer. The cross-sectional design establishes an association, not a causal involvement. The means, standard errors and p-values cannot be independently verified, as individual data are not published.

## Project 05 — Public health indicators in Benin (2000–2024)

**Question.** How have malaria incidence, under-five mortality and vaccination coverage evolved in Benin, compared with four neighbouring countries and with Sub-Saharan Africa?

**Nature of the data.** Real public data. World Bank API, indicators SH.MLR.INCD.P3, SH.DYN.MORT, SH.IMM.IDPT and SH.IMM.MEAS. The World Bank distributes these estimates without producing them: the producers are WHO (malaria incidence, World Malaria Report), the UN IGME (under-five mortality) and WHO together with UNICEF (vaccination coverage, WUENIC estimates). Retrieved 27 October 2026: 600 values, 6 areas, 25 years, no missing value.

**Method.** `scripts/fetch_data.py` downloads the series into `data/indicateurs_bm.csv`; `scripts/analyse.py` produces the summary table and three figures. Derived indicators: 2000–2024 change, mean annual change 2015–2024 from the slope of a log-linear regression, Benin / Sub-Saharan Africa ratio.

**Results.** Estimated measles vaccination coverage in Benin goes from 70% in 2000 to a maximum of 74% in 2012, then declines: 68% in 2016, 58% in 2019, 54% in 2020, 52% in 2022 and 2023, 44% in 2024. Malaria incidence and under-five mortality decline over the same period.

**Interpretation.** Two cautions govern how these series may be read. Vaccination coverage is a modelled estimate reconciling administrative data and population surveys, not a count of vaccinated children: a year-on-year change may reflect a revision of sources or of the model as much as a real change. The gap between DTP3 and measles coverage is a descriptive signal aggregated at national level; it follows no child from one dose to the next and therefore measures no individual drop-out from the vaccination schedule. The analysis is descriptive and ecological; it establishes no causality, and no series carries an uncertainty interval in the interface queried.

## Project 06 — Antimicrobial resistance

**Question.** How can descriptive summaries be calculated by organism and antibiotic while retaining S, I and R separately?

**Tools.** Python 3 standard library (`csv`, `collections`, `pathlib`), CSV and directly generated SVG. The delivered script does not use pandas or Matplotlib.

**Executed steps.** Read CSV; check four required columns; convert required fields to strings and trim whitespace; uppercase result codes; validate S/I/R categories; stop on duplicate isolate-organism-antibiotic keys; calculate S/I/R counts and R proportion; export tables and plot.

**Results in the published CSV.** The synthetic dataset contains 100 observations across ten organism–antibiotic pairs (10 tests per pair). R proportions in summary order are 20%, 10%, 30%, 10%, 40%, 30%, 40%, 30%, 20% and 50%. These are calculations on the fixture, not clinical frequencies.

**Interpretation.** The script demonstrates aggregation and preservation of S/I/R. It cannot establish prevalence without a sampling design or harmonize undocumented breakpoint standards. Categories must match the original laboratory method and interpretive standard.

## Project 07 — Sequence quality control

**Tools.** Python 3 standard library, FASTA, FASTQ, CSV, JSON and SVG. The delivered scripts do not import Biopython or pandas.

**Executed steps.** Parse FASTA records; calculate sequence length and GC fraction; count ambiguous bases; scan the three forward-strand frames from ATG to TAA/TAG/TGA stop codons; export metrics.

**Fixture results.** seq01: 64 nt, 50% GC, no ambiguous bases, 12-nt candidate ORF. seq02: 63 nt, 49.21% GC, no ambiguous bases, no ORF detected. seq03: 64 nt, 42.86% GC, 8 ambiguous bases out of 64 (12.5%), no ORF detected.

**Interpretation.** QC identifies a sequence with a notable fraction of ambiguous symbols and checks metric generation. The ORF scan is intentionally simple; it is not annotation, does not scan the reverse strand and cannot identify taxonomy or infer resistance.

## Project 08 — SQL and ETL

**Tools.** Python 3 standard library, `sqlite3`, SQL, JSON and SHA-256 input fingerprint. The script does not depend on pandas.

**Executed steps.** Read normalized CSV; validate schema; trim and uppercase categories; check required values, S/I/R categories and duplicates; compute SHA-256; generate curated data, quality log, provenance manifest and SQL summaries.

**Fixture results.** The synthetic CSV used by ETL contains 191 synthetic rows, 191 generated identifiers and 2 species. The run completed with `SUCCESS` and generated SQL aggregates, window-function ranks, a coverage audit and reports. Queries can be reproduced from the supplied input.

**Interpretation.** A hash identifies the file used in a run but does not certify biological provenance. SQLite was the tested engine; migration to PostgreSQL, MySQL or DuckDB would require adaptation and a new test run. A DuckDB dependency in `requirements.txt` does not mean the verified loader used DuckDB: the execution output states SQLite.

## Project 09 — Proportions and Wilson intervals

**Tools.** Python standard library, the Wilson formula implemented in the script, CSV/JSON and directly generated SVG.

**Method.** After schema, missing-value, category and isolate–antibiotic duplicate checks, the script calculates valid S/I/R totals, R/n and a 95% Wilson interval (z=1.96) for each group. I stays in the denominator and remains a separate category; this descriptive convention does not replace the applicable interpretive standard or scientific question.

**Results.** Each of the six groups has 50 records. R proportions are 32%, 48%, 24%, 60%, 16% and 40%. The script computes the 95% Wilson bounds from R counts and denominators and exports them to CSV. Results are synthetic, not clinical.

**Interpretation.** Wilson intervals are appropriate for binomial proportions and behave better than a simple normal approximation for small n, but they do not correct selection bias, dependence between isolates or classification error. Time trends are comparable only when procedures and populations are sufficiently comparable.
