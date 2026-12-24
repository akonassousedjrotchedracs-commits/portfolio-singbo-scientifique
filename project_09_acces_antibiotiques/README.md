# Projet 03 — Besoin thérapeutique et disponibilité réglementaire des antibiotiques de recours en Afrique de l'Ouest

*Analyse transversale de 14 listes nationales de médicaments essentiels et d'un
registre national de 8 884 produits enregistrés, toutes classes thérapeutiques.*

**Page du projet :** <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_09_acces_antibiotiques/>

## Résumé

**Contexte.** La résistance bactérienne est associée au taux de mortalité
attribuable le plus élevé du monde en Afrique de l'Ouest subsaharienne — 27,3
décès pour 100 000 habitants (PMID 35065702). Le traitement des principaux
phénotypes de résistance repose sur des molécules nommément identifiées par la
littérature (PMID 36150216, 38183224), dont la prescription en routine suppose
l'inscription à une liste nationale de médicaments essentiels et l'existence
d'une autorisation de mise sur le marché.

**Objectif.** Mesurer, phénotype par phénotype et pays par pays, l'écart entre
le besoin thérapeutique documenté et la disponibilité réglementaire des
molécules correspondantes.

**Méthodes.** Analyse transversale de documents réglementaires nationaux,
conduite le 20 décembre 2026. Quinze listes nationales de médicaments essentiels
d'Afrique de l'Ouest (millésimes 2017–2024, année médiane 2021) ont été
extraites, dont 14 exploitables après validation par quatre molécules témoins.
Une table reliant sept phénotypes de résistance à 40 molécules, requises ou
d'appoint, a été construite à partir de la littérature de traitement, chaque
ligne portant ses références. Une occurrence n'a été comptée comme inscription
que si une forme galénique et un dosage figuraient dans une fenêtre de deux
lignes. La lecture en matière de mise sur le marché ne porte que sur un seul pays :
le registre ghanéen s'étant révélé injoignable, seul celui du Nigeria a pu être
interrogé. Ce registre compte 8 884 produits toutes classes thérapeutiques
confondues ; les 67 termes de recherche y ont renvoyé 1 411 occurrences, soit
1 132 produits distincts, dont 1 029 ont été retenus pour les 40 molécules du
panel après filtre de catégorie, de voie systémique et de composants. Les
effectifs de disponibilité portent sur ces 1 029 produits, non sur les 8 884
enregistrements du registre, qui n'en constituent que le cadre d'interrogation.

**Résultats.** La part moyenne des pays inscrivant une molécule décroît de
85,7 % pour la première ligne à 72,4 % pour les molécules à large spectre,
27,6 % pour les recours contre les bêta-lactamases à spectre étendu et 5,4 %
pour les recours contre les carbapénémases. Aucun des 14 pays ne réunit les
molécules requises contre les métallo-bêta-lactamases NDM ; dix ne disposent
d'aucune option, même d'appoint, contre *Acinetobacter baumannii* résistant aux
carbapénèmes. Neuf molécules sont absentes à la fois des 14 listes et du
registre nigérian. Le seul phénotype couvert dans une majorité de pays est
*Staphylococcus aureus* résistant à la méticilline (10 sur 14).

**Conclusion.** Dans les pays étudiés, la disponibilité réglementaire des
antibiotiques varie à l'inverse de la sévérité du phénotype de résistance
qu'ils traitent. L'inscription et l'autorisation étant des conditions
nécessaires mais non suffisantes de la prescription, ces résultats constituent
un plancher de l'écart réel.

**Mots-clés :** résistance aux antimicrobiens ; accès aux médicaments ; liste
nationale de médicaments essentiels ; autorisation de mise sur le marché ;
carbapénémase ; Afrique de l'Ouest.

## Question de recherche

Pour chacun des sept phénotypes de résistance documentés en Afrique de l'Ouest,
les molécules que la littérature de traitement désigne comme nécessaires
figurent-elles dans les listes nationales de médicaments essentiels et dans les
registres d'autorisation — et l'écart constaté suit-il la hiérarchie du besoin
clinique ou celle du marché ?

Ce projet prolonge le projet 02. Celui-ci montrait qu'on ignore quelle
carbapénémase circule en Afrique de l'Ouest ; celui-ci demande si, même
informé, on pourrait traiter.

## Résultats principaux

| Groupe d'usage | Part des pays qui inscrivent la molécule (moyenne) |
| --- | --- |
| Première ligne | 85,7 % |
| Large spectre (sélectionne la résistance) | 72,4 % |
| Recours contre les BLSE | 27,6 % |
| Recours contre les carbapénémases | 5,4 % |

- **Aucun des 14 pays** n'a inscrit de quoi traiter une infection à
  métallo-bêta-lactamase NDM : l'aztréonam et le céfidérocol sont absents des
  14 listes *et* du marché nigérian, et la ceftazidime-avibactam ne figure que
  dans deux listes (Guinée-Bissau, Libéria).
- **Dix pays** n'ont aucune option, même d'appoint, contre *Acinetobacter
  baumannii* résistant aux carbapénèmes.
