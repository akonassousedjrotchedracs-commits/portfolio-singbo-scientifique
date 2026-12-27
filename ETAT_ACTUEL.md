# État actuel du portfolio

**Date de vérification : 26 décembre 2026.**

Ce document décrit l'état du dépôt tel qu'il est aujourd'hui. Il remplace, comme
référence opérationnelle, les conclusions des documents d'audit antérieurs
(`AUDIT_COMPLET_PORTFOLIO.md`, `AUDIT_SCIENTIFIQUE_CRITIQUE_PORTFOLIO.md`,
`AUDIT_TECHNIQUE_RESULTATS.md`, `PLAN_RENOVATION_PORTFOLIO.md`,
`CHANGELOG_RENOVATION.md`, `RAPPORT_FINAL_RENOVATION.md`), qui restent conservés
pour la traçabilité et portent chacun un avertissement les signalant comme état
antérieur.

## Les neuf projets et leur répertoire

Les numéros publics ne suivent pas les noms de répertoires, qui n'ont pas été
renommés afin de ne casser aucune adresse déjà diffusée.

### Travaux de recherche et d'analyse scientifique

| N° | Répertoire | Sujet | Nature |
|---|---|---|---|
| 01 | `project_07_genomique_evolutive` | Génomique évolutive des Lactobacillales et transporteurs de manganèse | Collaboration en cours, INRS Québec, **travaux non publiés** |
| 02 | `project_08_carbapenemases` | Épidémiologie génomique des carbapénémases NDM et OXA-48-like | Analyse de données publiques |
| 03 | `project_05_memoire_soutenance_prostate` | Biomarqueurs inflammatoires et dysfonctionnements prostatiques | Mémoire de licence, résultats agrégés |
| 04 | `project_06_sante_publique` | Indicateurs de santé publique au Bénin | Analyse descriptive de séries publiques |
| 05 | `project_11_ai_amr_intelligence` | Prédiction du phénotype carbapénème depuis le génotype chez *Klebsiella pneumoniae* | Analyse de données publiques, apprentissage automatique |

### Démonstrations techniques

| N° | Répertoire | Sujet | Nature |
|---|---|---|---|
| 06 | `project_01_antimicrobial_resistance` | Microbiologie clinique et antibiogrammes | Données synthétiques |
| 07 | `project_02_bacterial_sequence` | Contrôle qualité des séquences bactériennes | Données synthétiques |
| 08 | `project_03_sql_advanced` | Pipeline ETL et analyse Python/SQL | Données synthétiques |
| 09 | `project_04_advanced_biomedical_analysis` | Biostatistique et intervalles de Wilson | Données synthétiques |

Aucun de ces huit travaux n'est une publication évaluée par les pairs.

Le dossier `project_10_pan_ram_benin`, qui contenait le dépouillement du plan
d'action national RAM du Bénin et se déclarait lui-même hors portfolio, a été
supprimé du dépôt le 26 décembre 2026. Ses fichiers restent accessibles dans
l'historique git.

Le projet consacré à la disponibilité réglementaire des antibiotiques a été retiré
et n'est plus cité dans aucun document courant. Les mentions des antibiotiques, des
antibiogrammes et de la résistance aux antimicrobiens dans les projets 02 et 05 sont
légitimes et conservées.

## Chiffres recalculés depuis les fichiers sources

Toutes ces valeurs ont été recalculées le 24 décembre 2026 à partir des données
versionnées, et non reprises d'un document antérieur.

| Grandeur | Publié | Recalculé | Source |
|---|---|---|---|
| Enregistrements téléchargés, projet 02 | 1 797 | 1 797 | `data/ncbi_brut.jsonl` |
| Après filtrage | 1 138 | 1 138 | `data/sequences_curees.csv` |
| Séquences retenues | 747 | 747 | `data/nomenclature.csv` |
| NDM / OXA-48-like | 533 / 214 | 533 / 214, somme 747 | `data/nomenclature.csv` |
| Enregistrements génomiques longs | 955 | 955 | `data/contexte_long.csv` |
| p, association variante–région, NDM | 0,011 | 0,01075 | `results/robustesse_lots.json` |
| p, OXA-48-like | 0,082 | 0,0821 | `results/robustesse_lots.json` |
| Valeurs, projet 04 | 600 | 600, 4 indicateurs, 6 zones | `data/indicateurs_bm.csv` |
| Observations, projet 06 | 100 | 100, 10 couples, 3 catégories | `results/amr_observations_synthetic_100.csv` |
| Observations, projet 08 | 191 | 191 | `data/DEMO_SYNTHETIC_amr_sql.csv` |
| Observations, projet 09 | 300 | 300, 6 groupes | `data/DEMO_SYNTHETIC_wilson.csv` |

