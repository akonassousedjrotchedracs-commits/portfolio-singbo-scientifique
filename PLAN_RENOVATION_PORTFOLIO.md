# Plan de rénovation du portfolio

**Statut à la rédaction** : proposé, non engagé.
**Statut actuel** : **exécuté**, puis dépassé par le retrait du neuvième projet. Document historique, conservé pour la traçabilité ; il ne décrit pas l'état actuel du dépôt.
**Dernière vérification de ce statut** : 24 décembre 2026.
**Documents de référence** : `AUDIT_COMPLET_PORTFOLIO.md`, `AUDIT_TECHNIQUE_RESULTATS.md`, `REFERENTIEL_SCIENTIFIQUE.md`, `CHARTE_REDACTIONNELLE.md`.
**Branche prévue** : `renovation-scientifique-portfolio`. Aucune poussée sur `main`. Une pull request descriptive, non fusionnée sans validation humaine.

---

## Ordre de priorité

L'ordre retenu suit l'importance des travaux pour un dossier de candidature en master de recherche, et non l'ordre des numéros : **07, 08, 09, 05, 06, puis 01 à 04**. Les travaux sur données réelles passent avant les démonstrations techniques.

---

## Phase 1 — Audit intégral sans modification

**Fait.** Livrables : `AUDIT_COMPLET_PORTFOLIO.md` et `AUDIT_TECHNIQUE_RESULTATS.md`. 15 anomalies relevées, aucune de gravité critique, aucune fabrication de résultat détectée.

## Phase 2 — Fondations éditoriales

Mise en place des deux référentiels (`REFERENTIEL_SCIENTIFIQUE.md`, `CHARTE_REDACTIONNELLE.md`) et nettoyage des reliquats techniques.

| # | Action | Anomalie | Fichiers |
|---|---|---|---|
| 2.1 | Supprimer le bloc `<details hidden>` contenant l'ancienne page dupliquée (51 634 octets, 57 % du fichier) | A01 | `project_01_antimicrobial_resistance/index.html` |
| 2.2 | Corriger les 5 appels bibliographiques nus en exposants conformes | A05 | `project_08_carbapenemases/index.html` |
| 2.3 | Renuméroter la seconde section « 8. » en « 9. » | A08 | `project_02/index.html`, `project_03/index.html` |
| 2.4 | Renommer « 1. Pourquoi quantifier l'incertitude ? » | A14 | `project_04/index.html` |
| 2.5 | Nommer distinctement les deux taux du projet 08 et expliciter leur différence | A06 | fiche, README et fichier de synthèse du projet 08 |
| 2.6 | Ajuster le sous-titre du projet 06 sur l'attribution exacte des sources | A13 | `project_06/index.html` |
| 2.7 | Créer un glossaire et développer chaque sigle à sa première occurrence | A11 | nouveau `GLOSSAIRE.md` et page dédiée, puis les 9 fiches |

## Phase 3 — Travaux sur données réelles, par ordre de priorité

### 3.1 — Projet 07, collaboration en génomique évolutive
Fiche et README créés lors de la phase précédente du travail, non encore versés. À verser en l'état : objectif général, cadre de la collaboration, tableau « ce qu'elle est et ce qu'elle n'est pas », trois niveaux de preuve, 9 références vérifiées.

### 3.2 — Projet 08, carbapénémases
Déjà révisé sur le titre, l'objectif général, la section 7 restructurée en 7.1 à 7.4 et les transitions. Restent : les 5 appels nus (2.2), la définition des deux taux (2.5), les sigles (2.7).

### 3.3 — Projet 09, accès aux antibiotiques de recours
| Action | Détail |
|---|---|
| Objectif général | Distinguer explicitement les trois notions : inscription à une liste nationale, autorisation de mise sur le marché, disponibilité physique et financière. |
| Tableau de couverture | Rendre lisible la couverture par phénotype et par pays. |
| Caveat nigérian | Le faire figurer au **résumé** et à la **conclusion**, pas seulement en section 9. |
| Reformulation | « Un antibiogramme n'a de valeur que s'il existe une molécule à prescrire derrière » → formulation vérifiable (voir charte, § 4). |
| Trois niveaux de preuve | Restructurer la section d'interprétation. |

*Note d'exécution : un script de correction avait été préparé lors de la phase précédente et avait échoué sur une ancre textuelle erronée. L'ancre correcte est « confrontés aux 8 884 produits du registre nigérian des autorisations de mise sur le marché. » Aucune modification n'a été écrite par ce script.*

