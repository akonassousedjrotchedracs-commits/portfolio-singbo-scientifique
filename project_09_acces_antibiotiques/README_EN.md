# Project 03 — Therapeutic need and regulatory availability of reserve antibiotics in West Africa

*Cross-sectional analysis of 14 national essential medicines lists and of a
national register of 8,884 marketing authorisations.*

**Page:** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_09_acces_antibiotiques/>

## Question

What gap separates, resistance phenotype by phenotype, the therapeutic need
documented by the treatment literature and the regulatory availability of the
corresponding molecules in West Africa?

## Three distinct notions

| Notion | Measured here? |
|---|---|
| Listing on a national essential medicines list | Yes, across 14 countries |
| Marketing authorisation | Yes, in a single country |
| Physical and financial availability at the bedside | **No** |

## Corpus

15 national essential medicines lists sought, of which 14 usable. 40 molecules
in the panel, 7 resistance phenotypes matched to treatment by the international
literature. Only one register of marketing authorisations could be queried —
the Nigerian NAFDAC Green Book — the Ghanaian register having proved
unreachable.

## Extraction chain for the Nigerian register

| Level | Count |
|---|---|
| Products in the register, all therapeutic classes | 8,884 |
| Occurrences returned by the 67 search terms | 1,411 |
| Distinct products returned (278 by more than one term) | 1,132 |
| **Retained for the panel** | **1,029** |
| — of which active | 604 |
| — of which carrying an anti-infective ATC code | 980 |

**The availability counts reported bear on these 1,029 products, not on the
8,884 records of the register, which only constitute the frame queried.**

## Main results

- The mean share of countries listing a molecule declines from 85.7% for
  first-line agents to 72.4% for broad-spectrum molecules and 5.4% for agents of
  last resort against carbapenemases.
- None of the 14 countries assembles the molecules required against NDM
  metallo-beta-lactamases.
- Ten countries have no option against carbapenem-resistant *A. baumannii*.
- **Nine molecules** are absent from both instruments studied — among them
  aztreonam, temocillin and teicoplanin, all old and off-patent. Aztreonam is
  the most telling case: it remains active against metallo-enzymes and can be
  combined with ceftazidime-avibactam, yet it is listed nowhere and registered
  nowhere in Nigeria.

## Limitations

- A listing is not a dispensation. This work measures a necessary condition and
  produces a lower bound, not an estimate of real availability at the bedside.
- Only one register of marketing authorisations could be queried, so the
  marketing-authorisation reading covers a single country.
- The absences found in the Nigerian register rest on the exhaustiveness of the
  67 search terms. The register's engine queries the product name only, not the
  therapeutic class: a molecule marketed under a brand name not covered by the
  term list would produce a false negative. International non-proprietary names
  and known brand names were covered, but exhaustiveness cannot be demonstrated.
- The counts of authorised products are sums of per-molecule counts, not numbers
  of distinct products: a product combining two panel molecules is counted under
  each.
- The phenotype → treatment table is a defensible but debatable choice: it
  follows the international treatment literature, whereas national guidelines may
  retain other options.

Analysis of public regulatory documents. No data from the Mother and Child
University Hospital (CHU-MEL) appears in this work.

[Version française](README.md)
