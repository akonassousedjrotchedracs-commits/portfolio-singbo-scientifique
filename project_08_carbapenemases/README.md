# Projet 08 · Carbapénémases NDM et OXA-48 : diversité moléculaire et qualité des données de surveillance

Analyse de 747 séquences réelles téléchargées depuis le NCBI, complétée par 955 enregistrements génomiques longs et par le catalogue de référence du NCBI : attribution de famille par identité protéique, nomenclature par le catalogue, contexte plasmidique, phylogénie de maximum de vraisemblance, contrôle de la qualité des métadonnées et tests d'association à trois unités d'indépendance.

**Page du projet :** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_08_carbapenemases/>

## Contexte clinique

Les entérobactéries — surtout *Escherichia coli* et *Klebsiella pneumoniae* — causent une large part des infections urinaires, des bactériémies, des pneumonies associées aux soins et des septicémies néonatales. Les **carbapénèmes** sont le dernier échelon des bêta-lactamines contre ces infections. Une **carbapénémase** est une enzyme qui les hydrolyse et les rend inactifs ; portée par un plasmide, elle se transmet d'une bactérie à l'autre, y compris entre espèces.

Les deux familles étudiées relèvent de mécanismes sans parenté : **NDM** est une métallo-bêta-lactamase de classe B dépendante du zinc (PMID 19770275), **OXA-48** une oxacillinase de classe D à sérine (PMID 14693513).

**Cette distinction commande le traitement.** Contre OXA-48, la meilleure option disponible est la ceftazidime-avibactam ; contre NDM, l'avibactam est inopérant et le traitement reste un besoin non couvert — association ceftazidime-avibactam + aztréonam, ou céfidérocol (PMID 36150216, 38183224). Savoir quelle enzyme circule détermine donc l'antibiothérapie probabiliste et les choix d'approvisionnement d'un hôpital.

## De quelles maladies parle-t-on

Une carbapénémase ne définit pas une maladie : elle retire le dernier recours thérapeutique dans des tableaux déjà connus — bactériémies et sepsis (dont le sepsis néonatal, où *K. pneumoniae* est la première cause dans les pays à revenu faible ou intermédiaire, PMID 33782558), infections urinaires compliquées, pneumonies nosocomiales et pneumonies acquises sous ventilation, infections intra-abdominales, infections du site opératoire et sur cathéter, méningites après neurochirurgie. Le portage digestif asymptomatique, beaucoup plus fréquent que l'infection, entretient la transmission. La recommandation américaine de référence, mise à jour en 2026, traite séparément les souches productrices d'OXA-48 et celles produisant une métallo-bêta-lactamase comme NDM (PMID 42570093).

## Lacune identifiée et question de recherche

La charge de la résistance bactérienne est maximale en **Afrique de l'Ouest subsaharienne : 27,3 décès attribuables pour 100 000 habitants, le taux le plus élevé du monde** (PMID 35065702). L'épidémiologie moléculaire mondiale des carbapénémases s'appuie très largement sur les dépôts publics de séquences (PMID 35856662, 33157280) — mais l'aptitude de ces dépôts à cet usage n'a, à notre connaissance, jamais été quantifiée pour ces deux familles.

**Question :** les séquences publiques de carbapénémases sont-elles aptes à l'usage épidémiologique qu'on en fait, et les conclusions qu'on en tire survivent-elles à un traitement correct de la structure des données ?

## Objectifs

1. Constituer un jeu de séquences vérifié, en séparant les deux familles des gènes homonymes que les requêtes ramènent.
2. Quantifier représentativité géographique, complétude des séquences codantes et cohérence annotation/traduction.
3. Nommer chaque variante par identité exacte au catalogue de référence du NCBI, plutôt que par l'annotation du déposant.
4. Établir le support génétique (plasmide ou chromosome) et les espèces hôtes à partir des enregistrements génomiques longs.
5. Reconstruire la parenté des variantes sous modèle d'évolution et mesurer le soutien de chaque branche.
6. Tester l'association variante × région à trois unités d'indépendance, dont le lot de soumission GenBank.
7. Produire un protocole de contrôle qualité réutilisable.

