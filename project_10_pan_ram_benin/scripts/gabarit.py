#!/usr/bin/env python3
"""Gabarit de lecture du PAN-RAM Benin 2019-2024.

Ce module ne contient aucun resultat : il declare le gabarit geometrique des
deux tableaux depouilles et les regles de classement appliquees aux
indicateurs. Separer les regles du traitement permet de les discuter, de les
modifier et de refaire tourner l'analyse sans toucher au code d'extraction.

Les bornes sont exprimees en points PostScript dans le repere de la page du
PDF. Elles ont ete relevees sur les traits de bordure des tableaux, puis
verifiees page a page : curate.py refuse de travailler sur une page dont la
grille s'ecarte du gabarit.
"""

from __future__ import annotations

import re
import unicodedata

# --------------------------------------------------------------------------
# 1. Architecture declaree du plan
# --------------------------------------------------------------------------

AXES = {
    "1": "Promotion de la connaissance et de la lutte contre la RAM",
    "2": "Surveillance, capacités des laboratoires et recherche",
    "3": "Prévention et contrôle des infections",
    "4": "Gestion et usage des antimicrobiens",
    "5": "Coordination nationale et mobilisation des ressources",
}

AXES_COURTS = {
    "1": "Connaissance et formation",
    "2": "Surveillance et laboratoires",
    "3": "Prévention et contrôle des infections",
    "4": "Gestion et usage des antimicrobiens",
    "5": "Coordination et ressources",
}

# Montants annonces par le plan lui-meme, en milliers de francs CFA.
# Le tableau de synthese budgetaire (section VI) porte un total par axe ;
# le resume executif annonce un total general different. Les deux valeurs
# sont reprises telles quelles pour etre confrontees aux activites.
BUDGET_SYNTHESE = {
    "1": 559_000,
    "2": 1_423_500,
    "3": 2_636_500,
    "4": 578_000,
    "5": 1_002_000,
}
BUDGET_SYNTHESE_TOTAL = 6_199_000
BUDGET_RESUME_EXECUTIF = 5_000_000  # "cinq milliards de franc CFA"
BUDGET_RESUME_USD = 11_000_000      # "environ onze millions de dollars US"

DUREE_ANNEES = 5

# --------------------------------------------------------------------------
# 2. Gabarit du tableau de planification operationnelle (section V)
# --------------------------------------------------------------------------
# Colonnes : Code | Libelle | Annees 1..5 | Lieu | Entite responsable |
# entites impliquees | Cout AN1..AN5 | Total | Source de financement |
# Indicateur. Montants en milliers de francs CFA.

GRILLE_OPERATIONNELLE = [
    ("code", 30.0, 84.0),
    ("libelle", 84.0, 240.0),
    ("an1", 240.0, 256.0),
    ("an2", 256.0, 270.0),
    ("an3", 270.0, 285.0),
    ("an4", 285.0, 299.0),
    ("an5", 299.0, 314.0),
    ("lieu", 314.0, 363.0),
    ("responsable", 363.0, 406.0),
    ("impliques", 406.0, 456.0),
    ("cout1", 456.0, 506.0),
    ("cout2", 506.0, 548.0),
    ("cout3", 548.0, 584.0),
    ("cout4", 584.0, 620.0),
    ("cout5", 620.0, 660.0),
    ("total", 660.0, 705.0),
    ("financement", 705.0, 745.0),
    ("indicateur", 745.0, 815.0),
]
# Largeur couverte, en points, qui distingue un separateur de ligne d'un
# fond de cellule sur ce tableau (mesure : 773 contre 717 au plus).
COUVERTURE_OPERATIONNELLE = 750.0

# --------------------------------------------------------------------------
# 3. Gabarit du cadre de suivi-evaluation (section VII)
# --------------------------------------------------------------------------
# Colonnes : Codes | Element de planification | Indicateur d'action |
# Moyen de mesure | Frequence de collecte | Source de verification |
# Methode de collecte | valeur de l'indicateur | Reference.

GRILLE_SUIVI = [
    ("code", 60.0, 108.0),
    ("intervention", 108.0, 283.0),
    ("indicateur", 283.0, 396.0),
    ("moyen", 396.0, 460.0),
    ("frequence", 460.0, 525.0),
    ("source", 525.0, 594.0),
    ("methode", 594.0, 654.0),
    ("valeur", 654.0, 719.0),
    ("reference", 719.0, 790.0),
]
# Mesure sur ce tableau : 708 pour un separateur, 455 au plus sinon.
COUVERTURE_SUIVI = 706.0

