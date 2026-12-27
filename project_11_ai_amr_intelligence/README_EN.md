# Project 05 · Predicting carbapenem resistance from genotype: evaluating the generalisation of predictive models

2,498 *Klebsiella pneumoniae* genomes linked to susceptibility results **measured in a laboratory**, not predicted by another model. Four model families, representations from a protein language model, a generative model and an interpretability analysis, evaluated under two splits: one random, the other forbidding a clonal lineage from appearing on both sides.

**Project page:** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_11_ai_amr_intelligence/>

## Context

Carbapenem resistance in Enterobacterales closes one of the last routine lines of treatment. As sequencing has become affordable, predicting phenotype from genotype is a practical goal: a genome is sometimes obtained faster than a full susceptibility panel.

The literature regularly reports accuracies above 90 %. Such figures raise an interpretation problem specific to bacterial populations. *K. pneumoniae* is structured into clonal lineages: isolates of the same sequence type share nearly all of their genome, their resistance genes and often their phenotype. A random split places these genetically close genomes on both sides of the training–test boundary; the model no longer has to generalise, only to recognise. A study on *Enterococcus* showed that features appearing most informative were in fact negatively correlated with resistance, through the confounding effect of population structure (PMID 39079170).

## Research question

To what extent does a genome's resistance gene content allow its carbapenem phenotype to be predicted, and what share of the observed performance disappears when the evaluation forbids one clonal lineage from appearing in both training and test sets?

Three secondary questions: do representations from a protein language model carry information that a gene name does not? Can a generative model learn the distribution of these representations on a dataset of this size? And what does the model actually rely on?

## Data

Susceptibility results come from **BV-BRC** (PMID 36350631). One distinction is decisive: the database holds both laboratory measurements and minimum inhibitory concentrations *predicted by a computational model*. Training a classifier on the latter would amount to learning another model's predictions. **Only measurements whose declared provenance is a laboratory method are retained.**

| Step | Genomes | Reason |
|---|---|---|
| Genomes with a laboratory susceptibility result | 9,099 | — |
| Removal of genomes flagged as withdrawn | −1 | "Deprecated" status |
| Removal of genomes without an MLST type | −162 | lineage-grouped evaluation becomes impossible |
| Removal of genomes without an AMRFinderPlus annotation | −3,923 | annotation absent (PMID 34135355) |
| **Genomes analysed** | **2,498** | 466 MLST types, 221 genes observed, 120 retained |

### The exclusion bias, quantified

A genome without an AMRFinderPlus annotation is not a genome without resistance genes: on inspection, these genomes carry CARD, ARDB or PATRIC annotations — the AMRFinderPlus pipeline was simply not run on them. Assigning them an empty vector would fabricate data. They are therefore excluded, but **the exclusion is not neutral**:

| Set | Genomes | Meropenem-resistant | Share |
|---|---|---|---|
| Retained for analysis | 2,498 | 1,333 | **55.7 %** |
| Excluded for lack of annotation | 4,002 | 1,399 | **38.6 %** |

Seventeen percentage points apart. **No proportion computed in this project measures the prevalence of resistance in a real population.**

A second loss: 6,939 measurements (32.1 %) carry a concentration value but no S/I/R reading. Interpreting them would require applying a breakpoint table, a methodological choice not made here.

## Main results

### What grouped evaluation takes away

Area under the ROC curve, mean of five repetitions, meropenem (n = 2,392; 1,333 R, 1,059 S; 451 MLST types):

| Model | Random split | Grouped split | Loss |
|---|---|---|---|
| Stratified chance (control) | 0.4961 | 0.4980 | — |
| Logistic regression | 0.9606 | 0.9425 | 0.0181 |
| RBF-kernel SVM | 0.9593 | 0.9404 | 0.0189 |
| Random forest | 0.9661 | 0.9527 | 0.0134 |
| Gradient boosting | 0.9697 | 0.9476 | 0.0221 |
| *MLST type overlap* | *87.0 %* | *0.0 %* | — |

