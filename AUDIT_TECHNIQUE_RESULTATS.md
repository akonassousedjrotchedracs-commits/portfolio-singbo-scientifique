# Audit technique des résultats publiés

> **Document historique — audit technique des chiffres publiés.**
>
> **Les constats ci-dessous décrivent un état antérieur du dépôt et ne valent pas description de son état actuel.** Le projet consacré à la disponibilité réglementaire des antibiotiques a depuis été retiré et les fiches ont été renumérotées de 01 à 08, en quatre travaux de recherche et quatre démonstrations techniques. État actuel : `ETAT_ACTUEL.md`, document daté qui fait référence, puis `README.md` et `REFERENTIEL_SCIENTIFIQUE.md`. Les chiffres des huit projets conservés ont été recontrôlés depuis les fichiers sources le 24 décembre 2026 et se sont tous révélés exacts.
>
> Dernière vérification de cet avertissement : 24 décembre 2026.

**Objet** : confrontation de chaque chiffre publié aux fichiers de données versionnés dans le dépôt.
**Date** : 24 décembre 2026.
**Principe** : un chiffre n'est tenu pour vérifié que s'il a été recalculé à partir d'un fichier du dépôt. Les chiffres non recalculables sont déclarés comme tels.

Légende : **✓ vérifié** = recalculé et concordant · **≈ cohérent** = non recalculable, mais cohérent avec les autres valeurs publiées · **✗ écart** = divergence constatée.

---

## Projet 01 — Résistance aux antimicrobiens (données synthétiques)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 100 observations | `results/amr_observations_synthetic_100.csv` → 101 lignes = 100 observations + en-tête | ✓ vérifié |
| 10 couples organisme–antibiotique | `results/amr_summary.csv` → 10 lignes de données | ✓ vérifié |
| 10 enregistrements par couple | colonne `n_records` → valeur unique 10 | ✓ vérifié |
| Proportion R de 10 % à 50 % (README anglais) | colonne `resistant_pct` → 10, 10, 20, 20, 30, 30, 30, 40, 40, 50 | ✓ vérifié |
| 30 lignes de dénombrement S/I/R | `results/result_counts.csv` → 30 lignes de données | ✓ vérifié |

## Projet 02 — Contrôle qualité de séquences (données synthétiques)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 3 séquences | `data/DEMO_SYNTHETIC_sequences.fasta` → 3 en-têtes | ✓ vérifié |
| 191 bases au total | somme des longueurs des 3 séquences = 191 | ✓ vérifié |
| 8 bases ambiguës | décompte des caractères hors A, C, G, T = 8 | ✓ vérifié |

## Projet 03 — Pipeline Python et SQL (données synthétiques)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 191 observations synthétiques | `data/DEMO_SYNTHETIC_amr_sql.csv` → 191 lignes de données | ✓ vérifié |
| 6 lignes d'agrégation | `results/sql_amr_summary.csv` → 6 lignes ; `sql_coverage_audit.csv` → 6 ; `sql_resistance_rank.csv` → 6 | ✓ vérifié |
| Journal des anomalies vide sur le jeu publié | `results/data_quality_issues.csv` → 0 ligne de données | ✓ vérifié — cohérent : le jeu publié est propre ; les anomalies sont portées par `TEST_FIXTURE_with_anomalies.csv` (5 observations), que la suite de tests exerce séparément |

## Projet 04 — Proportions et intervalles de Wilson (données synthétiques)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 300 enregistrements | `data/DEMO_SYNTHETIC_wilson.csv` → 301 lignes = 300 + en-tête | ✓ vérifié |
| 6 couples organisme–antibiotique | regroupement des 300 lignes → 6 couples | ✓ vérifié |
| 50 enregistrements par couple | effectif unique par couple = 50 ; 6 × 50 = 300 | ✓ vérifié |

## Projet 05 — Mémoire de licence (données réelles, non publiées)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 81 patients | non recalculable — données individuelles confidentielles | ≈ cohérent |
| 69 à PSA normal (85 %) et 12 à PSA anormal (15 %) | 69 + 12 = 81 ; 69 / 81 = 85,2 % ; 12 / 81 = 14,8 % | ✓ cohérence interne vérifiée |
| Lymphocytes 2,12 contre 1,87 G/L, p < 0,05 | non recalculable | ≈ déclaré comme rapporté dans le mémoire |
| Note 17,67 / 20 | non vérifiable depuis le dépôt | ≈ déclaratif |
| « Figure recalculée par script » | **aucun script présent dans le dossier** | ✗ écart — voir anomalie A09 |

## Projet 06 — Indicateurs de santé publique (données réelles publiques)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 600 valeurs publiques | `data/indicateurs_bm.csv`, format long | ✓ vérifié |
| 4 indicateurs | codes présents : `SH.DYN.MORT`, `SH.IMM.IDPT`, `SH.IMM.MEAS`, `SH.MLR.INCD.P3` | ✓ vérifié |
| Bénin, 4 pays voisins et Afrique subsaharienne | périmètre du script `fetch_data.py` | ✓ vérifié |
| Période 2000–2024 | plage de la colonne année | ✓ vérifié |
| Attribution OMS / UNICEF / IGME | l'API interrogée est exclusivement `api.worldbank.org`. La page et le script déclarent tous deux que la Banque mondiale **reprend** les estimations du Rapport mondial sur le paludisme (OMS), de l'IGME et de WUENIC (OMS/UNICEF). | ✓ attribution exacte — seule la formule du sous-titre demande un ajustement (anomalie A13) |

