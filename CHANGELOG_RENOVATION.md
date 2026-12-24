# Journal de la rénovation scientifique du portfolio

> **Journal historique.** Retrace la rénovation menée sur la branche `renovation-scientifique-portfolio`, depuis fusionnée dans `main`.
>
> **Les constats ci-dessous décrivent un état antérieur du dépôt et ne valent pas description de son état actuel.** Le projet consacré à la disponibilité réglementaire des antibiotiques a depuis été retiré et les fiches ont été renumérotées de 01 à 08, en quatre travaux de recherche et quatre démonstrations techniques. État actuel : `ETAT_ACTUEL.md`, document daté qui fait référence, puis `README.md` et `REFERENTIEL_SCIENTIFIQUE.md`.
>
> Dernière vérification de cet avertissement : 24 décembre 2026.

Branche `renovation-scientifique-portfolio`, à partir de `dc0715c`.
Toutes les modifications portent sur le fond scientifique ou sur l'appareil
critique. Aucun résultat n'a été ajouté, retiré ni modifié sans recalcul.

---

## Phase 1 — Audit intégral, sans modification (`dc0715c`)

Cinq documents de pilotage produits avant toute intervention :

| Fichier | Objet |
|---|---|
| `AUDIT_COMPLET_PORTFOLIO.md` | Inventaire du dépôt, 15 anomalies classées A01–A15 |
| `AUDIT_TECHNIQUE_RESULTATS.md` | Chaque chiffre publié confronté aux données |
| `REFERENTIEL_SCIENTIFIQUE.md` | Identité, chiffres de référence, interdits absolus |
| `CHARTE_REDACTIONNELLE.md` | Personne grammaticale, niveaux de preuve, verbes proscrits |
| `PLAN_RENOVATION_PORTFOLIO.md` | Sept phases, ordre de priorité par projet |

## Phase 1 bis — Audit scientifique critique (`ce38192`)

`AUDIT_SCIENTIFIQUE_CRITIQUE_PORTFOLIO.md` : les neuf projets évalués sur
17 critères, avec reconstitution indépendante de chaque calcul.

**Rétractation portée en tête du document.** L'anomalie A09 de l'audit initial
affirmait que le projet 05 annonçait une « figure recalculée par script » sans
script correspondant. C'était faux : `tools/make_figures.py`, fonction
`project_05()`, lignes 145–176, produit bien `figure_marqueurs.png`. La
recherche initiale n'avait porté que sur le dossier du projet. Il ne restait
qu'un défaut de découvrabilité, corrigé en phase 3.

## Phase 2 — Fondations éditoriales (`22693bd`, `1dfe4f9`)

- Projet 01 : suppression d'un bloc `<details hidden>` contenant une copie HTML
  imbriquée de la page entière — 90 859 → 39 225 octets, soit 57 % du fichier.
- Projet 08 : six appels bibliographiques nus enveloppés en `<sup class="ref-call">`.
- Projets 02 et 03 : conclusion numérotée 8 alors que la section 8 existait déjà.
- Projet 04 : titre de section rédigé en question rhétorique, reformulé.
- Projet 06 : attribution des sources corrigée en trois endroits.
- Projet 08 : le champ `part_concordante_pct` recouvrait deux grandeurs
  différentes. Remplacé par `part_annotation_deposant_exacte_pct` (92,0 %) et
  `part_nommee_avec_exactitude_pct` (92,5 %), dans le script, les résultats et
  le README.
- `GLOSSAIRE.md` et `glossaire.html` créés : 55 entrées, 6 sections, liés depuis
  le pied de page de 11 pages et inscrits au `sitemap.xml`.
- Pieds de page : « Technicien de laboratoire » et « Biotechnologie » normalisés.
- Sigles développés à leur première occurrence visible dans les neuf fiches :
  CMI, EUCAST, CLSI, ATCC, GLASS, ORF, ETL, SQL, PSA, CRP, NFS, CHUD-OP, DTC3,
  NCBI, NDM, CHU-MEL.

## Phase 3 — Travaux sur données réelles (`86dbe65`, `56cecfc`)

### Projet 09 — correction critique du dénombrement

