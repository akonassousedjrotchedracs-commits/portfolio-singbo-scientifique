# Audit intégral du portfolio scientifique — phase 1

> **Document historique — audit de phase 1.** Rédigé lorsque le portfolio comptait neuf projets.
>
> **Les constats ci-dessous décrivent un état antérieur du dépôt et ne valent pas description de son état actuel.** Le projet consacré à la disponibilité réglementaire des antibiotiques a depuis été retiré et les fiches ont été renumérotées de 01 à 08, en quatre travaux de recherche et quatre démonstrations techniques. État actuel : `ETAT_ACTUEL.md`, document daté qui fait référence, puis `README.md` et `REFERENTIEL_SCIENTIFIQUE.md`.
>
> Dernière vérification de cet avertissement : 24 décembre 2026.

**Dépôt** : `akonassousedjrotchedracs-commits/portfolio-singbo-scientifique`
**État audité** : commit `863abf8`, répertoire de travail inclus
**Date de l'audit** : 24 décembre 2026
**Nature de cette phase** : lecture et vérification uniquement. Aucun fichier existant du dépôt n'a été modifié au cours de cette phase.

---

## 1. Méthode suivie

L'audit n'a pas consisté à parcourir une arborescence. Quatre opérations ont été conduites :

1. **Lecture du contenu rendu.** Le texte de chaque page a été extrait de son balisage, puis relu phrase par phrase pour les projets 01 à 09.
2. **Confrontation des chiffres publiés aux fichiers de données.** Chaque effectif, pourcentage et dénombrement annoncé sur une page ou dans un README a été recalculé à partir des CSV, JSON et FASTA versionnés. Le détail figure dans `AUDIT_TECHNIQUE_RESULTATS.md`.
3. **Comparaison des versions.** Pour chaque projet, la fiche HTML, le README français et, lorsqu'il existe, le README anglais ont été comparés entre eux et avec la carte correspondante de la page d'accueil.
4. **Contrôles techniques.** Résolution des liens internes, exécution de la suite de tests, inspection du balisage (hiérarchie des titres, numérotation, conventions de citation).

---

## 2. Inventaire

| Catégorie | Décompte |
|---|---|
| Pages HTML | 17 |
| Fiches de projet publiées | 9 (projets 01 à 09) |
| Dossier non publié | 1 (`project_10_pan_ram_benin`, qui se déclare lui-même hors portfolio) |
| Scripts Python | 32 |
| Fichiers SQL | 2 |
| Documents Markdown | 30 |
| Jeux de données CSV | 38 |
| Fichiers JSON | 21 |
| Figures PNG | 31 · photographies JPG | 19 · schémas SVG | 6 |
| Arbres Newick | 8 · alignements FASTA | 14 |

Répartition des scripts par projet : 01 → 1 ; 02 → 2 ; 03 → 1 script et 2 fichiers SQL ; 04 → 1 ; 05 → **0** ; 06 → 2 ; 07 → 0 ; 08 → 13 ; 09 → 5 ; 10 → 5 ; outillage → 1 ; tests → 1.

Volumes : projet 09 = 62 Mo, projet 08 = 32 Mo, projet 01 = 2,8 Mo, projet 10 = 2,6 Mo.

---

## 3. Résultat central de l'audit

**Aucune fabrication de résultat n'a été détectée.** Tous les chiffres publiés qui pouvaient être recalculés à partir des données versionnées l'ont été, et ils concordent. Aucune hypothèse n'est présentée comme un résultat démontré, aucune donnée synthétique n'est présentée comme clinique, aucune collaboration n'est présentée comme une affiliation. Les limites méthodologiques sont présentes et, sur les projets 07, 08 et 09, elles sont explicites.

Les anomalies relevées sont de nature éditoriale, structurelle et documentaire. Aucune ne relève de l'intégrité scientifique au sens strict. Deux d'entre elles touchent cependant la lisibilité d'un dossier de candidature et doivent être traitées en priorité.

---

## 4. Anomalies classées

### Gravité ÉLEVÉE