Ertapenem: 0.9855 → 0.9741. Imipenem: 0.9268 → 0.8905.

**The overestimation due to clonal relatedness is real but modest.** The link between carrying a carbapenemase and being resistant is direct enough to cross clone boundaries. This is the opposite of what the initial warning suggested, and the result is reported as found.

### A third regime: grouping by submission batch

The 2,498 retained genomes come from only 22 submission batches, and **73.4 % of MLST types exist in a single batch**. Forbidding an MLST type from crossing the boundary therefore still lets genomes from the same batch sit on both sides. A batch gathers isolates sequenced, assembled and annotated by one team: their resemblance is not entirely biological.

Same target, three regimes, from a separate script with its own model definitions (the first two columns are recomputed there to stay comparable with the third):

| Model | Random | Grouped by lineage | Grouped by batch |
|---|---|---|---|
| Stratified chance (control) | 0.4961 | 0.4980 | 0.5015 |
| Logistic regression | 0.9642 | 0.9474 | 0.9002 |
| Random forest | 0.9661 | 0.9527 | 0.9231 |
| Gradient boosting | 0.9697 | 0.9476 | **0.8915** |
| *95 % interval, gradient boosting* | *0.961–0.975* | *0.926–0.974* | *0.841–0.973* |

Intervals come from resampling **groups**, not genomes: drawing genomes one by one would treat the 191 ST2096 isolates as 191 independent pieces of information.

**Moving to batch grouping costs 0.0782, that is 3.5 times the loss from clonal grouping.** With only 21 batches the three intervals overlap: what is established is the ordering of the three means and its reproduction across five repetitions, not the exact value of each loss.

### What the genotype knows about provenance

If the model reads where a genome comes from rather than what it contains, provenance should be predictable from that content. Host cannot be used: the 2,400 genomes that report it all carry the same value, *Homo sapiens*. Country is reported for 99.2 %, with six classes above 40 genomes.

Balanced accuracy, six classes, 2,160 genomes, mean of three repetitions:

| Model | Random | Grouped by lineage | Grouped by batch |
|---|---|---|---|
| Stratified chance (control) | 0.1726 | 0.1637 | 0.1269 |
| Logistic regression | 0.7983 | **0.7283** | 0.3842 |
| Random forest | 0.8039 | 0.7120 | 0.3752 |
| *Test country seen in training* | *100 %* | *100 %* | *88.6 %* |

**Under clonal grouping, gene content predicts the country at 0.73 against 0.16 for chance.** Meanwhile the share of meropenem-resistant isolates ranges from 1.9 % in Barbados to 86.3 % in Saudi Arabia, and from 0.0 % to 99.0 % across submission batches. A model that reads provenance holds a shortcut to the phenotype that rests on no mechanism.

The drop under batch grouping is partly structural: of the 19 batches with a known country, 18 contain a single one, and 11.4 % of test genomes are asked for a class never seen.

Year is reported for only 1,056 genomes (42.3 %) and two batches carry 886 of them. Under batch grouping the chance control (0.2923) beats the random forest (0.2012): no conclusion is drawn from this target.

This component measures a property of the dataset, not a useful capability. It does not establish that the model *uses* geography, only that the information remains available to it under the usual protocols.

### Performance under lineage-specific evaluation

Training on every lineage but one, testing on that lineage alone, gradient boosting:

| Antibiotic | Clone | R | S | ROC AUC |
|---|---|---|---|---|
| Meropenem | ST2096 | 191 | 23 | **0.4837** |
| Meropenem | ST11 | 135 | 51 | 0.7690 |
| Imipenem | ST2096 | 100 | 65 | 0.6176 |
| Imipenem | ST11 | 115 | 27 | 0.7256 |
| Ertapenem | ST11 | 108 | 29 | 0.9358 |
| Ertapenem | ST307 | 31 | 42 | 0.9086 |
| Ertapenem | ST15 | 20 | 26 | 0.8904 |