Le titre, le bandeau, les métadonnées structurées, la carte d'accueil et les
blocs de citation annonçaient « analyse transversale de 8 884 autorisations de
mise sur le marché ». Le travail a **interrogé** un registre qui en compte
8 884 ; il en a **retenu 1 029**. Écart d'un facteur neuf, corrigé partout.

La chaîne d'extraction est désormais publiée :

| Niveau | Effectif |
|---|---|
| Produits du registre, toutes classes thérapeutiques | 8 884 |
| Occurrences renvoyées par les 67 termes de recherche | 1 411 |
| Produits distincts (278 renvoyés par plusieurs termes) | 1 132 |
| **Retenus pour le panel** | **1 029** |
| — dont actifs | 604 |
| — dont porteurs d'un code ATC d'anti-infectieux | 980 |

Également : objectif général distinguant inscription, autorisation de mise sur
le marché et disponibilité physique et financière, avec tableau indiquant
laquelle des trois est mesurée ; caveat nigérian porté au résumé et à la
conclusion ; deux limites ajoutées (exhaustivité des 67 termes, somme de
comptages par molécule) ; sentence rhétorique sur l'antibiogramme reformulée en
énoncé vérifiable ; les sept phénotypes reliés à leur sigle.

### Projet 05

- Question de recherche et objectif général reformulés, trois objectifs
  spécifiques, mention que le plan transversal établit une association et non
  une implication causale.
- Limite renforcée : la population confond hypertrophie bénigne, prostatite et
  cancer de la prostate.
- Limite ajoutée : quatre comparaisons sans correction pour multiplicité ; avec
  quatre tests indépendants au seuil de 5 %, la probabilité d'au moins un
  résultat significatif par le seul effet du hasard avoisine 18 %.
- Limite ajoutée : échantillon de commodité, monocentrique, sans calcul
  d'effectif préalable.
- Discordance entre erreur standard de la moyenne et test de Mann–Whitney
  explicitée.
- Les neuf sections sont numérotées, comme les huit autres fiches. C'était la
  seule fiche sans numérotation.
- La fiche renvoie au script qui produit sa figure.

### Projet 06

- Les producteurs des estimations sont nommés un à un : OMS pour l'incidence du
  paludisme, IGME pour la mortalité des moins de cinq ans, OMS et UNICEF
  conjointement pour la couverture vaccinale. La Banque mondiale est présentée
  comme diffuseur.
- Précaution ajoutée : la couverture vaccinale est une estimation modélisée
  (WUENIC), non un décompte d'enfants vaccinés.
- Précaution ajoutée : l'écart DTC3 / rougeole est un signal descriptif agrégé
  au niveau national et ne mesure aucun abandon individuel du calendrier.
- Appels bibliographiques introduits : les cinq références sont appelées.
- Limite ajoutée sur l'absence d'intervalles d'incertitude.

### Projet 08

- Bandeau : la localisation plasmidique porte la restriction aux réplicons
  déclarés, que le corps de la fiche énonçait déjà.
- Bandeau : p = 0,011 porte sur les 371 séquences du test.
- Les deux jeux de tests d'association sont documentés et leur relation
  expliquée : `analyse.py` teste sur les annotations des déposants,
  `approfondir.py` sur les noms confirmés par le catalogue de référence. Les
  écarts d'effectif (375 contre 371, 35 contre 34) viennent de la correction de
  nomenclature.
- Limite ajoutée : l'année de prélèvement n'est renseignée que pour 20,3 % des
  séquences de NDM et 22,0 % de celles d'OXA-48-like, ce qui interdit toute
  lecture temporelle.

## Phase 4 — Démonstrations techniques (`1dfe4f9`)

- **Projet 01** : les trois registres de la fiche distingués d'emblée — rappel
  scientifique, démonstration informatique, résultats sur données synthétiques.
  La fiche déclare ne pas poser de question de recherche : c'est l'exposé d'une
  chaîne de traitement, pas une étude. Fourchette de résistance du générateur
  (10 à 50 %) portée en français.
- **Projet 02** : les quatre opérations distinguées par leur valeur probante —
  contrôle de format (vérification), contrôle qualité (mesure), cadres de
  lecture ouverts (prédiction), annotation fonctionnelle (inférence, non
  réalisée). Énoncé explicite : un cadre de lecture ouvert n'est pas une preuve
  de fonction. Composition du jeu (191 bases, huit ambiguës) portée en français.