| Id | Fichier | Section | Problème | Preuve | Conséquence | Correction proposée | Statut |
|---|---|---|---|---|---|---|---|
| A01 | `project_01_antimicrobial_resistance/index.html` | Après « Script Python complet » | Une copie intégrale d'une version antérieure de la page est encapsulée en HTML échappé dans un bloc `<details hidden>` intitulé « Ancien contenu HTML imbriqué, masqué ». | Le bloc pèse 51 634 octets sur 90 859, soit **57 % du fichier** ; il contient 1 899 occurrences de `&lt;`, dont un `<!doctype html>` complet et l'ancien titre « 3. Revue de lecture ». | Page deux fois plus lourde que nécessaire ; contenu obsolète dupliqué et potentiellement indexable ; trace visible d'une réparation antérieure mal terminée. | Supprimer le bloc. Le script de reproduction reste accessible par le lien `scripts/reproduce.py` placé juste au-dessus. | À traiter |
| A02 | Ensemble du dépôt | Version anglaise | **Aucune fiche de projet n'existe en anglais.** Les neuf pages projet n'ont pas d'équivalent `index-en.html`. `README_EN.md` n'existe que pour les projets 01 à 05 ; il manque pour 06, 07, 08, 09 et 10. | Recensement des fichiers : `project_06` à `project_10` ne contiennent aucun `README_EN.md`. | Un évaluateur anglophone n'accède à aucun des cinq travaux sur données réelles, c'est-à-dire précisément aux projets les plus substantiels. | Décider du périmètre anglais : soit des README_EN pour 06 à 09, soit des pages complètes. La première option est atteignable ; la seconde double le volume à maintenir. | À arbitrer |
| A03 | `README_EN.md` (racine) | Ligne du projet 08 | Le descriptif anglais porte l'ancien titre et l'ancien périmètre : « NDM and OXA-48 carbapenemases — 747 real NCBI sequences: phylogeny, public-deposit quality, association tests (French) ». | Comparaison avec `README.md` français, qui mentionne la diversité allélique, le contexte génétique et la représentativité, ainsi que les chiffres 2021 et 955, absents de la version anglaise. | Les deux versions du dépôt décrivent le même projet différemment ; la version anglaise décrit un travail qui n'existe plus sous cette forme. | Réécrire la ligne 08 à partir du titre et de l'objectif général actuels. | À traiter |
| A04 | `docs/METHODOLOGIE_ET_RESULTATS_FR.md` et `docs/METHODOLOGY_AND_RESULTS_EN.md` | Intégralité | Les deux documents (61 lignes chacun) ne couvrent que les projets 01 à 04. Les projets 05 à 09 n'y figurent pas. | Lecture intégrale des deux fichiers. | Le document qui se présente comme la méthodologie du portfolio en décrit moins de la moitié, et pas la moitié la plus consistante. | Étendre aux projets 05 à 09, ou renommer en indiquant explicitement le périmètre couvert. | À traiter |

### Gravité MOYENNE

