# Projet 08 · Carbapénémases NDM et OXA-48 : diversité moléculaire et qualité des données de surveillance

Analyse de 747 séquences réelles téléchargées depuis le NCBI : attribution de famille par identité protéique, phylogénie, contrôle de la qualité des métadonnées et tests d'association variante × région.

**Page du projet :** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_08_carbapenemases/>

## Contexte clinique

Les entérobactéries — surtout *Escherichia coli* et *Klebsiella pneumoniae* — causent une large part des infections urinaires, des bactériémies, des pneumonies associées aux soins et des septicémies néonatales. Les **carbapénèmes** sont le dernier échelon des bêta-lactamines contre ces infections. Une **carbapénémase** est une enzyme qui les hydrolyse et les rend inactifs ; portée par un plasmide, elle se transmet d'une bactérie à l'autre, y compris entre espèces.

Les deux familles étudiées relèvent de mécanismes sans parenté : **NDM** est une métallo-bêta-lactamase de classe B dépendante du zinc (PMID 19770275), **OXA-48** une oxacillinase de classe D à sérine (PMID 14693513).

**Cette distinction commande le traitement.** Contre OXA-48, la meilleure option disponible est la ceftazidime-avibactam ; contre NDM, l'avibactam est inopérant et le traitement reste un besoin non couvert — association ceftazidime-avibactam + aztréonam, ou céfidérocol (PMID 36150216, 38183224). Savoir quelle enzyme circule détermine donc l'antibiothérapie probabiliste et les choix d'approvisionnement d'un hôpital.

## Lacune identifiée et question de recherche

La charge de la résistance bactérienne est maximale en **Afrique de l'Ouest subsaharienne : 27,3 décès attribuables pour 100 000 habitants, le taux le plus élevé du monde** (PMID 35065702). L'épidémiologie moléculaire mondiale des carbapénémases s'appuie très largement sur les dépôts publics de séquences (PMID 35856662, 33157280) — mais l'aptitude de ces dépôts à cet usage n'a, à notre connaissance, jamais été quantifiée pour ces deux familles.

**Question :** les séquences publiques de carbapénémases sont-elles aptes à l'usage épidémiologique qu'on en fait, et les conclusions qu'on en tire survivent-elles à un traitement correct de la structure des données ?

## Objectifs

1. Constituer un jeu de séquences vérifié, en séparant les deux familles des gènes homonymes que les requêtes ramènent.
2. Quantifier représentativité géographique, complétude des séquences codantes et cohérence annotation/traduction.
3. Reconstruire la parenté des variantes et mesurer le soutien statistique de cette reconstruction.
4. Tester l'association variante × région, puis vérifier si elle survit à la correction de la non-indépendance des dépôts.
5. Produire un protocole de contrôle qualité réutilisable.

## Résultats principaux

- **L'Afrique ne représente que 0,27 % des séquences** (2 sur 747, sur 38 pays) : un angle mort de la surveillance génomique, dans la région où la mortalité attribuable est la plus élevée du monde.
- **19,2 % des séquences OXA-48 déposées sont des séquences codantes incomplètes**, ce qui gonfle de moitié la diversité apparente de la famille (90 protéines distinctes au lieu de 60).
- **La requête par nom de gène ramène 391 séquences hors sujet** (OXA-1, OXA-23, OXA-51) : seule l'identité protéique permet de les écarter.
- **Trois enregistrements annotés `blaNDM-1` codent la protéine NDM-5** (substitutions V88L et M154L vérifiées position par position).
- **L'association variante × région, très significative sur données brutes (p < 10⁻¹⁵), disparaît après dégroupage des dépôts redondants (p = 0,21)** : la significativité apparente venait de la pseudo-réplication.
- **Aucune branche interne de l'arbre NDM n'atteint un soutien de 70 sur 100 rééchantillonnages** : les variantes ne peuvent pas être départagées sur la seule séquence protéique.

## Portée et applications

- Un **protocole de contrôle en quatre points** — rattachement par identité protéique, contrôle de complétude, confrontation annotation/traduction, dégroupage avant tout test — applicable à toute famille de gènes de résistance.
- Un **chiffrage de l'angle mort africain**, argument mesuré en faveur d'un investissement dans la capacité de séquençage régionale.
- Un rappel opérationnel pour le **bon usage des antibiotiques** (PMID 31445209) : la carte mondiale des enzymes circulantes ne peut pas remplacer une surveillance locale.

## Reproduire

```bash
pip install matplotlib numpy scipy biopython
apt-get install mafft

python scripts/fetch_data.py   # télécharge data/ncbi_brut.jsonl et les références
python scripts/curate.py       # famille, variante, métadonnées → data/sequences_curees.csv
python scripts/analyse.py      # tests, arbres et figures → results/
```

Le téléchargement est idempotent : `fetch_data.py` ne retélécharge rien si `data/ncbi_brut.jsonl` existe. La graine du rééchantillonnage est fixée, les figures sont donc identiques d'une exécution à l'autre.

## Méthode en bref

| Étape | Choix retenu |
|---|---|
| Sélection | Séquence codante unique de 700 à 900 pb |
| Famille | Identité ≥ 90 % avec NDM-1 (`WP_004201164.1`) ou OXA-48 (`AAP70012.1`) |
| Variante | Annotation majoritaire des séquences codant la même protéine ; conflits publiés |
| Complétude | Longueur de la protéine égale à celle de la référence |
| Phylogénie | MAFFT (PMID 23329690), distance p, arbre de proximité (PMID 3447015), 100 rééchantillonnages |
| Tests | Khi-deux, test de permutation (10 000 tirages), V de Cramér |
| Sensibilité | Une observation par protéotype × pays × année |

## Limites

Les dépôts publics ne suivent aucun plan d'échantillonnage : aucune proportion calculée ici ne mesure une prévalence réelle. Le contexte génétique (plasmide, transposon, clone hôte) n'est pas analysé, et l'arbre n'est pas daté. Le dégroupage par protéotype × pays × année est une approximation faute d'identifiant d'étude exploité. Avec deux séquences africaines, aucune conclusion régionale n'est possible : ce travail documente l'absence de données, il ne la comble pas.

## Références

Les seize références de la page du projet ont été vérifiées une par une dans PubMed (auteurs, revue, année, identifiant). Les principales :

- Antimicrobial Resistance Collaborators. *Lancet* 2022;399:629–655. [PMID 35065702](https://pubmed.ncbi.nlm.nih.gov/35065702/)
- Poirel L, et al. *Antimicrob Agents Chemother* 2004;48:15–22. [PMID 14693513](https://pubmed.ncbi.nlm.nih.gov/14693513/)
- Yong D, et al. *Antimicrob Agents Chemother* 2009;53:5046–5054. [PMID 19770275](https://pubmed.ncbi.nlm.nih.gov/19770275/)
- Boyd SE, et al. *Antimicrob Agents Chemother* 2022;66:e0021622. [PMID 35856662](https://pubmed.ncbi.nlm.nih.gov/35856662/)
- Isler B, et al. *Expert Rev Anti Infect Ther* 2022;20:1389–1400. [PMID 36150216](https://pubmed.ncbi.nlm.nih.gov/36150216/)