- **Projet 03** : le journal d'anomalies vide est expliqué, et la démonstration
  publiée. La fixture de cinq observations à trois défauts produit trois rejets,
  reproduits en tableau avec la commande qui les engendre. **Défaut corrigé au
  passage** : `relative_to(ROOT)` échouait sur un chemin relatif, y compris celui
  de la commande publiée. Les deux invocations ont été vérifiées et la copie du
  code affichée dans la fiche synchronisée.
- **Projet 04** : ce que l'intervalle de Wilson ne corrige pas est énoncé — ni la
  dépendance des observations, ni le biais de sélection. Un intervalle étroit
  calculé sur des données dépendantes ou sélectionnées reste un intervalle faux.

## Phase 5 — Règle des trois niveaux de preuve (`9f1b871`)

Chaque section d'interprétation des projets 01 à 06 et 09 distingue désormais
explicitement **observation** (ce que les données montrent), **interprétation**
(ce qui peut en être déduit) et **hypothèse** (ce qui reste à établir), selon le
modèle déjà en place dans la section 7 du projet 08.

## Phase 6 — Documentation et parité français-anglais (`80608de`)

- **Identité** : `README_EN.md` portait « Professional bachelor's degree in
  Medical Biotechnology », formulation que le référentiel interdit. Corrigé.
  `AUDIT_COMPLET_PORTFOLIO.md` affirmait qu'aucune occurrence de cette
  formulation ne figurait dans le dépôt : **rectification portée dans le
  fichier**, la recherche initiale ayant porté sur la forme à majuscules.
- Table des projets de `README_EN.md` : le projet 07 n'avait ni titre ni lien ;
  le projet 06 attribuait les estimations à la Banque mondiale ; le projet 08 ne
  mentionnait pas les 955 enregistrements longs.
- README anglais créés pour les projets 06, 07, 08 et 09, avec les limites et
  précautions de lecture de chaque travail. Les quatre README français renvoient
  à leur version anglaise.
- `docs/METHODOLOGIE_ET_RESULTATS_FR.md` et `docs/METHODOLOGY_AND_RESULTS_EN.md`
  ne couvraient que les projets 01 à 04. Les cinq travaux sur données réelles y
  sont ajoutés, chacun avec sa question, la nature de ses données, sa méthode,
  ses résultats chiffrés et son interprétation.
- `documentation.html` et `documentation-en.html` décrivaient cinq projets et
  renvoyaient aux « cinq projets du portfolio ». Les neuf fiches y sont décrites.

## Phase 7 — Vérification, et deux défauts qu'elle a révélés (`678468c`)

### Appareil bibliographique

- Le projet 06 appelait `#references` sans que l'ancre existe : le test de liens
  internes échouait. L'ancre manquait aussi aux projets 01 à 05.
- **Le projet 01 portait un appel `[11]` vers une référence inexistante**, la
  liste n'en comptant que dix. Corrigé en `[10]`.
- Le projet 07 groupait deux appels dans une seule balise `<sup>` ; normalisé.
- Les projets 01 et 04 publiaient une liste de références sans aucun appel dans
  le texte. Les onze du projet 01 et trois du projet 04 sont désormais appelées
  là où le texte repose effectivement sur elles.
- Les projets 02, 03, 04 et 05 portent une note disant lesquelles de leurs
  entrées sont appelées et pourquoi les autres ne le sont pas.

### Projet 09 — le champ à l'origine de l'erreur de dénombrement

`results/synthese.json` nommait `produits_nigeria_total` la taille du registre
interrogé. Renommé `produits_dans_le_registre_toutes_classes`, et le nombre de
produits retenus pour le panel est désormais publié à côté, sous
`produits_retenus_pour_le_panel` : 8 884 et 1 029. Le script, la copie du code
affichée dans la fiche et la note technique sont synchronisés.

### Projet 08 — attribution de p = 0,011

La documentation annonçait les quatre traitements dans `tests_par_unite.csv`.
Le quatrième est dans `robustesse_lots.json`, où il vaut 0,01075 sur 20 000
tirages et 60 lots. Corrigé dans les deux documents de méthodologie et dans le
README anglais du projet 08. La fiche, elle, était exacte.
