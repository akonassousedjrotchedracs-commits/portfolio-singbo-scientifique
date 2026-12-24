# Projet 03 — Mémoire : biomarqueurs inflammatoires et dysfonctionnement prostatique

**Mémoire de Licence en Biotechnologie médicale (2021–2024), ENSBBA–UNSTIM, Dassa-Zoumè, Bénin**, soutenu le 23 juillet 2024 et réalisé au CHUD-OP. L’étude porte sur 81 patients âgés de 40 ans et plus : 61 dossiers rétrospectifs et 20 participants du volet prospectif. Les analyses décrites portent sur le PSA total, la CRP et la NFS; aucune mesure de cytokines n’est rapportée. Seuls des résultats agrégés sont présentés ; les données individuelles restent confidentielles. Note du mémoire : 17,67/20.

Ce mémoire est distinct des projets de démonstration synthétiques 01 à 04. La présentation publique ne doit pas exposer d’identifiants ni de résultats individuels de patients.

## Question de recherche

Les marqueurs biologiques associés à l'inflammation varient-ils selon le niveau
d'antigène prostatique spécifique (PSA) total chez des patients présentant des
troubles prostatiques ?

## Objectif général

Étudier les variations de certains marqueurs biologiques associés à
l'inflammation selon le niveau de PSA total chez des patients présentant des
troubles prostatiques.

### Objectifs spécifiques

1. Décrire la répartition du PSA total dans la population étudiée.
2. Comparer la protéine C-réactive (CRP) et les paramètres de la numération
   formule sanguine (NFS) entre les patients à PSA normal et ceux à PSA élevé.
3. Discuter la portée du signal observé, au regard du plan d'étude et des
   effectifs.

Le plan est transversal : il met en évidence une **association** entre un
marqueur et un niveau de PSA, non une implication causale de l'inflammation
dans le dysfonctionnement prostatique.

## Résultats rapportés

- 69 patients (85 %) à PSA normal, 12 (15 %) à PSA anormal.
- Lymphocytes plus élevés chez les patients à PSA élevé : 2,12 contre
  1,87 G/L, p < 0,05.
- Aucune différence pour les leucocytes, les neutrophiles et la CRP.

## Limites

- Seulement 12 patients à PSA élevé : faible puissance, intervalles larges.
- Les patients du volet prospectif sont en dialyse, ce qui peut modifier les
  marqueurs inflammatoires.
- Fusion de données rétrospectives et prospectives ; pas d'ajustement sur l'âge.
- Pas de confirmation histologique ni de diagnostic précis : **la population
  analysée confond hypertrophie bénigne de la prostate, prostatite et cancer de
  la prostate**, trois entités dont les profils inflammatoires n'ont aucune
  raison d'être identiques.
- **Quatre marqueurs comparés sans correction pour comparaisons multiples.** Un
  seul ressort au seuil de 5 % ; avec quatre tests indépendants à ce seuil, la
  probabilité d'au moins un résultat significatif par le seul effet du hasard
  avoisine 18 %. Le signal lymphocytaire est une piste à confirmer, non un
  résultat établi.
- Échantillon de commodité, monocentrique, sans calcul d'effectif préalable.
- La moyenne ± erreur standard est une description paramétrique, tandis que le
  test de Mann–Whitney compare des rangs. La figure reproduit la présentation
  du mémoire ; les données individuelles n'étant pas publiées, les médianes ne
  peuvent pas être recalculées.

## Reproductibilité

La figure est produite par
[`tools/make_figures.py`](../tools/make_figures.py), fonction `project_05()`,
à partir des valeurs agrégées du mémoire. Les données individuelles ne sont pas
publiées, par confidentialité : les moyennes, les erreurs standards et la valeur
de p ne sont donc pas vérifiables de façon indépendante.

- [Présentation scientifique](index.html)
- [Figure des marqueurs inflammatoires](figure_marqueurs.png)

[English version](README_EN.md)