## Résultats principaux

- **À population égale, la région africaine dépose 158 fois moins de séquences que la région la plus active** : 0,15 séquence pour 100 millions d'habitants contre 23,78 pour la Méditerranée orientale, et 2 des 47 territoires de la région africaine ont déposé au moins une séquence.
- **19,2 % des séquences OXA-48 déposées sont des séquences codantes incomplètes**, ce qui gonfle de moitié la diversité apparente de la famille (90 protéines distinctes au lieu de 60).
- **La requête par nom de gène ramène 391 séquences hors sujet** (OXA-1, OXA-23, OXA-51) : seule l'identité protéique permet de les écarter.
- **92,5 % des séquences correspondent exactement à un allèle du catalogue de référence du NCBI** ; le catalogue corrige une variante mal nommée (NDM-16 → NDM-16b), nomme deux séquences laissées sans nom, et laisse 13 protéines complètes sans correspondance exacte.
- **Parmi les 707 enregistrements génomiques longs où le réplicon porteur de blaNDM est identifié, 100 % sont des plasmides et aucun n'est un chromosome** ; le gène est retrouvé chez 82 espèces bactériennes distinctes.
- **L'association variante × région passe de p < 0,001 sur données brutes à p = 0,048 une fois comptés les 304 lots de soumission GenBank** : elle est vraisemblable, mais tient à la limite de la significativité.
- **Sous modèle d'évolution LG + Γ, une seule des 77 branches internes de l'arbre NDM atteint 70 % de soutien** ; chez OXA-48-like, un groupe de onze variantes divergentes se détache à 93–100 %, mais le noyau OXA-48 / OXA-181 / OXA-232 reste non résolu. L'alignement NDM ne compte que 11 positions réellement informatives sur 270.

## Portée et applications

- Un **protocole de contrôle en quatre points** — rattachement par identité protéique, contrôle de complétude, confrontation annotation/traduction, dégroupage avant tout test — applicable à toute famille de gènes de résistance.
- Un **chiffrage de l'angle mort africain**, argument mesuré en faveur d'un investissement dans la capacité de séquençage régionale.
- Un rappel opérationnel pour le **bon usage des antibiotiques** (PMID 31445209) : la carte mondiale des enzymes circulantes ne peut pas remplacer une surveillance locale.

## Reproduire

```bash
pip install matplotlib numpy scipy biopython

apt-get install mafft fasttree

python scripts/fetch_data.py    # télécharge data/ncbi_brut.jsonl et les références
python scripts/curate.py        # famille, variante, métadonnées → data/sequences_curees.csv
python scripts/analyse.py       # qualité des métadonnées, tests, premières figures
python scripts/enrichir.py      # réplicon, échantillon biologique, lot de soumission
python scripts/contexte.py      # enregistrements longs : plasmide, chromosome, espèce hôte
python scripts/nomenclature.py  # nom de chaque protéine par le catalogue de référence
python scripts/densite.py       # dépôts rapportés à la population de chaque région
python scripts/phylogenie.py    # arbres de maximum de vraisemblance et soutien des branches
python scripts/arbre_ml.py      # figure des arbres de vraisemblance
python scripts/approfondir.py   # tests aux trois unités d'indépendance, figures de synthèse
```

Le téléchargement est idempotent : `fetch_data.py` ne retélécharge rien si `data/ncbi_brut.jsonl` existe. La graine du rééchantillonnage est fixée, les figures sont donc identiques d'une exécution à l'autre.

## Méthode en bref

