# Project 06 — Public health in Benin (2000–2024)

Descriptive analysis of four public indicators — malaria incidence, under-five
mortality, DTP3 coverage and measles coverage — for Benin, four neighbouring
countries and Sub-Saharan Africa.

**Page:** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_06_sante_publique/>

## Data

World Bank API (indicators SH.MLR.INCD.P3, SH.DYN.MORT, SH.IMM.IDPT,
SH.IMM.MEAS). The World Bank **distributes** these estimates without producing
them. The producers are the World Health Organization (malaria incidence, World
Malaria Report), the United Nations Inter-agency Group for Child Mortality
Estimation (IGME) for under-five mortality, and WHO together with UNICEF for
vaccination coverage (WUENIC estimates).

Retrieved 27 October 2026: 600 values, 6 areas, 25 years, no missing value.

## Method

- `scripts/fetch_data.py` downloads the series into `data/indicateurs_bm.csv`.
- `scripts/analyse.py` produces the summary table and three figures.
- Derived indicators: 2000–2024 change, mean annual change 2015–2024 from the
  slope of a log-linear regression, Benin / Sub-Saharan Africa ratio.

## Main result

Estimated measles vaccination coverage in Benin rises from 70% in 2000 to a
maximum of 74% in 2012, then declines: 68% in 2016, 58% in 2019, 54% in 2020,
52% in 2022 and 2023, 44% in 2024. Malaria incidence and under-five mortality
decline over the same period.

## Two cautions governing how these series may be read

- **Vaccination coverage is an estimate, not a count.** WUENIC values are
  produced by a model reconciling national administrative data and population
  surveys; they do not come from counting vaccinated children. A year-on-year
  change may reflect a real change in coverage, but equally a revision of the
  sources or of the estimation model.
- **The gap between DTP3 and measles coverage is a descriptive signal, not a
  measure of individual drop-out.** Both indicators are aggregated at national
  level and cover separately defined infant cohorts. Their difference follows no
  child from one dose to the next, and therefore does not measure drop-out from
  the vaccination schedule, which would require individual follow-up data.

## Other limitations

- National estimates mask differences between departments, between urban and
  rural settings, and between socio-economic groups.
- Values are revisable: the 2024 figure may be corrected at the next WUENIC
  publication.
- Malaria incidence is modelled by WHO from notified cases and surveys; its
  uncertainty is not supplied by the interface queried.
- No series carries an uncertainty interval in the interface queried, although
  all three producers publish such intervals elsewhere.
- The analysis is descriptive and ecological: it compares national averages and
  establishes no causality.

[Version française](README.md)