| Id | Fichier | Section | Problème | Preuve | Conséquence | Correction proposée | Statut |
|---|---|---|---|---|---|---|---|
| A05 | Toutes les fiches | Appareil bibliographique | Quatre conventions de citation coexistent. Projets 01 à 05 : aucun appel numéroté ni liste normalisée, les sources sont une liste `<ol>` sans ancrage. Projet 06 : liste `references` présente mais **zéro appel** dans le texte. Projet 08 : 30 appels corrects en exposant **plus 5 appels nus** `<a href="#references">[n]</a>` sans l'enveloppe `ref-call`. Projets 07 et 09 : uniformes. | Décompte du balisage sur les neuf fiches. Les cinq appels nus du projet 08 portent les numéros [1], [25], [27] et [28]. | Les cinq appels nus s'affichent en taille normale au fil du texte, au lieu de l'exposant utilisé partout ailleurs sur la même page. Sur les projets 01 à 06, le lecteur ne peut pas relier une affirmation à sa source. | Adopter la convention des projets 07 à 09 : `<sup class="ref-call">`. Corriger d'abord les cinq appels nus du projet 08, puis introduire les appels sur 06, puis sur 01 à 05. | À traiter |
| A06 | `project_08_carbapenemases/results/synthese_approfondie.json` contre la fiche et le README | Nomenclature | Le fichier de résultats porte `part_concordante_pct = 92.0` (687 / 747, catégorie « concordant » seule) ; la page et le README affichent **92,5 %** (691 / 747, soit 687 concordants + 2 corrigées + 2 nommées par le catalogue). Les deux valeurs coexistent sans explication. | Lecture du JSON et de la page. | Un lecteur qui ouvre le fichier de résultats, comme le portfolio l'y invite, trouve un chiffre différent de celui de la page. | Nommer les deux indicateurs distinctement et publier les deux, ou aligner le champ du JSON sur la définition retenue dans le texte. La correction porte sur la définition, non sur les données. | À traiter |
| A07 | `tests/test_portfolio.py` | Couverture | Les six tests couvrent les projets 01 à 04 et la résolution des liens internes. **Aucun test ne porte sur les projets 05 à 09**, c'est-à-dire sur les travaux qui portent le plus de chiffres. | Noms des tests : fixture du projet 01, FASTA et FASTQ du projet 02, audit du pipeline du projet 03, intervalle de Wilson du projet 04, liens et images. | Les chiffres les plus exposés du portfolio ne sont protégés par aucune vérification automatique contre une régression. | Ajouter des tests d'assertion sur les valeurs publiées des projets 08 et 09 : 747 séquences, 955 enregistrements longs, 8 884 produits, 14 pays, 40 molécules. | À traiter |
| A08 | `project_02_bacterial_sequence/index.html`, `project_03_sql_advanced/index.html` | Titres de niveau 2 | Chaque fiche comporte **deux titres numérotés « 8. »** : « 8. Interprétation et limites » puis « 8. Conclusion ». | Extraction des `<h2>` des neuf fiches : doublon de numérotation détecté sur 02 et 03 uniquement. | Numérotation fausse sur deux fiches sur neuf. | Renuméroter la conclusion en « 9. ». | À traiter |
| A09 | `project_05_memoire_soutenance_prostate/` | Reproductibilité | La fiche annonce « figure recalculée par script », mais **aucun script n'existe dans le dossier**. Il contient seulement `index.html`, deux README, `figure_marqueurs.png` et trois photographies. | Recensement des fichiers du dossier. | Une affirmation de traçabilité que le dépôt ne soutient pas. | Soit verser le script de tracé avec les valeurs agrégées en entrée, soit écrire que la figure a été tracée à partir des valeurs agrégées du mémoire, sans annoncer un script absent. | À traiter |
| A10 | `project_05_memoire_soutenance_prostate/index.html` | Structure | Seule fiche dont **aucune section n'est numérotée**, alors que les huit autres suivent une numérotation continue. | Extraction des `<h2>` : onze titres, aucun préfixe numérique. | Rupture de convention visible dès l'ouverture de la fiche. | Numéroter les sections comme les autres fiches. | À traiter |
| A11 | Toutes les pages | Terminologie | **Aucun glossaire n'existe** et les acronymes ne sont pas développés à leur première occurrence. BLSE apparaît 25 fois, SARM 16, PADR 15, ABRC 15, ERV 15, LNME 3, IAS/ABM 2. | Recherche textuelle sur l'ensemble des pages ; aucune occurrence de « glossaire » ou « glossary ». | Un jury non spécialiste de la résistance bactérienne perd le fil des projets 08 et 09. | Créer un glossaire, et développer chaque sigle à sa première occurrence dans chaque fiche. | À traiter |
| A12 | Projets 01 à 06 | Statut des énoncés | La distinction explicite entre **observation, interprétation et hypothèse** n'est formalisée que dans les projets 07 (section 8) et 08 (section 7, en 7.1 à 7.4). Les autres fiches mélangent les trois registres sans les nommer. | Lecture comparée des sections de résultats et de discussion des neuf fiches. | Le lecteur doit déduire lui-même ce qui est mesuré, ce qui est interprété et ce qui est conjecturé. | Étendre la structure des projets 07 et 08 aux fiches 01 à 06 et 09. | À traiter |

### Gravité FAIBLE

| Id | Fichier | Section | Problème | Preuve | Conséquence | Correction proposée | Statut |
|---|---|---|---|---|---|---|---|
| A13 | `project_06_sante_publique/index.html` | Sous-titre et balise de description | Le sous-titre annonce « analyse de données publiques OMS, UNICEF et Banque mondiale », formule qui peut se lire comme trois sources interrogées séparément. | Le corps de la page attribue correctement : « 600 valeurs publiques (OMS, UNICEF, IGME via la Banque mondiale) » et précise que les séries reprennent le Rapport mondial sur le paludisme, l'IGME et les estimations OMS/UNICEF (WUENIC). Le script `fetch_data.py` n'interroge que `api.worldbank.org` et le déclare dès sa première ligne. | Risque de lecture erronée sur le sous-titre, alors que l'attribution du corps de page est exacte. | Aligner le sous-titre sur le corps : « données publiques OMS, UNICEF et IGME diffusées par la Banque mondiale ». | À traiter |
| A14 | `project_04_advanced_biomedical_analysis/index.html` | Titre de section | « 1. Pourquoi quantifier l'incertitude ? » — registre interrogatif, étranger aux conventions académiques. | Extraction des `<h2>`. | Rupture de registre à l'ouverture de la fiche. | « 1. Quantification de l'incertitude associée à une proportion ». | À traiter |
| A15 | README français des projets 01 à 04 | Précisions chiffrées | Les README anglais contiennent des précisions absentes du français : plage de 10 % à 50 % sur les dix couples (projet 01), 191 bases dont 8 ambiguës (projet 02), 300 enregistrements à raison de 50 par couple (projet 04), rappel que le projet 04 n'est pas une réanalyse des 81 patients du mémoire. | Comparaison automatique des nombres entre chaque paire de README. Les quatre précisions ont été vérifiées exactes sur les données. | La version française est, sur ces quatre points, moins précise que l'anglaise. | Reporter les quatre précisions dans les README français. | À traiter |