Clones whose minority class holds fewer than twenty isolates are excluded from this table: ST258, the largest lineage, does not appear, because of 318 isolates tested against meropenem **316 are resistant and 2 susceptible**, and an area under the curve computed on two cases is meaningless.

**The model separates lineages well and isolates within a lineage poorly.** Within a clone, gene content is nearly constant while the phenotype varies.

### ESM-2 representations

A 650-million-parameter protein language model (PMID 36927031). Grouped split, meropenem, **common set of 2,389 genomes** — three fewer than pillar 1, because three genomes (`573.98292`, `573.98320`, `573.99113`) have no resistance enzyme surviving curation and therefore no representation to average. The three feature sets cover exactly the same genomes and the same folds:

| Features | Logistic regression | Multilayer perceptron |
|---|---|---|
| Gene presence (120 features) | 0.9461 | 0.9302 |
| ESM-2 representations (1,280 features) | 0.9366 | 0.9397 |
| Both combined | 0.9286 | 0.9551 |

Comparing two columns of means does not say whether the gap holds. The feature sets were therefore compared **on strictly identical folds**, three repetitions of five grouped folds, giving fifteen paired differences:

| Model | Comparison | Mean difference | Folds in favour | p |
|---|---|---|---|---|
| Logistic regression | ESM-2 minus genes | −0.0041 | 7 / 15 | 0.52 |
| Logistic regression | Both minus genes | **−0.0122** | 3 / 15 | 0.008 |
| Multilayer perceptron | ESM-2 minus genes | +0.0065 | 9 / 15 | 0.33 |
| Multilayer perceptron | Both minus genes | **+0.0164** | 12 / 15 | 0.0009 |

**The contribution changes sign with the architecture**: added to gene presence, the representations gain 0.0164 for the perceptron and lose 0.0122 for logistic regression. A 1,280-dimensional vector carries information that 120 indicators do not, but a linear model is diluted by it where a non-linear one turns it into a gain. Fifteen folds give low power: the count of favourable folds is more informative than the threshold.

**The hypothesis tested concerned one specific subset, and it was stated before the computation:** genomes carrying `blaOXA`, where the gene name conflates OXA-48, which hydrolyses carbapenems, with OXA-1, which does not. On 963 genomes (810 R, 153 S):

| Features | Logistic regression | Multilayer perceptron |
|---|---|---|
| Gene presence | 0.7440 | 0.7448 |
| ESM-2 representations | 0.8003 | **0.8236** |
| Both combined | 0.7687 | 0.7997 |

**+0.079 in area under the curve, exactly where the gain was predicted.** On the same paired folds: ESM-2 minus genes, **+0.1116** for the perceptron (14 of 15 folds, p = 0.0001) and **+0.0628** for logistic regression (11 of 15, p = 0.041). Here the gap has the same sign for both architectures. Adding gene presence to the representations brings nothing further: −0.0011 for the perceptron.

### The generative model: a negative result

A variational autoencoder trained on 447 resistance-enzyme representations, latent dimension 16. **No amino acid sequence is produced** (see "Scope limits" below).

| Measure | Value | Comparison |
|---|---|---|
| Linear probe separating carbapenemases, from latent space | 0.9355 | 0.9949 from raw representations |
| Median distance from a generated point to the nearest real protein | 13.446 | 3.708 between two neighbouring real proteins |
| Classifier trained on generated points, tested on real | 0.9841 | 1.0000 trained on real |

The model **does not copy** its training set — that was the risk to rule out. But it **does not reproduce the real distribution either**: its samples fall 3.6 times further away than two neighbouring real proteins, hence outside the data cloud. With 447 examples in 1,280 dimensions there is roughly one point per three axes. The limit is not the architecture, it is the ratio of examples to dimensions.