# --------------------------------------------------------------------------
# 4. Expressions de reperage
# --------------------------------------------------------------------------

RE_CODE_ACTIVITE = re.compile(r"^(\d\.\d\.\d\.\d\.\d+)\.?$")
RE_CODE_INTERVENTION = re.compile(r"^(\d\.\d\.\d)\.?$")
RE_MONTANT = re.compile(r"^\d[\d\s]*$")

TITRE_OPERATIONNEL = "PLANIFICATION OPERATIONNELLE"
TITRE_SUIVI = "CADRE DE SUIVI-EVALUATION"

# --------------------------------------------------------------------------
# 5. Typologie des indicateurs
# --------------------------------------------------------------------------
# Trois familles, classees par ce qu'un indicateur permet de conclure.
#
#   proportion   : rapporte un numerateur a un denominateur. Seule famille
#                  qui mesure une couverture et autorise une cible chiffree
#                  interpretable ("80 % des laboratoires").
#   denombrement : compte des unites sans denominateur. Dit combien, jamais
#                  sur combien : 12 laboratoires conformes sur 29 ou sur 300
#                  donnent le meme chiffre.
#   existence    : constate la presence d'un document, d'un organe ou d'un
#                  acte. Binaire, sature des sa premiere realisation, et ne
#                  dit rien du fonctionnement de ce qui a ete cree.
#
# Un indicateur qui porte des marqueurs de deux familles est dit composite :
# il agrege des objets de nature differente sous une seule mesure.

MARQUEURS = {
    "proportion": ("proportion", "taux", "pourcentage", "%", "ratio",
                   "couverture"),
    "denombrement": ("nombre", "nbre", "effectif", "quantite"),
    "existence": ("existence", "disponible", "disponibilite", "mise en place",
                  "mis en place", "elabore", "elaboration", "arrete",
                  "rapport", "document", "contrat", "acte", "bon d",
                  "livraison", "decret", "proces-verbal", "attestation",
                  "liste", "guide", "plateforme", "signe", "valide", "recu",
                  "facture"),
}

FAMILLES = ("proportion", "denombrement", "existence")

# Sources de verification qui ne nomment aucun systeme d'information
# identifiable : elles renvoient a un document interne non specifie.
SOURCES_GENERIQUES = ("rapport d'activite", "rapport d activite",
                      "rapport administratif", "rapport d'execution",
                      "rapport de formation", "rapport")



def sans_accents(texte: str) -> str:
    """Minuscules sans diacritiques, pour comparer des libelles."""
    decompose = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def familles_presentes(libelle: str) -> list[str]:
    """Familles de mesure dont un marqueur apparait dans le libelle."""
    plat = sans_accents(libelle)
    return [f for f in FAMILLES if any(m in plat for m in MARQUEURS[f])]


def source_generique(libelle: str) -> bool:
    """Vrai si la source de verification ne nomme aucun systeme identifiable."""
    plat = sans_accents(libelle).strip()
    if not plat:
        return True
    return any(plat.startswith(s) for s in SOURCES_GENERIQUES)


def classe_indicateur(libelle: str) -> tuple[str, bool]:
    """Retourne (famille dominante, composite).

    La famille dominante est la premiere rencontree dans l'ordre
    proportion > denombrement > existence : un libelle qui annonce une
    proportion est credite de la mesure la plus informative qu'il contient.
    Une cellule vide recoit la famille "absent", qui se distingue de "autre",
    reserve aux libelles renseignes mais ne designant aucune grandeur.
    """
    if not libelle.strip():
        return "absent", False
    presentes = familles_presentes(libelle)
    if not presentes:
        return "autre", False
    return presentes[0], len(presentes) > 1


# Ce qu'une cible peut dire, selon la famille de l'indicateur. C'est la
# question operationnelle : si l'on voulait inscrire une valeur a atteindre
# en face de cet indicateur, quelle forme pourrait-elle prendre ?
#
#   pourcentage : "80 % des laboratoires" — interpretable sans contexte,
#                 comparable d'une annee a l'autre et d'un pays a l'autre.
#   absolue     : "12 laboratoires" — ne dit pas sur combien ; une meme
#                 valeur peut signifier une couverture complete ou marginale.
#   binaire     : "oui" — atteinte des la premiere realisation, puis muette :
#                 un reseau cree en 2020 et inactif en 2024 reste "oui".
#   indefinie   : le libelle ne designe aucune grandeur mesurable.

