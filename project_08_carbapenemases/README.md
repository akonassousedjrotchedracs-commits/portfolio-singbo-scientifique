# Projet 08 · Carbapénémases NDM et OXA-48

Analyse de 747 séquences réelles téléchargées depuis le NCBI : attribution de famille par identité protéique, phylogénie, contrôle de la qualité des métadonnées et tests d'association variante × région.

**Page du projet :** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_08_carbapenemases/>

## Pourquoi

Les carbapénèmes sont les antibiotiques de dernier recours contre les entérobactéries multirésistantes, et les carbapénémases sont les enzymes qui les détruisent. Faute de surveillance de terrain dans beaucoup de pays, les bases publiques de séquences sont devenues la principale fenêtre sur la diffusion de ces gènes. Ce projet mesure ce qu'elles permettent réellement de conclure.

## Résultats principaux

- **L'Afrique ne représente que 0,27 % des séquences** (2 sur 747, sur 38 pays) : un angle mort de la surveillance génomique mondiale.
- **19,2 % des séquences OXA-48 déposées sont des séquences codantes incomplètes**, ce qui gonfle de moitié la diversité apparente de la famille (90 protéines distinctes au lieu de 60).
- **La requête par nom de gène ramène 391 séquences hors sujet** (OXA-1, OXA-23, OXA-51) : seule l'identité protéique permet de les écarter.
- **Trois enregistrements annotés `blaNDM-1` codent la protéine NDM-5** (substitutions V88L et M154L vérifiées position par position).
- **L'association variante × région, très significative sur données brutes (p < 10⁻¹⁵), disparaît après dégroupage des dépôts redondants (p = 0,21)** : la significativité apparente venait de la pseudo-réplication.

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
| Phylogénie | MAFFT, distance p, arbre de proximité, 100 rééchantillonnages |
| Tests | Khi-deux, test de permutation (10 000 tirages), V de Cramér |
| Sensibilité | Une observation par protéotype × pays × année |

## Limites

Les dépôts publics ne suivent aucun plan d'échantillonnage : aucune proportion calculée ici ne mesure une prévalence réelle. Le contexte génétique (plasmide, transposon) n'est pas analysé, et l'arbre n'est pas daté.
