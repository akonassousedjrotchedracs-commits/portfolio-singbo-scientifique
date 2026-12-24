# Charte rédactionnelle du portfolio

**Objet** : règles d'écriture applicables à toutes les pages, tous les README et toutes les versions anglaises. Elles valent pour chaque phrase rédigée ou révisée.

---

## 1. Personne grammaticale

**Rédaction impersonnelle dans les parties scientifiques.** Contexte, état des connaissances, question de recherche, objectifs, méthodes, résultats, discussion, limites, perspectives : aucune première personne.

> À écrire : « Les séquences ont été alignées par MAFFT, puis l'arbre a été inféré par FastTree. »
> À ne pas écrire : « J'ai aligné les séquences avec MAFFT. »

**La première personne est conservée** dans les sections personnelles, où elle est légitime et attendue : *Mon parcours*, *Mon profil*, *Mes motivations*, *Mes engagements*, *Pour la suite de mon parcours*, *Mon projet professionnel*.

## 2. Règle des trois niveaux de preuve

Toute affirmation relève de l'un des trois niveaux, et le niveau doit être identifiable sans effort :

| Niveau | Ce que c'est | Formulation type |
|---|---|---|
| **Observation** | ce que les données montrent, sans ajout | « 691 des 747 séquences portent un nom exact. » |
| **Interprétation** | ce que l'observation permet de dire, avec sa portée | « Cette proportion suggère une nomenclature globalement stable sur le jeu analysé. » |
| **Hypothèse** | ce qui reste à établir, énoncé comme tel | « Une homogénéisation des pratiques de dépôt pourrait expliquer cette stabilité ; les données disponibles ne permettent pas de le vérifier. » |

Les projets 01 et 02 portent déjà cette structure. Elle doit être étendue aux autres fiches.

## 3. Verbes et modalisation

**Proscrits** lorsque les données ne permettent qu'une suggestion : *démontre*, *prouve*, *confirme définitivement*, *établit*, *atteste*.

**À employer** : *suggère*, *est compatible avec*, *oriente vers*, *n'exclut pas*, *reste à confirmer*.

Une association n'est jamais rapportée comme une causalité. Une analyse descriptive n'est jamais présentée comme une étude expérimentale.

## 4. Registre

Aucune formule d'effet, aucune apostrophe au lecteur, aucune métaphore destinée à frapper. Un titre de section n'est pas une question posée au lecteur.

> À écrire : « 1. Quantification de l'incertitude associée à une proportion »
> À ne pas écrire : « 1. Pourquoi quantifier l'incertitude ? »

Les formules sentencieuses sont à reformuler en énoncés vérifiables :

| À remplacer | Par |
|---|---|
| « Un antibiogramme n'a de valeur que s'il existe une molécule à prescrire derrière. » | « La portée clinique d'un antibiogramme dépend de la disponibilité effective des molécules qu'il désigne. » |
| « Dire d'un échantillon qu'il est de commodité ne dit pas de combien il penche. » | « Qualifier un échantillon de commodité n'en quantifie pas le biais de sélection. » |
| « Un modèle plus riche ne crée pas de signal là où les séquences n'en portent pas. » | « Un modèle d'évolution plus paramétré n'augmente pas l'information phylogénétique portée par l'alignement. » |

## 5. Phrases

Une phrase au-dessus de 45 mots est à diviser. Une phrase porte une idée. Les transitions entre sections sont explicites : la fin d'une section annonce ce que la suivante établit.

## 6. Acronymes et terminologie

Chaque sigle est développé **à sa première occurrence dans chaque fiche**, puis employé seul. Un glossaire général complète ce développement local, sans s'y substituer.

Sigles concernés : BLSE, SARM, ERV, PADR, ABRC, LNME, AMM, IAS/ABM, CHU-MEL, CHUD, ENSBBA, UNSTIM, INRS, NDM, OXA-48, WUENIC, IGME, GLASS, ATC.

## 7. Appareil bibliographique

Convention unique, celle des projets 07, 08 et 09 :

- appel dans le texte : `<sup class="ref-call"><a href="#references">[n]</a></sup>` ;
- liste numérotée en fin de fiche, ancrée sur `#references` ;
- numérotation dans l'ordre de première citation ;
- aucun appel nu, aucune source non appelée, aucun appel sans source.

Toute référence est contrôlée par l'API `esummary` du NCBI avant publication.

## 8. Chiffres

- Séparateur de milliers : espace insécable (U+00A0). Écrire 8 884, 1 899, 51 634.
- Séparateur décimal : virgule en français, point en anglais.
- Un chiffre publié doit être recalculable depuis un fichier du dépôt, ou déclaré non recalculable.
- Deux indicateurs voisins portant des valeurs différentes doivent être nommés distinctement et la différence explicitée.

## 9. Statut des données

Chaque fiche déclare, dès son chapeau, si elle repose sur des données réelles ou synthétiques. Une démonstration sur données synthétiques porte la mention que les données ne décrivent aucun patient ni aucun établissement réel.

## 10. Limites

Aucune limite déjà énoncée ne peut être retirée. Une limite nouvellement identifiée s'ajoute. Une limite qui conditionne la lecture d'un résultat figure là où le résultat est annoncé, pas seulement en fin de fiche.

## 11. Structure des fiches

Sections numérotées en continu, sans doublon de numéro. Ordre de référence, tel qu'il est appliqué aux projets 07, 08 et 09 :

1. Contexte scientifique
2. Question de recherche
3. Objectifs (général, puis spécifiques)
4. Méthodes
5. Résultats
6. Interprétation, distinguant observation, interprétation et hypothèse
7. Compétences mobilisées
8. Statut des éléments présentés
9. Limites
10. Perspectives

Puis : Références · Données et code · Citer ce travail.

## 12. Parité français / anglais

Tout chiffre, toute limite et toute précision présents dans une version doivent figurer dans l'autre. Une version anglaise périmée est une version fausse.