CIBLE_EXPRIMABLE = {
    "proportion": "pourcentage",
    "denombrement": "absolue",
    "existence": "binaire",
    "autre": "indefinie",
    "absent": "aucune",
}

# Les cellules "Entite responsable" sont etroites : un nom long y est coupe
# par le retour a la ligne. Apres suppression des espaces internes, les
# variantes d'un meme nom se confondent ; ce tableau leur rend une graphie
# lisible. Il ne contient que les noms effectivement rencontres qui ne sont
# pas deja des sigles.
ENTITES_RECOLLEES = {
    "Directiondel’Elevage": "Direction de l’Élevage",
    "•Directiondel’Elevage": "Direction de l’Élevage",
    "DirectiondesPêches": "Direction des Pêches",
    "Labonational": "Laboratoire national",
    "CCOMMinistère": "CCOM Ministère",
    "Ordrespharmacien": "Ordres des pharmaciens",
}

# Libelles affichables des familles, pour les figures et les tableaux.
LIBELLES_FAMILLES = {
    "proportion": "Proportion ou taux",
    "denombrement": "Dénombrement",
    "existence": "Existence d'un document ou d'un organe",
    "autre": "Autre",
    "absent": "Aucun indicateur",
}

# --------------------------------------------------------------------------
# 6. Valeurs de reference disponibles dans l'analyse situationnelle
# --------------------------------------------------------------------------
# Le cadre de suivi-evaluation du plan laisse vides ses colonnes "valeur de
# l'indicateur" et "Reference". Pourtant l'analyse situationnelle du meme
# document (section II) porte des valeurs datees et chiffrees. Elles sont
# reprises ici, avec la page d'origine, pour montrer qu'une ligne de base
# etait disponible au moment de la redaction.

REFERENCES_DISPONIBLES = [
    {
        "axe": "2",
        "page": 20,
        "grandeur": "Hopitaux de zone equipes pour la culture bacteriologique",
        "valeur": "5 sur 29",
        "pourcentage": 17.0,
        "citation": ("Sur un effectif de 29 hopitaux de zones sanitaires, 05 "
                     "soit 17% seulement disposent des equipements pour la "
                     "culture bacteriologique."),
    },
    {
        "axe": "2",
        "page": 20,
        "grandeur": "Systeme national de surveillance de la RAM",
        "valeur": "inexistant",
        "pourcentage": 0.0,
        "citation": ("Actuellement au Benin, il n'existe pas de systeme de "
                     "surveillance et de notification de la RAM a l'echelle "
                     "national."),
    },
    {
        "axe": "2",
        "page": 20,
        "grandeur": "Evaluation externe de la qualite des antibiogrammes",
        "valeur": "inexistante",
        "pourcentage": 0.0,
        "citation": ("aucun systeme officiel d'evaluation externe de la "
                     "qualite des resultats n'est mis en place"),
    },
    {
        "axe": "2",
        "page": 20,
        "grandeur": "Laboratoire national de reference pour la RAM",
        "valeur": "inexistant",
        "pourcentage": 0.0,
        "citation": ("Le pays ne dispose pas d'un laboratoire designe comme "
                     "reference pour l'antibioresistance et aucune banque de "
                     "conservation des souches bacteriennes multiresistantes "
                     "et des souches de reference n'est en place."),
    },
    {
        "axe": "2",
        "page": 19,
        "grandeur": "Resistance de Klebsiella pneumoniae a l'association "
                    "amoxicilline-acide clavulanique",
        "valeur": "88,2 %",
        "pourcentage": 88.2,
        "citation": ("des taux de resistance de 58,5% et 88,2% a "
                     "l'amoxicilline+acide clavulanique ont ete raportes "
                     "respectivement pour Escherichia coli et K. pneumoniae"),
    },
    {
        "axe": "2",
        "page": 19,
        "grandeur": "Resistance de Staphylococcus aureus a la methicilline",
        "valeur": "52,5 %",
        "pourcentage": 52.5,
        "citation": ("un taux de resistance de 52,5% a ete rapporte pour des "
                     "souches de Staphylococcus aureus vis-a-vis de la "
                     "methicilline"),
    },
    {
        "axe": "2",
        "page": 20,
        "grandeur": "Tuberculose resistante a la rifampicine",
        "valeur": "10 %",
        "pourcentage": 10.0,
        "citation": ("La tuberculose resistante par exemple a la rifampicine "
                     "est de 10%"),
    },
]