---

## 5. Points vérifiés conformes

Plusieurs corrections demandées par ailleurs sont **déjà en place** dans l'état actuel du dépôt, le document de revue s'étant appuyé sur une version antérieure du site.

- **Positionnement de la page d'accueil** : « Biotechnologie médicale · Microbiologie et génomique bactériennes · Bioinformatique appliquée à la santé », suivi des deux paragraphes recommandés, mot pour mot.
- **Décompte des projets** : « 9 fiches de projet : 5 travaux sur données réelles, dont une collaboration en cours, et 4 démonstrations techniques sur données synthétiques ». L'ancien compteur « 8 projets publiés » a disparu.
- **Identité** : aucune occurrence de « Licence professionnelle », « Licence pro » ni « Professional Licence ». Aucune occurrence d'« Analyste biomédical ». **Rectification (phase 6)** : cette ligne affirmait à tort qu'aucune occurrence de « Professional Bachelor's Degree » ne figurait dans le dépôt. `README_EN.md` ligne 5 portait « Professional bachelor's degree in Medical Biotechnology ». La recherche initiale avait été menée sur la forme exacte avec majuscules, et la minuscule lui a échappé. Corrigé en « Bachelor's degree in Medical Biotechnology (2021–2024) ».
- **Prise de fonction** : « août 2026 » n'apparaît plus que dans « Janv. – août 2026 », qui désigne l'engagement au Forum Social Mondial et non la prise de fonction.
- **Titres des projets 03, 04, 06 et 08** : conformes aux formulations retenues.
- **Carte du projet 08 sur l'accueil** : synchronisée avec la fiche détaillée (treize scripts, p = 0,011, objectif général identique).
- **Projet 09** : la limite tenant au registre nigérian figure en section 9 — « Un seul registre d'autorisations a pu être interrogé, celui du Nigeria […] ne vaut donc, strictement, que pour un pays ».
- **Projet 05** : la page énonce déjà que les données individuelles sont confidentielles et que « les données brutes ne sont pas disponibles pour vérification indépendante ».
- **Projet 10** : son README déclare explicitement « Ce dossier n'est pas un projet du portfolio ».
- **Légendes de la galerie** : harmonisées sur le modèle « Projet NN · domaine : description », avec la mention « (synthétique) » là où elle s'impose.
- **Liens internes** : 182 liens sur 17 pages, **aucun lien cassé**.
- **Suite de tests** : `python3 -I tests/test_portfolio.py` → 6 tests, OK.
- **Rendu** : contrôle Playwright à 1 280 px et 390 px sur les fiches révisées — aucun débordement horizontal, aucune erreur console, aucune image cassée.
- **Déploiement** : le workflow GitHub Pages se déclenche sur chaque poussée vers `main` ; le dernier déploiement a réussi.

---

## 6. Ce qui n'a pas pu être vérifié

Par honnêteté d'audit, les points suivants restent hors de portée d'une vérification interne au dépôt :

1. **Les valeurs du mémoire (projet 05).** Les données individuelles des 81 patients ne sont pas publiées, par confidentialité. Les effectifs annoncés sont cohérents entre eux (69 + 12 = 81 ; 85 % et 15 %), mais les moyennes, les erreurs standards et le résultat du test de Mann–Whitney ne peuvent être recalculés.
2. **L'état d'avancement de la collaboration INRS (projet 07).** La fiche n'annonce aucun résultat et indique explicitement, en section 8, que rien n'est rapporté aux niveaux « observé » et « interprété ». Rien n'y est donc vérifiable, et rien n'y est revendiqué.
3. **L'exhaustivité des listes nationales de médicaments essentiels (projet 09).** La page précise déjà que la liste du Togo n'a pas été retrouvée et que la Mauritanie a été écartée.
4. **La fraîcheur des registres publics.** Les extractions NCBI et NAFDAC portent une date ; leur contenu a pu évoluer depuis.

---

## 7. Synthèse

Le portfolio est **scientifiquement sain**. Les chiffres tiennent, les limites sont déclarées, les données synthétiques sont signalées comme telles, et la collaboration en cours n'est jamais présentée comme une affiliation. Ce constat est le plus important de cet audit.

Ce qui lui manque relève du soin éditorial d'un dossier de candidature : un appareil bibliographique uniforme, une version anglaise qui couvre les travaux sur données réelles, une documentation de méthode à jour, un glossaire, et l'élimination d'un reliquat technique de 51 Ko dans le projet 01.

Quinze anomalies ont été relevées : quatre de gravité élevée, huit de gravité moyenne, trois de gravité faible. Aucune de gravité critique.

Le plan de traitement figure dans `PLAN_RENOVATION_PORTFOLIO.md`. **Aucune modification ne sera engagée avant validation explicite.**
