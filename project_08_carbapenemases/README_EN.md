# Project 08 — Genomic epidemiology of NDM and OXA-48-like carbapenemases

*Allelic diversity, genetic context and representativeness of public sequence
data.*

**Page:** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_08_carbapenemases/>

## Question

What do public sequence repositories establish about the allelic diversity, the
genetic context and the distribution of NDM and OXA-48-like carbapenemases — and
what do they not establish?

## Data chain

| Stage | Records |
|---|---|
| Downloaded from the National Center for Biotechnology Information (NCBI) | 1,797 |
| Retained after filtering for a single coding sequence of 700–900 bp | 1,138 |
| Retained after family assignment (NDM 533 + OXA-48-like 214) | **747** |
| Out of scope | 391 |
| Long genomic records carrying the same alleles (NDM 885 + OXA 70) | 955 |

Of the 885 long NDM records, 707 are plasmids and 178 contigs; of the 70
OXA-48-like records, 52 are plasmids, 1 a chromosome and 17 contigs.

## Nomenclature

Of the 747 sequences, 687 carry an exact depositor annotation (92.0%). Two
annotations are corrected and two unnamed sequences receive a name from the
reference catalogue, bringing to 691 (92.5%) the share of names established
exactly. Thirteen complete proteins remain without an exact catalogue match.

## Association tests

Four treatments of the variant–region association are published. The first three appear in
`results/tests_par_unite.csv`, the fourth in `results/robustesse_lots.json`:

| Treatment | Sequences | χ² | p | Cramér's V |
|---|---|---|---|---|
| No correction | 371 | 73.68 | 3.8 × 10⁻¹⁵ | 0.446 |
| Proteotype × country × year | 34 | 2.78 | 0.249 | 0.286 |
| One sequence per submission batch | 69 | 7.91 | 0.048 | 0.338 |
| **Label permutation between batches** (20,000 draws, seed 2027, 60 batches) | 371 | 73.68 | **0.01075** | 0.446 |

The last treatment is the one retained, announced in advance. For OXA-48-like,
p = 0.0821: **no association is established**, and the project page says so.

Measured redundancy: intra-class correlation 0.505 for NDM (design effect 2.43,
219 effective observations out of 371); 0.975 for OXA-48-like (design effect
2.73, 78.3 effective observations).

Phylogeny: LG + Γ on proteins, codon-guided GTR + Γ on DNA, FastTree 2, 100–200
resamplings.

## Two sets of tests

`scripts/analyse.py` tests on depositor annotations and produces
`results/tests_association.csv` and `results/synthese.json`.
`scripts/approfondir.py` runs after the nomenclature step and tests on names
confirmed by the reference catalogue, producing `results/tests_par_unite.csv`
and `results/synthese_approfondie.json`. The differences in counts (375 against
371, 35 against 34) come from the nomenclature correction. **The values reported
on the project page are those of the second set.**

## What this work establishes, and what it does not

Public repositories establish the genetic support of both genes, their
circulation across species and their nomenclature. They do **not** establish
their geographical distribution: at equal population, deposit density varies by
a considerable factor between countries, which measures sequencing capacity
before it measures strain circulation. The collection year is recorded for only
20.3% of NDM sequences and 22.0% of OXA-48-like ones, which rules out any
temporal reading. No evolutionary model ranks the NDM variants, because 86% of
the observed variation is carried by a single sequence.

No data from the Mother and Child University Hospital (CHU-MEL) appears in this
work.

[Version française](README.md)