# --------------------------------------------------------------------------
# 7. Grille d'indicateurs proposee
# --------------------------------------------------------------------------
# Ce n'est pas un resultat d'extraction mais la proposition qui decoule de
# l'analyse : ce que le cadre de suivi-evaluation aurait pu porter, et ce
# qu'un plan successeur peut porter. Chaque indicateur est une proportion,
# donc assorti d'un denominateur explicite ; chacun recoit une valeur de
# depart, tiree de l'analyse situationnelle du plan quand elle y figure, et
# signalee "a etablir" sinon, auquel cas la premiere annee de mise en oeuvre
# sert a la mesurer. Les codes renvoient aux interventions strategiques du
# plan, de sorte que la grille se substitue ligne a ligne a la sienne.

GRILLE_PROPOSEE = [
    {
        "axe": "1", "intervention": "1.2.1",
        "indicateur": "Proportion des filières de formation initiale en santé "
                      "humaine et animale dont le curriculum comporte un "
                      "module évalué sur la RAM et la prévention des "
                      "infections",
        "numerateur": "Filières dont le curriculum comporte ce module",
        "denominateur": "Filières recensées par les ministères de "
                        "l'enseignement supérieur et de la formation "
                        "professionnelle",
        "reference": "à établir la première année",
        "source_reference": "",
        "source_donnees": "Recensement annuel des maquettes de formation",
        "frequence": "Annuelle",
    },
    {
        "axe": "2", "intervention": "2.2.2",
        "indicateur": "Proportion des hôpitaux de zone réalisant une culture "
                      "bactériologique avec antibiogramme",
        "numerateur": "Hôpitaux de zone équipés et réalisant des "
                      "antibiogrammes en routine",
        "denominateur": "29 hôpitaux de zone sanitaire",
        "reference": "17,2 % (5 sur 29)",
        "source_reference": "PAN-RAM 2019-2024, analyse situationnelle, p. 20",
        "source_donnees": "Recensement annuel DNSP et Laboratoire national "
                          "de santé publique",
        "frequence": "Annuelle",
    },
    {
        "axe": "2", "intervention": "2.2.2",
        "indicateur": "Proportion des laboratoires du réseau participant à au "
                      "moins un cycle d'évaluation externe de la qualité dans "
                      "l'année",
        "numerateur": "Laboratoires ayant rendu au moins un cycle d'EEQ",
        "denominateur": "Laboratoires inscrits au réseau national",
        "reference": "0 % : aucun dispositif d'EEQ en place",
        "source_reference": "PAN-RAM 2019-2024, analyse situationnelle, p. 20",
        "source_donnees": "Registre du programme national d'EEQ",
        "frequence": "Annuelle",
    },
    {
        "axe": "2", "intervention": "2.1.2",
        "indicateur": "Proportion des sites sentinelles transmettant des "
                      "données de sensibilité aux antibiotiques complètes et "
                      "dans les délais",
        "numerateur": "Sites ayant transmis douze mois de données",
        "denominateur": "Sites sentinelles désignés par arrêté",
        "reference": "0 % : aucun système national de surveillance",
        "source_reference": "PAN-RAM 2019-2024, analyse situationnelle, p. 20",
        "source_donnees": "Plateforme nationale de surveillance",
        "frequence": "Trimestrielle",
    },
    {
        "axe": "2", "intervention": "2.1.2",
        "indicateur": "Proportion des Escherichia coli isolées d'hémocultures "
                      "résistantes aux céphalosporines de troisième "
                      "génération, sites sentinelles",
        "numerateur": "Isolats résistants à la ceftriaxone ou au céfotaxime",
        "denominateur": "Isolats d'E. coli testés sur hémoculture",
        "reference": "supérieure à 50 %",
        "source_reference": "PAN-RAM 2019-2024, analyse situationnelle, p. 19",
        "source_donnees": "Données agrégées des sites sentinelles",
        "frequence": "Semestrielle",
    },
    {
        "axe": "2", "intervention": "2.1.2",
        "indicateur": "Proportion des Staphylococcus aureus résistants à la "
                      "méticilline parmi les isolats cliniques",
        "numerateur": "Isolats résistants à la céfoxitine",
        "denominateur": "Isolats de S. aureus testés",
        "reference": "52,5 %",
        "source_reference": "PAN-RAM 2019-2024, analyse situationnelle, p. 19",
        "source_donnees": "Données agrégées des sites sentinelles",
        "frequence": "Semestrielle",
    },
    {
        "axe": "3", "intervention": "3.1.1",
        "indicateur": "Proportion des hôpitaux dotés d'un comité de lutte "
                      "contre les infections associées aux soins réuni au "
                      "moins deux fois dans l'année",
        "numerateur": "Hôpitaux dont le comité s'est réuni au moins deux fois",
        "denominateur": "Hôpitaux publics et privés recensés",
        "reference": "à établir la première année",
        "source_reference": "",
        "source_donnees": "Comptes rendus de réunion transmis à la Direction "
                          "nationale des hôpitaux",
        "frequence": "Annuelle",
    },
    {
        "axe": "3", "intervention": "3.1.2",
        "indicateur": "Proportion des opportunités d'hygiène des mains "
                      "observées donnant lieu à une friction ou à un lavage",
        "numerateur": "Opportunités suivies d'une action d'hygiène des mains",
        "denominateur": "Opportunités observées selon la méthode des cinq "
                        "indications",
        "reference": "à établir la première année",
        "source_reference": "",
        "source_donnees": "Audits d'observation directe en service "
                          "d'hospitalisation",
        "frequence": "Semestrielle",
    },
    {
        "axe": "4", "intervention": "4.2.2",
        "indicateur": "Proportion des patients hospitalisés recevant au moins "
                      "un antibiotique le jour de l'enquête",
        "numerateur": "Patients sous antibiotique",
        "denominateur": "Patients hospitalisés le jour de l'enquête",
        "reference": "à établir par enquête de prévalence ponctuelle",
        "source_reference": "",
        "source_donnees": "Enquête annuelle de prévalence de l'usage des "
                          "antimicrobiens",
        "frequence": "Annuelle",
    },
    {
        "axe": "4", "intervention": "4.2.2",
        "indicateur": "Part des antibiotiques du groupe Access dans la "
                      "consommation hospitalière totale, classification AWaRe",
        "numerateur": "Doses définies journalières du groupe Access",
        "denominateur": "Doses définies journalières, tous groupes",
        "reference": "à établir la première année",
        "source_reference": "",
        "source_donnees": "Données de dispensation des pharmacies "
                          "hospitalières",
        "frequence": "Annuelle",
    },
    {
        "axe": "4", "intervention": "4.1.1",
        "indicateur": "Proportion des formations sanitaires n'ayant connu "
                      "aucune rupture de stock d'un antibiotique traceur sur "
                      "l'année",
        "numerateur": "Formations sanitaires sans rupture déclarée",
        "denominateur": "Formations sanitaires suivies par la centrale "
                        "d'achat",
        "reference": "à établir la première année",
        "source_reference": "",
        "source_donnees": "Suivi des stocks de la centrale d'achat",
        "frequence": "Trimestrielle",
    },
    {
        "axe": "5", "intervention": "5.1.1",
        "indicateur": "Proportion des réunions statutaires du groupe de "
                      "coordination multisectorielle effectivement tenues",
        "numerateur": "Réunions tenues avec compte rendu",
        "denominateur": "Réunions prévues par le texte de création",
        "reference": "à établir la première année",
        "source_reference": "",
        "source_donnees": "Secrétariat du groupe de coordination",
        "frequence": "Annuelle",
    },
    {
        "axe": "5", "intervention": "5.2.2",
        "indicateur": "Part du coût du plan effectivement couverte par des "
                      "crédits inscrits au budget national",
        "numerateur": "Crédits inscrits et notifiés sur l'exercice",
        "denominateur": "Coût annuel programmé par le plan",
        "reference": "à établir la première année",
        "source_reference": "",
        "source_donnees": "Loi de finances et notifications budgétaires",
        "frequence": "Annuelle",
    },
]
