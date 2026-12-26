# Project 07 — SQL Modelling and ETL Pipeline

**Scientific context:** this demonstration uses Python and SQL on a synthetic dataset. This is a reproducible demonstration on synthetic microbiological observations, not a tool reported as used at CHU-MEL.

The main fixture contains 191 valid rows and produces no audit issues. A separate test fixture, `data/TEST_FIXTURE_with_anomalies.csv`, checks missing fields, an invalid category and a duplicate; it is not mixed into the main demonstration data.

## Objective and method

Structure susceptibility observations, validate fields and S/I/R categories, retain quality issues, fingerprint the input file and produce SQL aggregations.

## Published run summary

The manifest records `SUCCESS` for 191 synthetic rows, 191 generated identifiers and two organisms. Six aggregation rows are published. The manifest identifies the bundled synthetic fixture and its SHA-256 fingerprint; no clinical or epidemiological source is used.

## Outputs

- [Detailed case page (French)](index.html)
- [SQL summary chart (SVG)](results/sql_amr_summary.svg)
- [SQL summary](results/sql_amr_summary.csv)
- [Quality issues](results/data_quality_issues.csv)

The published issue log holds its header only. This does not mean the check is inactive: the 191-row
demonstration set was built without defects, so no row is rejected. A separate five-row fixture carries
three deliberate defects — a missing value, an invalid category and a duplicate — so that the check can be
verified rather than assumed:

```bash
python3 scripts/run_pipeline.py \
  --input data/TEST_FIXTURE_with_anomalies.csv \
  --output-dir /tmp/demo
# Loaded 2/5 synthetic rows; exported 2 SQL groups and 3 issue(s).
```
- [Provenance manifest](results/provenance_manifest.json)

[Version française](README.md)
