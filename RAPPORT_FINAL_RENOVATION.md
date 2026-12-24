# Rapport final de la rénovation scientifique du portfolio

> **Rapport historique.** Décrit la rénovation telle qu'elle était achevée à sa date de rédaction, avant le retrait du neuvième projet.
>
> **Les constats ci-dessous décrivent un état antérieur du dépôt et ne valent pas description de son état actuel.** Le projet consacré à la disponibilité réglementaire des antibiotiques a depuis été retiré et les fiches ont été renumérotées de 01 à 08, en quatre travaux de recherche et quatre démonstrations techniques. État actuel : `ETAT_ACTUEL.md`, document daté qui fait référence, puis `README.md` et `REFERENTIEL_SCIENTIFIQUE.md`.
>
> Dernière vérification de cet avertissement : 24 décembre 2026.

Branche `renovation-scientifique-portfolio` · base `dc0715c` · 40 fichiers
modifiés, 1 644 insertions, 651 suppressions.

---

## 1. Ce qui a été corrigé, par ordre de gravité

### Critique — une erreur de dénombrement d'un facteur neuf

Le projet 09 annonçait, **dans son titre**, dans son bandeau, dans ses
métadonnées structurées, dans sa carte d'accueil et dans ses blocs de citation,
une « analyse transversale de 14 listes nationales de médicaments essentiels et
de 8 884 autorisations de mise sur le marché ».

Le travail a interrogé un registre qui compte 8 884 produits, toutes classes
thérapeutiques confondues. Il en a retenu **1 029**. Le reste du registre n'a
jamais été analysé : il n'en constituait que le cadre d'interrogation.

La formulation ne résultait pas d'une invention de chiffre — le registre compte
bien 8 884 produits, et le script le nomme correctement
`produits_dans_la_base` — mais d'une confusion entre la taille d'une base
interrogée et la taille du jeu analysé. Le champ
`produits_nigeria_total` de `results/synthese.json` entretenait cette confusion
à la racine ; il porte désormais deux noms distincts pour deux grandeurs
distinctes.

Correction appliquée partout, et la chaîne complète 8 884 → 1 411 → 1 132 →
1 029 est publiée en section Méthodes, de sorte qu'un lecteur puisse la
reconstituer.

### Élevée — des limites méthodologiques manquantes

| Projet | Limite ajoutée |
|---|---|
| 05 | Quatre comparaisons sans correction pour multiplicité : ~18 % de risque d'un faux positif |
| 05 | La population confond hypertrophie bénigne, prostatite et cancer de la prostate |
| 05 | Échantillon de commodité, monocentrique, sans calcul d'effectif préalable |
| 06 | La couverture vaccinale est une estimation modélisée, non un décompte |
| 06 | L'écart DTC3 / rougeole ne mesure aucun abandon individuel |
| 06 | Aucune série n'est accompagnée d'un intervalle d'incertitude |
| 08 | L'année de prélèvement, renseignée dans un cas sur cinq, interdit toute lecture temporelle |
| 09 | Les absences dépendent de l'exhaustivité des 67 termes, qui n'est pas démontrable |
| 09 | Les effectifs sont des sommes par molécule, avec double comptage des associations |
| 04 | Wilson ne corrige ni la dépendance des observations ni le biais de sélection |

### Moyenne — l'appareil critique

- Un appel bibliographique du projet 01 pointait vers une référence
  inexistante : `[11]` dans une liste de dix entrées.
- Le projet 06 appelait une ancre `#references` qui n'existait pas. Elle
  manquait aussi aux projets 01 à 05.
- Les projets 01 à 05 publiaient des listes de références qu'aucun appel du
  texte ne mobilisait. Onze références du projet 01 et trois du projet 04 sont
  désormais appelées là où le texte repose sur elles ; pour les autres listes,
  une note dit explicitement qu'il s'agit de lectures de contextualisation et
  non d'un appareil de citation.
- Le projet 01 embarquait, dans un bloc masqué, une copie HTML imbriquée de la
  page entière : 57 % du poids du fichier.
- Le projet 08 publiait sous un seul nom de champ deux taux différents (92,0 %
  et 92,5 %), qui mesurent deux choses distinctes.
- Le projet 05 était la seule fiche sans numérotation de sections.
- Seize sigles n'étaient pas développés à leur première occurrence.
- `README_EN.md` portait « Professional bachelor's degree », formulation
  explicitement proscrite par le référentiel d'identité.
- `documentation.html` et sa version anglaise décrivaient cinq projets sur neuf.
- Les deux documents de méthodologie ne couvraient que les projets 01 à 04.

