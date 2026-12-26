# Project 05 — Antimicrobial Resistance

**Scientific context:** this is a portfolio demonstration separate from hospital laboratory activity. This is a separate portfolio exercise using synthetic data.

## Objective

Summarize S/I/R categories by organism and antibiotic while keeping counts and denominators visible. The published demonstration contains 100 synthetic observations across ten organism–antibiotic pairs (10 results per pair).

## Published outputs

- [Detailed case page (French)](index.html)
- [Resistance summary](results/amr_summary.csv)

Every resistance proportion carries its 95 % Wilson confidence interval (`resistant_ci95_low_pct` and
`resistant_ci95_high_pct`). With ten observations per pair the intervals span thirty to fifty points and
overlap across pairs, so no ranking between pairs follows from the table.
- [S/I/R counts](results/result_counts.csv)
- [Proportion chart](results/resistance_proportions.svg)
- [Synthetic demonstration data](results/amr_observations_synthetic_100.csv)

In this demonstration, the R proportion ranges from 10% to 50% across the ten pairs. These values illustrate calculation only; they do not describe patients, CHU-MEL or any clinical population.

[Version française](README.md)