Les intervalles de Wilson publiés ont été recalculés de deux façons indépendantes,
par la formule explicite et par `scipy.stats.binomtest`, avec un accord exact à la
précision machine : les six groupes du projet 09, puis les dix couples du projet 06,
auxquels un intervalle a été ajouté. Les bornes sont arrondies à la décimale dans
les fichiers comme dans les pages ; elles l'étaient auparavant à dix-sept chiffres
significatifs côté projet 09.

Le projet 02 ne publie aucun intervalle de confiance, et c'est délibéré : ses
pourcentages décrivent exhaustivement les 747 séquences retenues, qui sont l'objet
même de l'étude, et non un échantillon aléatoire. La fiche et le README l'expliquent.
Le projet 04 repose sur des estimations modélisées de l'OMS, de l'UNICEF et de
l'IGME, auxquelles un intervalle binomial ne s'applique pas ; la fiche signale que
les producteurs publient leurs propres intervalles, absents de l'interface interrogée.

`p = 0,082` n'est présenté nulle part comme significatif : la fiche énonce
qu'aucune association n'est établie pour OXA-48-like.

## Générations de résultats

Le projet 02 porte trois générations d'analyses, toutes conservées. Leur statut est
donné fichier par fichier dans `project_08_carbapenemases/results/README.md` :
résultat retenu, analyse de sensibilité, première génération remplacée.

## Provenance des figures

`docs/INVENTAIRE_FIGURES.md` recense les 33 figures, leur projet, leur script
producteur et la page qui les affiche. Aucune figure n'est sans provenance établie.

## Contrôles automatisés

`tests/test_portfolio.py` porte 33 tests : 6 sur les scripts d'analyse et 27 sur la
cohérence éditoriale et scientifique. Le workflow `.github/workflows/pages.yml` les
exécute dans un job `verification` dont dépend la construction, elle-même préalable
au déploiement : une publication ne peut aboutir si un contrôle obligatoire échoue.

La sensibilité des contrôles a été vérifiée par injection de régressions sur une
copie jetable du dépôt : **31 régressions introduites, 31 détectées**, avec un
témoin sans mutation qui passe et vérification que chaque mutation a bien modifié
un fichier. Parmi elles : altérer une valeur publiée, modifier une entrée sans
refaire son manifeste, publier une figure absente de l'inventaire, décrire le
projet retiré en prose, renuméroter une fiche, afficher une génération périmée
d'un manifeste de provenance, ranger une démonstration sur
données synthétiques parmi les travaux sur données réelles, et retirer les tests
du workflow.

## Terminologie des indicateurs

L'indicateur de mortalité versé est `SH.DYN.MORT`, mortalité des moins de cinq ans.
Il n'est désigné nulle part comme « mortalité infantile », qui nomme un indicateur
différent (`SH.DYN.IMRT`, décès avant un an) et n'est pas utilisé ici. L'expression
subsiste uniquement dans le nom propre du groupe inter-agences des Nations unies
pour l'estimation de la mortalité infantile (IGME) et dans le titre de son rapport,
où elle est exacte.

## Limites connues

- Le projet 01 ne publie ni données, ni scripts, ni figures : les travaux menés avec
  l'INRS ne sont pas divulgués. Sa fiche l'énonce explicitement.
- Deux fichiers PNG du 14 octobre 2026 ne sont plus régénérables : leurs scripts
  n'écrivent plus qu'en SVG. Ils ne sont pas publiés et sont signalés comme tels
  dans l'inventaire des figures.
- Le projet 03 ne verse aucune donnée individuelle, par protection des personnes :
  seuls des résultats agrégés sont publiés, ce qui interdit de recalculer ses
  statistiques depuis le dépôt.