### Faible — un défaut de code

`project_03_sql_advanced/scripts/run_pipeline.py` levait une `ValueError` sur
tout chemin d'entrée relatif, y compris celui que la fiche allait publier.
Corrigé et vérifié sur les deux invocations.

## 2. Deux erreurs de mon propre audit, rectifiées dans les documents

**Anomalie A09, rétractée.** J'avais affirmé que le projet 05 annonçait une
figure recalculée par script sans qu'un tel script existe. C'était faux :
`tools/make_figures.py`, fonction `project_05()`, lignes 145–176, la produit à
partir des valeurs agrégées du mémoire. Ma recherche initiale n'avait porté que
sur le dossier du projet. La rétractation figure en tête de
`AUDIT_SCIENTIFIQUE_CRITIQUE_PORTFOLIO.md`.

**Affirmation d'absence, rectifiée.** `AUDIT_COMPLET_PORTFOLIO.md` affirmait
qu'aucune occurrence de « Professional Bachelor's Degree » ne figurait dans le
dépôt. `README_EN.md` en portait une, en minuscules, que ma recherche sur la
forme à majuscules avait manquée. La rectification figure dans le fichier.

J'avais par ailleurs cru à une incohérence entre les valeurs de p du projet 08.
Vérification faite : il n'y en avait aucune. Les quatre traitements publiés sont
cohérents entre eux et χ² = 73,68 est bien la statistique observée commune au
test naïf et au test de permutation. Aucune correction n'a été apportée sur ce
point, et aucune ne devait l'être.

## 3. Ce qui n'a pas été touché, délibérément

- **Aucun résultat n'a été ajouté, retiré ni modifié sans recalcul.** Les
  seules valeurs nouvelles publiées — 1 411, 1 132, 1 029, 604, 980 — ont été
  reconstituées depuis les données du dépôt et vérifiées.
- **Aucune référence bibliographique n'a été créée.** Les 47 PMID distincts du
  portfolio ont été contrôlés un à un auprès du NCBI : tous existent.
- **Aucune limite méthodologique n'a été supprimée.** Dix ont été ajoutées,
  trois renforcées.
- **Aucune hypothèse n'a été promue en résultat.** La phase 5 a au contraire
  rendu le statut de chaque énoncé explicite.
- **Le projet 07 reste sans résultat chiffré.** Les travaux ne sont pas publiés
  et la fiche le dit. Publier un résultat partiel d'un travail collaboratif
  engagerait l'équipe qui le conduit.
- **Les CV n'ont pas été touchés.**
- **`main` n'a pas été modifié.** Le site publié est inchangé.

## 4. Vérifications passées

| Contrôle | Résultat |
|---|---|
| Tests unitaires `tests/test_portfolio.py` | 6 tests, OK |
| Liens relatifs, HTML et Markdown | 392 liens sur 50 fichiers, 0 cassé |
| Balises HTML appariées | 17 pages, aucune anomalie |
| Rendu Chromium 1280 px et 390 px | 36 rendus, 0 débordement horizontal, 0 image cassée, 0 erreur console |
| PMID auprès du NCBI | 47 distincts, tous existants |
| `sitemap.xml` | XML valide, 17 URL, toutes les cibles existent |
| Syntaxe Python | 32 fichiers, 0 erreur |
| Réexécution des chaînes 01 à 04 | valeurs identiques aux fichiers versionnés |
| Appareil bibliographique des 9 fiches | aucune référence orpheline non justifiée, aucun appel hors liste, aucun appel nu |

## 5. Ce qui reste à votre décision

1. **La branche n'est pas fusionnée.** `main` est intact. Rien n'est en ligne.
2. **Le projet 08 conserve deux jeux de tests d'association.** Leur relation est
   maintenant documentée. Les régénérer pour qu'ils coïncident supposerait de
   relancer `analyse.py`, donc de retélécharger les séquences du NCBI.
3. **Le registre ghanéen reste injoignable.** La lecture en matière
   d'autorisation de mise sur le marché ne porte donc que sur un pays. C'est une
   limite de fond du projet 09, déclarée, qu'aucune réécriture ne lève.
4. **Les projets 02, 03 et 05 n'ont pas d'appel bibliographique dans le texte.**
   Leurs listes sont déclarées comme lectures de contextualisation. Si vous
   préférez un appareil de citation complet, il faudrait rédiger les passages
   qui s'appuieraient réellement sur ces sources — ce qui est une tâche de fond,
   pas de mise en forme.