### What the model relies on

Mean absolute Shapley values, meropenem, grouped split:

| Rank | Gene | Influence | Present in |
|---|---|---|---|
| 1 | `blaKPC` | 1.7522 | 28.8 % |
| 2 | `parC` | 0.4407 | 49.3 % |
| 3 | `gyrA` | 0.3851 | 50.3 % |
| 4 | `bepF` | 0.3682 | 12.5 % |
| 5 | `blaOXA` | 0.3678 | 40.3 % |
| 6 | `ompK36` | 0.3526 | 25.6 % |
| 7 | `blaNDM` | 0.2975 | 11.1 % |

`ompK36` in sixth place matches an established mechanism: in ST258, a two-amino-acid insertion in loop 3 of this porin constricts the pore and raises the meropenem minimum inhibitory concentration sixteen-fold in the presence of KPC-2 (PMID 31477712). Genes unrelated to beta-lactams (`parC`, `gyrA`, `tet(A)`, `sul1`) are co-carriage markers: they signal a multidrug-resistance profile without causing carbapenem resistance.

### Calibration and error structure

Brier score **0.0747** against **0.2467** for a constant prediction at the base rate.

| Category | Count | Carrying an annotated carbapenemase |
|---|---|---|
| True resistant | 1,234 | 97.1 % |
| True susceptible | 929 | 5.3 % |
| False susceptible | 99 | 54.5 % |
| False resistant | 130 | 93.1 % |

Errors are not randomly distributed: 45.5 % of false susceptibles carry **no** annotated carbapenemase (resistance by another mechanism), while 93.1 % of false resistants carry one (the gap between carriage and expression). These errors reflect a limit of the features supplied, not a fitting defect.

## A necessary curation of the proteins

The initial query selected proteins whose product label contains "lactamase". **It proved far too broad.** The metallo-beta-lactamase fold is shared by a whole superfamily of hydrolases unrelated to antibiotics, including the PhnP protein of phosphonate metabolism. Of 1,251 distinct sequences, label-based curation classifies **594 as fold homologues, 447 as resistance enzymes and 210 as undetermined**. Only the 447 resistance enzymes feed pillars 2 and 3. Details are published in `results/tri_betalactamases.json`.

The pillar 2 result survives this curation: removing 594 off-topic proteins moved it by only 0.0089.

## Scope limits of the generative component

The generative pillar is deliberately bounded, and the bound is written into the code.

- The model is trained on 1,280-dimensional numerical vectors and produces vectors of the same kind. **No decoder towards an amino acid sequence exists in this repository.**
- **No directed optimisation** is performed: nothing in the code seeks to make an enzyme more active, more stable or more resistant to an inhibitor.
- The object of study is the generative method and its limits on a small dataset, not the production of resistance determinants.

Generative methods applied to proteins raise genuine dual-use questions, and a training exercise has no reason to go near them.

## Limitations

- **The analysed set is not representative**: 55.7 % resistant against 38.6 % among the excluded genomes.
- **Deposits are not a sampling frame**: epidemic clones are over-represented by construction.
- **A third of the measurements is lost**: 6,939 results without a categorical reading, with no way to know whether that absence is independent of the result.
- **Phenotypes come from different laboratories**: several methods and several interpretive standards, unharmonised here.
- **The genotype depends on a single annotation tool**, at the cost of the 3,923 excluded genomes.
- **Gene presence is not gene expression**: binary coding ignores copy number, transcription and point mutations.
- **MLST type is a coarse proxy for relatedness**: two distinct types can still be close. A direct genomic distance (average nucleotide identity, SNP counts) would separate better but requires the full assemblies, which were not downloaded; batch grouping bounds the problem by another route without replacing that measure.
- **The set holds only 22 submission batches**, five of which carry two thirds of the genomes. The 95 % interval under that regime reaches 0.841–0.973: only the ordering of the three regimes is firmly established.
- **Host and year are not usable**: host takes a single value, and year is missing for 57.7 % of the set.
- **No data from Benin**: the set is dominated by North American and European genomes. Nothing licenses transposing these results to the Beninese hospital setting that motivates the work.
- **The generative model does not succeed**: this component documents a failure, not a usable method.

