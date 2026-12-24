# Projet 05 · Santé publique au Bénin (2000–2024)

Analyse descriptive de quatre indicateurs publics (paludisme, mortalité des moins de 5 ans, couvertures DTC3 et rougeole) pour le Bénin, quatre pays voisins et l'Afrique subsaharienne. Données : API de la Banque mondiale, qui **diffuse** sans les produire les estimations de l'OMS (incidence du paludisme), du groupe inter-agences des Nations unies pour l'estimation de la mortalité infantile (IGME) et de l'OMS conjointement avec l'UNICEF pour la couverture vaccinale (WUENIC).

## Reproduire

```bash
pip install matplotlib
python scripts/fetch_data.py   # télécharge data/indicateurs_bm.csv
python scripts/analyse.py      # écrit results/ (tableau et figures)
```

## Résultats principaux

- Couverture rougeole : 68 % en 2016, 44 % en 2024 (moyenne régionale stable, 69 %).
- Incidence du paludisme : 354 cas pour 1 000 personnes à risque en 2024, soit 1,55 fois la moyenne régionale.
- Mortalité des moins de 5 ans : 135 ‰ en 2000, 75 ‰ en 2024.

Analyse descriptive sur des estimations nationales ; aucune causalité n'est établie.

## Deux précautions de lecture

- **La couverture vaccinale est une estimation, non un décompte.** Les valeurs
  WUENIC sont produites par un modèle qui réconcilie les données administratives
  nationales et les enquêtes de population ; elles ne résultent pas d'un
  dénombrement des enfants vaccinés. Une variation d'une année sur l'autre peut
  refléter un changement de couverture réelle, mais aussi une révision des
  sources ou du modèle.
- **L'écart entre couverture DTC3 et couverture rougeole est un signal
  descriptif, non une mesure d'abandon individuel.** Ces deux indicateurs sont
  agrégés au niveau national et portent sur des cohortes de nourrissons définies
  séparément. Leur différence ne suit aucun enfant d'une dose à l'autre et ne
  mesure donc pas un taux d'abandon du calendrier vaccinal, qui exigerait des
  données individuelles de suivi.

## Autres limites

- Les estimations nationales masquent les écarts entre départements, milieux
  urbain et rural, et niveaux socio-économiques.
- Les valeurs sont révisables : celle de 2024 peut être corrigée lors de la
  prochaine publication WUENIC.
- L'incidence du paludisme est modélisée par l'OMS à partir des cas notifiés et
  d'enquêtes ; son incertitude n'est pas fournie par l'interface interrogée.
- Aucune série n'est accompagnée d'un intervalle d'incertitude dans l'interface
  interrogée, alors que les trois producteurs en publient par ailleurs.

[English version](README_EN.md)