### 3.4 — Projet 05, mémoire de licence
| Action | Détail |
|---|---|
| Objectif général | « Étudier les variations de certains marqueurs biologiques associés à l'inflammation selon le niveau de PSA total chez des patients présentant des troubles prostatiques. » |
| Limite à ajouter | L'étude **ne distingue pas** hypertrophie bénigne, prostatite et cancer de la prostate. |
| Statistique | Examiner la présentation en moyenne ± erreur standard associée à un test de Mann–Whitney, et expliciter ce que ce couplage permet et ne permet pas de conclure. |
| Traçabilité | Verser le script de tracé, ou retirer la mention d'un script absent (A09). |
| Structure | Numéroter les sections comme les huit autres fiches (A10). |

### 3.5 — Projet 06, santé publique
| Action | Détail |
|---|---|
| Précaution 1 | La couverture vaccinale est une **estimation** (WUENIC), non un décompte. |
| Précaution 2 | L'écart DTC3 / rougeole est un **signal descriptif**, non une mesure d'abandon individuel. |
| Appels bibliographiques | La liste existe, les appels manquent : les introduire (A05). |
| Sous-titre | Attribution exacte des sources (2.6). |

## Phase 4 — Démonstrations techniques, projets 01 à 04

| Projet | Action |
|---|---|
| 01 | Séparer nettement trois registres aujourd'hui mêlés : rappel scientifique, démonstration informatique, résultats sur données synthétiques. |
| 02 | Distinguer quatre opérations distinctes : contrôle qualité FASTA, contrôle qualité FASTQ, recherche de cadres de lecture ouverts, annotation fonctionnelle. Énoncer qu'un cadre de lecture ouvert n'est pas une preuve de fonction. |
| 03 | Renumérotation (2.3). Expliciter que le journal d'anomalies est vide sur le jeu publié parce que les anomalies sont portées par la fixture de test. |
| 04 | Renommage du titre de section (2.4). Préciser que l'intervalle de Wilson ne corrige **ni le biais de sélection ni la dépendance des observations**. |
| 01 à 04 | Reporter dans les README français les quatre précisions chiffrées présentes seulement en anglais (A15). |

## Phase 5 — Trois niveaux de preuve dans toutes les fiches

Extension aux projets 01 à 06 et 09 de la structure déjà en place sur 07 et 08 (A12).

## Phase 6 — Documentation et version anglaise

| # | Action | Anomalie |
|---|---|---|
| 6.1 | Réécrire la ligne du projet 08 dans `README_EN.md` racine | A03 |
| 6.2 | Étendre `docs/METHODOLOGIE_ET_RESULTATS_FR.md` et sa version anglaise aux projets 05 à 09, ou restreindre explicitement leur titre au périmètre couvert | A04 |
| 6.3 | Créer les `README_EN.md` manquants pour les projets 06, 07, 08 et 09 | A02 |
| 6.4 | Reprendre `documentation.html` et `documentation-en.html` | — |
| 6.5 | Synchroniser le README racine avec les neuf fiches | — |
| 6.6 | Articuler la section Engagements au parcours scientifique | — |

**Point d'arbitrage** : la création de pages projet complètes en anglais (`index-en.html` pour les neuf fiches) double le volume à maintenir. Le plan retient par défaut l'option des README_EN, plus soutenable. Cette décision vous revient.

## Phase 7 — Vérification et livraison

| # | Contrôle |
|---|---|
| 7.1 | `python3 -I tests/test_portfolio.py` — extension aux projets 05 à 09 (A07) |
| 7.2 | Résolution des 182 liens internes |
| 7.3 | Rendu Playwright à 1 280 px et 390 px : débordement, hiérarchie des titres, tableaux, figures, erreurs console |
| 7.4 | Contrôle NCBI de chaque référence bibliographique |
| 7.5 | Recalcul de chaque chiffre publié contre les fichiers de données |
| 7.6 | `CHANGELOG_RENOVATION.md` et `RAPPORT_FINAL_RENOVATION.md` |
| 7.7 | Pull request descriptive, **non fusionnée** sans validation |

---

## Point de vigilance sur l'état du dépôt

Le répertoire de travail contient actuellement **23 fichiers modifiés non commités** et un dossier non suivi (`project_07_genomique_evolutive/`), soit 85 insertions et 47 suppressions. Ces modifications portent notamment les corrections d'intitulé du diplôme, de la date de prise de fonction et du titre « Revue de littérature ».

Ces changements doivent être commités avant l'ouverture de la branche de rénovation, faute de quoi ils risquent d'être perdus ou dupliqués. C'est la première action à conduire après validation.