## Next steps

- Apply a breakpoint table to the 6,939 measurements without a categorical reading.
- Replace MLST grouping with grouping based on a genomic distance computed from the assemblies.
- Repeat the analysis on a set gathering more submission batches.
- Separate, within what the batch contributes, the technical part from the part tied to each collection's sampling intent.
- Look for the determinants of within-clone variation, in particular porin alterations and carbapenemase gene copy number.
- Assess what the prediction becomes on West African isolates, once such paired genotype–phenotype data are available.

## Reproducing

```bash
python3 scripts/fetch_data.py            # BV-BRC: susceptibility, genomes, genes
python3 scripts/build_dataset.py         # genotype-phenotype set + exclusion log
python3 scripts/pilier1_ml.py --cible meropenem
python3 scripts/fetch_proteines.py       # protein sequences
python3 scripts/curate_betalactamases.py # fold vs resistance enzyme curation
python3 scripts/pilier2_embeddings.py    # ESM-2 (≈ 33 min on 4 cores, 2.6 GB model)
python3 scripts/pilier2_modele.py
python3 scripts/pilier3_vae.py
python3 scripts/pilier4_xai.py
python3 scripts/pilier5_metadonnees.py   # metadata + three grouping regimes
python3 scripts/figures.py
```

All random seeds are fixed. SHA-256 digests of the downloaded files are recorded in `data/sources.json`.

Published results were obtained with **scikit-learn 1.10**, which deprecated `LogisticRegression`'s `C` parameter in favour of `alpha` (`alpha = 1/C`), with removal announced for 1.14: writing one breaks before 1.10, writing the other will break after 1.14. The scripts go through `scripts/compat.py`, which picks the parameter for the installed version. The regularisation strength is `alpha = 1.0`, the library default, not tuned by grid search.

## Status

**Personal training work** carried out on public data. It has not been peer reviewed, has not been submitted to a journal, and is not a publication. **None of its results should guide a treatment decision.** No CHU-MEL data appear in it.

## References

Each reference was verified in PubMed: authors, journal, year and identifier checked one by one.

1. Olson RD, Assaf R, Brettin T, et al. Introducing the Bacterial and Viral Bioinformatics Resource Center (BV-BRC): a resource combining PATRIC, IRD and ViPR. *Nucleic Acids Res*, 2023;51(D1):D678–D689. [PMID 36350631](https://pubmed.ncbi.nlm.nih.gov/36350631/)
2. Feldgarden M, Brover V, Gonzalez-Escalona N, et al. AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence. *Sci Rep*, 2021;11(1):12728. [PMID 34135355](https://pubmed.ncbi.nlm.nih.gov/34135355/)
3. Lin Z, Akin H, Rao R, et al. Evolutionary-scale prediction of atomic-level protein structure with a language model. *Science*, 2023;379(6637):1123–1130. [PMID 36927031](https://pubmed.ncbi.nlm.nih.gov/36927031/)
4. Kim JI, Manuele A, Maguire F, Zaheer R, McAllister TA, Beiko RG. Identification of key drivers of antimicrobial resistance in *Enterococcus* using machine learning. *Can J Microbiol*, 2024;70(10):446–460. [PMID 39079170](https://pubmed.ncbi.nlm.nih.gov/39079170/)
5. Wong JLC, Romano M, Kerry LE, et al. OmpK36-mediated carbapenem resistance attenuates ST258 *Klebsiella pneumoniae* in vivo. *Nat Commun*, 2019;10(1):3957. [PMID 31477712](https://pubmed.ncbi.nlm.nih.gov/31477712/)