| Étape | Choix retenu |
|---|---|
| Sélection | Séquence codante unique de 700 à 900 pb |
| Famille | Identité ≥ 90 % avec NDM-1 (`WP_004201164.1`) ou OXA-48 (`AAP70012.1`) |
| Variante | Identité exacte au NCBI Reference Gene Catalog, version 2026-10-29.1 (PMID 34135355) ; annotation du déposant conservée pour comparaison |
| Complétude | Longueur de la protéine égale à celle de la référence |
| Contexte génétique | Enregistrements ≥ 5 000 pb portant le même allèle : réplicon, plasmide nommé, espèce hôte |
| Phylogénie | MAFFT L-INS-i (PMID 23329690), maximum de vraisemblance LG + Γ (PMID 18367465) par FastTree 2 (PMID 20224823), 100 à 200 rééchantillonnages |
| Tests | Khi-deux, test de permutation (10 000 tirages), V de Cramér |
| Unités d'indépendance | Toutes les séquences ; protéotype × pays × année ; lot de soumission GenBank |
| Densité de dépôt | Séquences par habitant, régions de l'OMS (GHO) et population (Banque mondiale, SP.POP.TOTL) |

## Limites

**Levées par rapport à la première version :** le biais d'échantillonnage est désormais chiffré (rapport de 158 pour 1 entre régions, à population égale) ; le contexte génétique a été établi sur 955 enregistrements longs ; l'arbre repose sur un modèle d'évolution ajusté ; la nomenclature ne dépend plus de l'annotation des déposants.

**Qui demeurent :** le lot de soumission GenBank reste une approximation de l'unité d'étude — seuls 13 des 1 138 enregistrements portent un identifiant de projet et 26 un identifiant d'échantillon biologique. Le clone hôte n'est pas typé et l'arbre n'est pas daté, faute de dates de collecte dans quatre dépôts sur cinq. Les dépôts publics ne suivent aucun plan d'échantillonnage : aucune proportion calculée ici ne mesure une prévalence réelle. Avec deux séquences africaines — et aucun pays récupéré pour les 7 enregistrements sans origine qui portaient un identifiant d'échantillon — aucune conclusion régionale n'est possible : ce travail documente l'absence de données, il ne la comble pas.

## Références

Les vingt-quatre références de la page du projet ont été vérifiées une par une dans PubMed (auteurs, revue, année, identifiant). Les principales :

- Antimicrobial Resistance Collaborators. *Lancet* 2022;399:629–655. [PMID 35065702](https://pubmed.ncbi.nlm.nih.gov/35065702/)
- Poirel L, et al. *Antimicrob Agents Chemother* 2004;48:15–22. [PMID 14693513](https://pubmed.ncbi.nlm.nih.gov/14693513/)
- Yong D, et al. *Antimicrob Agents Chemother* 2009;53:5046–5054. [PMID 19770275](https://pubmed.ncbi.nlm.nih.gov/19770275/)
- Boyd SE, et al. *Antimicrob Agents Chemother* 2022;66:e0021622. [PMID 35856662](https://pubmed.ncbi.nlm.nih.gov/35856662/)
- Isler B, et al. *Expert Rev Anti Infect Ther* 2022;20:1389–1400. [PMID 36150216](https://pubmed.ncbi.nlm.nih.gov/36150216/)
- Sands K, et al. *Nat Microbiol* 2021;6:512–523. [PMID 33782558](https://pubmed.ncbi.nlm.nih.gov/33782558/)
- Tamma PD, et al. *Clin Infect Dis* 2026 (IDSA 2026 guidance). [PMID 42570093](https://pubmed.ncbi.nlm.nih.gov/42570093/)
- Feldgarden M, et al. *Sci Rep* 2021;11:12728 (AMRFinderPlus, Reference Gene Catalog). [PMID 34135355](https://pubmed.ncbi.nlm.nih.gov/34135355/)
- Price MN, et al. *PLoS One* 2010;5:e9490 (FastTree 2). [PMID 20224823](https://pubmed.ncbi.nlm.nih.gov/20224823/)