- **Cinq pays** n'inscrivent aucun carbapénème : Gambie, Ghana, Guinée, Mali,
  Sierra Leone.
- **Neuf molécules** sont introuvables à la fois dans les 14 listes et parmi les
  produits autorisés au Nigeria que les 67 termes de recherche ont permis de
  retrouver — dont l'aztréonam, monobactame des
  années 1980 tombée dans le domaine public, indispensable au traitement des
  métallo-enzymes.
- Seul phénotype largement couvert : *S. aureus* résistant à la méticilline
  (10 pays), pour lequel la vancomycine suffit.
- Le registre nigérian confirme la hiérarchie : 220 produits d'amoxicilline,
  157 de ceftriaxone, mais 15 de méropénème, 2 de vancomycine, et 16 molécules
  du panel à zéro.

## Données

1. **Listes nationales de médicaments essentiels** — 15 documents ministériels
   nationaux (2017–2024, année médiane 2021), soit 15 des 16 États d'Afrique de
   l'Ouest. Ce sont les actes nationaux eux-mêmes, non des estimations
   internationales. Adresse, taille et empreinte SHA-256 de chaque fichier dans
   `data/sources.json`.
2. **Registre nigérian des autorisations de mise sur le marché** (NAFDAC Green
   Book) — registre de 8 884 produits toutes classes confondues, interrogé par
   67 termes de recherche (dénominations communes et noms de marque) ;
   1 132 produits distincts renvoyés, 1 029 retenus pour le panel.

Écartés et signalés comme tels : la liste mauritanienne (océrisation à
2 témoins sur 4, non exploitable), le Togo (aucune liste trouvée), le registre
de l'agence ghanéenne (injoignable après deux tentatives).

## Méthode

Plan : analyse transversale descriptive de documents réglementaires publics, sans
intervention ni donnée individuelle. Unité d'analyse : le couple phénotype × pays
pour le critère principal — le statut de couverture — et le couple molécule ×
pays pour le critère secondaire. L'analyse n'a pas fait l'objet d'un protocole
enregistré au préalable.

- `scripts/panel.py` — table phénotype → traitement : 40 molécules,
  7 phénotypes, molécules **requises** et molécules d'**appoint**, chaque ligne
  portant les PMID des travaux qui la fondent.
- `scripts/fetch_data.py` — téléchargement idempotent des listes et
  interrogation du registre ; écrit `data/sources.json` (URL, taille, SHA-256).
- `scripts/curate.py` — extraction et validation. Une occurrence n'est comptée
  comme *inscription* que si une forme galénique **et** un dosage figurent dans
  une fenêtre de deux lignes ; sinon elle est classée *mention sans
  inscription*, colonne publiée comme trace d'audit. Détection du chapitre
  antituberculeux, translittération des graphies (français / anglais /
  portugais), océrisation des PDF sans couche de texte, validation par quatre
  molécules témoins, filtre de voie systémique et exigence des composants pour
  le registre.
- `scripts/analyse.py` — confrontation besoin / disponibilité, quatre figures,
  `results/synthese.json` et `results/couverture_phenotypes.csv`.

Quatre pièges rencontrés et traités : le paragraphe narratif de bon usage
(Ghana), l'annexe de disques pour antibiogramme (Côte d'Ivoire), le chapitre
antituberculeux (linézolide, lévofloxacine, amikacine) et les listes
lusophones (*amoxicilina*, *vancomicina*, *amicacina*).

## Reproduire

```bash
python3 -I scripts/fetch_data.py   # télécharge les 15 PDF + interroge le registre
python3 -I scripts/curate.py       # extraction, océrisation, validation par témoins
python3 -I scripts/analyse.py      # figures et synthèse
```

Dépendances : `matplotlib`, `numpy`, `poppler-utils` (`pdftotext`, `pdftoppm`),
`tesseract-ocr` avec les paquets `fra` et `eng`.

Les PDF des listes nationales (57 Mo) et la réponse brute du registre ne sont
pas versionnés : `fetch_data.py` les retélécharge, et `data/sources.json`
permet de vérifier qu'il s'agit des mêmes documents.

## Limite à lire avant les résultats

Une inscription à une liste nationale n'est pas une disponibilité en pharmacie,
et une autorisation de mise sur le marché n'est pas un stock. Les deux
instruments mesurent une condition nécessaire, non suffisante. C'est ce qui
fait de cette mesure un **plancher** : ce qui n'est ni inscrit ni enregistré ne
peut pas être prescrit en routine, tandis que ce qui l'est peut encore manquer.

## Citer

> Singbo A. S. T. (2026). *Besoin thérapeutique et disponibilité réglementaire
> des antibiotiques de recours en Afrique de l'Ouest : analyse transversale de
> 14 listes nationales de médicaments essentiels et d'un registre national de
> 8 884 produits enregistrés, toutes classes thérapeutiques*. Portfolio scientifique.
> <https://akonassousedjrotchedracs-commits.github.io/portfolio-singbo-scientifique/project_09_acces_antibiotiques/>

[English version](README_EN.md)