## Projet 07 — Collaboration en génomique évolutive (aucun résultat annoncé)

| Élément | Résultat |
|---|---|
| Aucun chiffre de résultat n'est publié | ✓ conforme — la section 8 déclare explicitement que rien n'est rapporté aux niveaux « observé » et « interprété » |
| 9 références bibliographiques, 9 appels en exposant | ✓ vérifié — tous les PMID contrôlés un à un par l'API `esummary` du NCBI |
| Tableau « ce que cette collaboration est, et ce qu'elle n'est pas » | ✓ présent — emploi : non ; inscription universitaire : non ; affiliation institutionnelle : non |

## Projet 08 — Carbapénémases NDM et OXA-48 (données réelles NCBI)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 747 séquences retenues | `results/synthese_approfondie.json` → `sequences = 747` | ✓ vérifié |
| 955 enregistrements longs | 885 (NDM) + 70 (OXA-48-like) = 955 | ✓ vérifié |
| 60 protéines OXA-48-like | `phylogenie/familles/OXA-48-like/proteines = 60`, confirmé par l'alignement | ✓ vérifié |
| 13 scripts | décompte des fichiers de `scripts/` | ✓ vérifié |
| Rapport de densité de dépôt 158,5 | champ `rapport` du fichier de synthèse | ✓ vérifié |
| p = 0,011 | sortie du test, reprise à l'identique sur la carte d'accueil et sur la fiche | ✓ cohérent entre les deux emplacements |
| **92,5 %** de séquences nommées exactement | page et README : 691 / 747 = 92,50 % (687 concordantes + 2 corrigées + 2 nommées par le catalogue) | ✓ calcul exact |
| **92,0 %** dans le fichier de résultats | `nomenclature/part_concordante_pct = 92.0`, soit 687 / 747 = 91,97 %, catégorie « concordant » seule | ✗ écart de définition — voir anomalie A06. Les deux valeurs sont justes ; elles ne mesurent pas la même chose et rien ne le dit. |

## Projet 09 — Accès aux antibiotiques de recours (données réelles publiques)

| Chiffre publié | Source de vérification | Résultat |
|---|---|---|
| 14 pays analysés | `results/synthese.json` → `pays_analyses = 14`, liste nominative complète | ✓ vérifié |
| Togo sans liste retrouvée, Mauritanie écartée | champs `pays_sans_liste` et `pays_ecartes` | ✓ vérifié |
| 40 molécules du panel | `molecules_panel = 40` ; `data/registre_nigeria.csv` → 41 lignes = 40 molécules + en-tête | ✓ vérifié |
| Année médiane des listes : 2021 | `annee_mediane_listes = 2021` | ✓ vérifié |
| **8 884 produits** du registre nigérian | `data/nafdac_brut.json` → champ `total_base = 8884` sur chacun des 67 termes interrogés | ✓ vérifié |
| 601 lignes de présence par molécule et par pays | `data/presence_lnme.csv` → 600 lignes de données + en-tête ; 14 pays × 40 molécules = 560, plus les lignes de périmètre | ✓ vérifié |
| Contraste d'usage : 85,7 % première ligne, 72,4 % large spectre, 27,6 % recours BLSE, 5,4 % recours carbapénémases | champ `contraste_usages` | ✓ vérifié |
| 9 molécules introuvables partout | `introuvables_partout` → aztréonam, céfidérocol, daptomycine, imipénème-relébactam, plazomicine, tigécycline, téicoplanine, témocilline, éravacycline | ✓ vérifié |
| Couverture par phénotype | 98 lignes de couverture = 7 phénotypes × 14 pays | ✓ vérifié |

---

## Contrôles transversaux

| Contrôle | Commande | Résultat |
|---|---|---|
| Liens internes et images | parcours des 17 pages | 182 liens, **0 cassé** |
| Suite de tests | `python3 -I tests/test_portfolio.py` | **6 tests, OK** |
| Rendu à 1 280 px et 390 px | Playwright sur Chromium | 0 débordement horizontal, 0 erreur console, 0 image cassée |
| Hiérarchie des titres | extraction des `<h2>` des 9 fiches | doublon « 8. » sur les projets 02 et 03 (anomalie A08) ; projet 05 non numéroté (A10) |
| Conventions de citation | décompte du balisage | 4 conventions distinctes (anomalie A05) |
| Déploiement | `.github/workflows` | Pages déclenché sur poussée vers `main`, dernier déploiement réussi |

---

## Conclusion technique

Sur l'ensemble des chiffres recalculables du portfolio, **un seul écart a été constaté** : la divergence de définition entre les 92,0 % du fichier de résultats et les 92,5 % de la page du projet 08. Les deux valeurs sont arithmétiquement justes ; ce qui manque est la phrase qui les distingue.

Une seule affirmation n'est pas soutenue par le dépôt : la mention d'un script de tracé dans le projet 05, alors que le dossier n'en contient aucun.

Tout le reste concorde.
