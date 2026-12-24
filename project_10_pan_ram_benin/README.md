# Matériau d'analyse — Plan d'action national RAM du Bénin, 2019-2024

**Ce dossier n'est pas un projet du portfolio.** C'est le dépouillement du
plan d'action national RAM 2019-2024 du Bénin, activité par activité. Il a été
constitué pour appuyer une proposition adressée aux autorités sanitaires :
inscrire les actions du prochain plan avec une valeur de départ chiffrée et une
cible datée. La fiche qui portait cette note technique ne fait plus partie du
portfolio ; le matériau est conservé ici pour lui-même.

## Éléments établis

Le plan national 2019-2024 est arrivé à échéance sans successeur publié. Son
dépouillement intégral, activité par activité, donne :

| Grandeur | Valeur |
|---|---|
| Axes · stratégies · interventions · actions | 5 · 12 · 27 · 65 |
| Lignes d'activité budgétées | 227 |
| Budget : somme des activités / synthèse du plan / résumé exécutif | 5,965 / 6,199 / 5,000 milliards FCFA |
| Part du coût portée par la première année | 3,4 % |
| Activités dont le financement dépend de partenaires extérieurs | 98,2 % |
| Indicateurs du cadre de suivi-évaluation | 26 pour 27 interventions |
| **Indicateurs portant une valeur de départ** | **0** |
| **Indicateurs portant une cible** | **0** |
| Activités sans aucun indicateur | 99 sur 227 (43,6 %) |
| Valeurs chiffrées disponibles dans l'analyse situationnelle du même plan | 7 |

Conséquence : la question « le plan a-t-il atteint ses objectifs ? » n'a pas de
réponse possible, faute que le plan dise ce qu'atteindre un objectif
signifierait. L'évaluation nationale conduite en 2024 a dû construire une
échelle de notation après coup pour pouvoir conclure quoi que ce soit.

## Propositions

`results/grille_indicateurs.csv` contient 13 indicateurs de remplacement, tous
des proportions avec dénominateur explicite, dont 5 portent une valeur de
référence tirée de l'analyse situationnelle du plan lui-même.

## Reconstruire

```bash
python3 -I scripts/fetch_data.py   # télécharge le plan, écrit data/sources.json
python3 -I scripts/curate.py       # dépouille les tableaux, écrit data/*.csv
python3 -I scripts/analyse.py      # agrège, écrit results/
```

Les tableaux du PDF sont lus par coordonnées : les colonnes viennent d'un
gabarit relevé sur les bordures (`scripts/gabarit.py`), les lignes sont
déduites des rectangles de chaque page (`scripts/lecture.py`). Les 221 codes
d'activité extraits ont été confrontés à un dépouillement textuel indépendant
du même PDF : correspondance exacte, aucun code manquant. Six pages ont été
rendues en image et comparées cellule à cellule.

## Statut de ce dossier

Ce dossier **ne compte pas parmi les huit projets du portfolio** et n'apparaît
ni dans la page d'accueil, ni dans les deux README, ni dans les statistiques
publiées, ni dans le `sitemap.xml`.

Son absence du `sitemap.xml` ne le rend pas privé : les fichiers d'un dépôt
public restent lisibles par leur adresse. Aucune modification de son
accessibilité n'a été faite, et aucune ne le sera sans instruction explicite.

Il a été constitué pour appuyer une proposition adressée aux autorités
sanitaires. Le projet du portfolio auquel il servait d'appui a été retiré ; le
matériau est conservé tel quel, sans être rattaché à un projet publié.

Dernière vérification de ce statut : 24 décembre 2026.
