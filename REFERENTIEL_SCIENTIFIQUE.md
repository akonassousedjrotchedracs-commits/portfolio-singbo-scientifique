# Référentiel scientifique du portfolio

**Objet** : liste de référence des faits, intitulés et chiffres du portfolio. Toute page, tout README et toute version anglaise doit s'y conformer mot pour mot. En cas de divergence entre deux fichiers du dépôt, ce document fait foi.

**Règle d'usage** : aucune donnée ne figure ici si elle n'est pas attestée. Rien ne doit être ajouté à ce référentiel par déduction, par analogie ou par inférence depuis un autre fichier.

---

## 1. Identité

| Élément | Formulation exacte à employer | Formulations proscrites |
|---|---|---|
| Nom | Akonassou Sèdjro Tchédrac Singbo | — |
| Diplôme | **Licence en Biotechnologie médicale (2021–2024)** | « Licence professionnelle », « Licence pro », « Professional Licence », « Professional Bachelor's Degree » |
| Établissement | École Nationale Supérieure des Biosciences et Biotechnologies Appliquées (ENSBBA), Université Nationale des Sciences, Technologies, Ingénierie et Mathématiques (UNSTIM), Dassa-Zoumè, Bénin | — |
| Fonction | **Inspecteur d'actions sanitaires en analyse biomédicale (IAS/ABM)** | « Analyste biomédical », « technicien de laboratoire » |
| Affectation | Service de laboratoire, Centre Hospitalier Universitaire de la Mère et de l'Enfant Lagune (CHU-MEL), Cotonou | — |
| Prise de fonction | **depuis juillet 2026** | « depuis août 2026 » |
| Téléphone de signature | +229 01 59 74 54 73 | — |

L'expression « Janv. – août 2026 » demeure valide : elle désigne l'engagement au Forum Social Mondial, non la prise de fonction.

## 2. Positionnement scientifique

Trois dimensions, dans cet ordre :

> Biotechnologie médicale · Microbiologie et génomique bactériennes · Bioinformatique appliquée à la santé

## 3. Décompte des travaux

> 9 fiches de projet : 5 travaux sur données réelles, dont une collaboration en cours, et 4 démonstrations techniques sur données synthétiques.

Répartition : données réelles → projets 05, 06, 07, 08, 09. Données synthétiques → projets 01, 02, 03, 04. Le dossier `project_10_pan_ram_benin` n'est pas un projet du portfolio et ne doit pas être compté.

## 4. Mémoire de licence (projet 05)

| Élément | Valeur |
|---|---|
| Effectif | 81 patients, hommes de 40 ans et plus |
| Lieu | CHUD Ouémé-Plateau |
| Période de collecte | 2023–2024 |
| Répartition | 69 à PSA normal (85 %), 12 à PSA anormal (15 %) |
| Marqueurs mesurés | PSA total, CRP, numération formule sanguine |
| Résultat rapporté | lymphocytes 2,12 contre 1,87 G/L, p < 0,05 ; pas de différence pour les leucocytes, les neutrophiles et la CRP |
| Statistique | moyenne ± erreur standard de la moyenne, test de Mann–Whitney, seuil de 5 % |
| Note | 17,67 / 20 |
| Statut des données | individuelles confidentielles, non publiées, non vérifiables de façon indépendante |
| Limite à énoncer | l'étude **ne distingue pas** hypertrophie bénigne, prostatite et cancer de la prostate |

## 5. Chiffres des travaux sur données réelles

### Projet 06 — indicateurs de santé publique
600 valeurs publiques · 4 indicateurs (`SH.DYN.MORT`, `SH.IMM.IDPT`, `SH.IMM.MEAS`, `SH.MLR.INCD.P3`) · Bénin, 4 pays voisins et Afrique subsaharienne · 2000–2024 · source : API de la Banque mondiale, qui diffuse les estimations OMS, UNICEF et IGME.

Deux précautions à énoncer : la couverture vaccinale est une **estimation** (WUENIC) et non un décompte ; l'écart DTC3 / rougeole est un **signal descriptif** et non une mesure d'abandon individuel.

### Projet 08 — carbapénémases NDM et OXA-48
747 séquences retenues · 955 enregistrements longs (885 NDM + 70 OXA-48-like) · 60 protéines OXA-48-like · 13 scripts · rapport de densité de dépôt 158,5 · p = 0,011 · 92,5 % de séquences nommées exactement (691 / 747) · 92,0 % de concordance stricte (687 / 747).

### Projet 09 — accès aux antibiotiques de recours
14 pays analysés · Togo sans liste retrouvée · Mauritanie écartée · 40 molécules au panel · année médiane des listes 2021 · 8 884 produits au registre nigérian des autorisations de mise sur le marché · 9 molécules introuvables dans les 14 pays · 7 phénotypes de résistance.

Caveat à faire figurer au résumé **et** à la conclusion : un seul registre d'autorisations a pu être interrogé, celui du Nigeria ; la lecture en matière de disponibilité ne vaut strictement que pour ce pays.

Trois notions à ne jamais confondre : **inscription** à une liste nationale de médicaments essentiels ≠ **autorisation de mise sur le marché** ≠ **disponibilité physique et financière**.

## 6. Chiffres des démonstrations techniques

| Projet | Chiffres |
|---|---|
| 01 | 100 observations synthétiques · 10 couples organisme–antibiotique · 10 enregistrements par couple · proportion R de 10 % à 50 % |
| 02 | 3 séquences synthétiques · 191 bases · 8 bases ambiguës |
| 03 | 191 observations synthétiques · 6 lignes d'agrégation · journal d'anomalies vide sur le jeu publié · 5 observations dans la fixture d'anomalies |
| 04 | 300 enregistrements synthétiques · 6 couples · 50 enregistrements par couple |

Chaque fiche doit porter la mention que les données sont synthétiques et qu'elles ne décrivent aucun patient, ni le CHU-MEL, ni aucun établissement réel.

## 7. Collaboration en génomique évolutive (projet 07)

**Ce qu'elle est** : une collaboration de recherche en cours.
**Ce qu'elle n'est pas** : un emploi ; une inscription universitaire ; une affiliation institutionnelle.

Aucun résultat n'est publié. La fiche doit continuer de déclarer que rien n'est rapporté aux niveaux « observé » et « interprété ».

## 8. Interdits absolus

Ne jamais produire, ni par déduction, ni par analogie, ni pour combler un vide :

- un résultat, un effectif, une méthode, une référence bibliographique, une expérience, une compétence, une affiliation, une publication, un diplôme, une collaboration ;
- une hypothèse présentée comme un résultat démontré ;
- une association présentée comme une causalité ;
- une analyse descriptive présentée comme une étude expérimentale ;
- des données synthétiques présentées comme cliniques ;
- une collaboration en cours présentée comme une affiliation officielle.

Ne jamais supprimer une limite méthodologique déjà énoncée.

## 9. Vérification des références bibliographiques

Toute référence doit être contrôlée avant publication par l'API `esummary` du NCBI (`db=pubmed`, `retmode=json`) et le titre retourné comparé au titre cité. Trois références fausses ont déjà été interceptées par ce contrôle au cours de la constitution du projet 07 : les identifiants 20418140, 26206567 et 12007400 renvoyaient à des articles sans rapport avec le sujet. Le contrôle est obligatoire, pas facultatif.
