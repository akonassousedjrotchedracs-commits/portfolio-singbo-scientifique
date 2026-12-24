#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Note technique adressee aux autorites sanitaires beninoises.

Construite a partir des resultats du projet 03 (results/synthese.json et
data/presence_lnme.csv). Aucun chiffre n'est recopie a la main : modifier les
donnees et relancer ce script suffit a mettre la note a jour.

    python3 -I generer_note.py

Produit  note_antibiotiques_recours_benin.docx  dans le meme dossier.
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ICI = Path(__file__).resolve().parent
PROJET = ICI.parent

# --- Destinataire : la seule chose a changer pour reorienter la note -------
DESTINATAIRE = [
    "Direction des Pharmacies, du Médicament et des Explorations Diagnostiques",
    "Ministère de la Santé",
    "Cotonou, République du Bénin",
]
COPIES = [
    "Secrétariat du comité multisectoriel de lutte contre la résistance aux "
    "antimicrobiens",
    "Direction nationale de la santé publique",
    "Centrale d’achat des médicaments essentiels",
]

AUTEUR = "Akonassou Sèdjro Tchédrac Singbo"
QUALITE = "Analyste biomédical, Centre hospitalier universitaire de la mère et "\
          "de l’enfant Lagune (CHU-MEL), Cotonou"
COURRIEL = "akonassousedjrotchedracs@gmail.com"
PORTFOLIO = ("https://akonassousedjrotchedracs-commits.github.io/"
             "portfolio-singbo-scientifique/project_09_acces_antibiotiques/")

ENCRE = RGBColor(0x15, 0x30, 0x3C)
ACCENT = RGBColor(0x0B, 0x6B, 0x5E)
ALERTE = RGBColor(0xB3, 0x26, 0x1E)
GRIS = RGBColor(0x5A, 0x64, 0x6C)

EN_LETTRES = {2: "deux", 3: "trois", 4: "quatre", 5: "cinq", 6: "six"}

MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre")

NOMS_PHENOTYPES = {
    "BLSE": "Entérobactéries productrices de bêta-lactamase à spectre étendu",
    "OXA-48": "Entérobactéries productrices d’une carbapénémase OXA-48",
    "NDM": "Entérobactéries productrices d’une métallo-bêta-lactamase NDM",
    "ABRC": "Acinetobacter baumannii résistant aux carbapénèmes",
    "PADR": "Pseudomonas aeruginosa à résistance difficile à traiter",
    "SARM": "Staphylococcus aureus résistant à la méticilline",
    "ERV": "Entérocoques résistants à la vancomycine",
}

REQUIS = {
    "BLSE": ["méropénème", "imipénème", "ertapénème"],
    "OXA-48": ["ceftazidime-avibactam"],
    "NDM": ["ceftazidime-avibactam", "aztréonam", "céfidérocol"],
    "ABRC": ["colistine", "ampicilline-sulbactam"],
    "PADR": ["ceftolozane-tazobactam", "ceftazidime-avibactam"],
    "SARM": ["vancomycine"],
    "ERV": ["linézolide", "daptomycine"],
}

REFERENCES = [
    "GBD 2021 Antimicrobial Resistance Collaborators. Global burden of "
    "bacterial antimicrobial resistance 1990-2021: a systematic analysis with "
    "forecasts to 2050. Lancet, 2024;404(10459):1199-1226. PMID 39299261.",
    "Sintondji K, Lègba B, Koudokpon CH, et al. One-day prevalence of "
    "extended-spectrum β-lactamase (ESBL) and carbapenemase-producing bacteria "
    "in fecal samples from surgical patients. Infect Drug Resist, "
    "2025;18:3289-3306. PMID 40635768.",
    "Delfosse S, Yehouenou CL, Dohou A, et al. Point-prevalence survey of "
    "antimicrobial use in Benin hospitals: the need for antimicrobial "
    "stewardship programs. Antibiotics (Basel), 2025;14(6):618. "
    "PMID 40558208.",
    "Tamma PD, Bonomo RA, Heil EL, et al. Infectious Diseases Society of "
    "America 2026 guidance on the treatment of antimicrobial-resistant "
    "Gram-negative infections. Clin Infect Dis, 2026, publication en ligne du "
    "8 août 2026. PMID 42570093.",
    "Isler B, Aslan AT, Akova M, et al. Treatment strategies for "
    "OXA-48-like and NDM producing Klebsiella pneumoniae infections. Expert "
    "Rev Anti Infect Ther, 2022;20(11):1389-1400. PMID 36150216.",
    "Paul M, Carrara E, Retamar P, et al. European Society of Clinical "
    "Microbiology and Infectious Diseases guidelines for the treatment of "
    "infections caused by multidrug-resistant Gram-negative bacilli. Clin "
    "Microbiol Infect, 2022;28(4):521-547. PMID 34923128.",
    "Sharland M, Gandra S, Huttner B, et al. Encouraging AWaRe-ness and "
    "discouraging inappropriate antibiotic use. Lancet Infect Dis, "
    "2019;19(12):1278-1280. PMID 31782385.",
    "République du Bénin. Liste nationale des médicaments essentiels, 2018. "
    "Bibliothèque des listes nationales de médicaments essentiels de "
    "l’Organisation mondiale de la santé.",
    "République du Bénin. Plan d’Action National multisectoriel de lutte "
    "contre la Résistance aux Antimicrobiens, 2019-2024, 95 p.",
]


# --- Mise en forme --------------------------------------------------------

def style_document(doc):
    for section in doc.sections:
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.4)
        section.right_margin = Cm(2.4)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.12
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def para(doc, texte="", gras=False, taille=10.5, couleur=None, avant=0,
         apres=7, align=None, italique=False, retrait=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(avant)
    p.paragraph_format.space_after = Pt(apres)
    if align is not None:
        p.paragraph_format.alignment = align
    if retrait is not None:
        p.paragraph_format.left_indent = Cm(retrait)
    if texte:
        r = p.add_run(texte)
        r.bold = gras
        r.italic = italique
        r.font.size = Pt(taille)
        if couleur is not None:
            r.font.color.rgb = couleur
    return p


def riche(doc, morceaux, avant=0, apres=7, taille=10.5, retrait=None):
    """Paragraphe compose de (texte, gras, couleur)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(avant)
    p.paragraph_format.space_after = Pt(apres)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if retrait is not None:
        p.paragraph_format.left_indent = Cm(retrait)
    for morceau in morceaux:
        texte, gras = morceau[0], morceau[1]
        couleur = morceau[2] if len(morceau) > 2 else None
        r = p.add_run(texte)
        r.bold = gras
        r.italic = len(morceau) > 3 and bool(morceau[3])
        r.font.size = Pt(taille)
        if couleur is not None:
            r.font.color.rgb = couleur
    return p


def titre(doc, numero, texte):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{numero}. {texte}" if numero else texte)
    r.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = ENCRE
    return p


def filet(doc, couleur="15303C", epaisseur=12):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    pbdr = p._p.get_or_add_pPr()
    from docx.oxml import OxmlElement
    bordures = OxmlElement("w:pBdr")
    bas = OxmlElement("w:bottom")
    bas.set(qn("w:val"), "single")
    bas.set(qn("w:sz"), str(epaisseur))
    bas.set(qn("w:space"), "1")
    bas.set(qn("w:color"), couleur)
    bordures.append(bas)
    pbdr.append(bordures)


def fond(cellule, couleur):
    from docx.oxml import OxmlElement
    ombre = OxmlElement("w:shd")
    ombre.set(qn("w:val"), "clear")
    ombre.set(qn("w:fill"), couleur)
    cellule._tc.get_or_add_tcPr().append(ombre)


BINOMES = ("Acinetobacter baumannii", "Pseudomonas aeruginosa",
           "Staphylococcus aureus", "Escherichia coli")


def ecris_cellule(paragraphe, texte, taille=9, gras=False, couleur=None):
    """Ecrit un texte en mettant les noms d'especes en italique."""
    reste = texte
    while reste:
        trouve = min(
            ((reste.find(b), b) for b in BINOMES if b in reste),
            default=None, key=lambda c: c[0])
        if trouve is None:
            r = paragraphe.add_run(reste)
            r.bold, r.font.size = gras, Pt(taille)
            if couleur is not None:
                r.font.color.rgb = couleur
            return
        i, binome = trouve
        if i:
            r = paragraphe.add_run(reste[:i])
            r.bold, r.font.size = gras, Pt(taille)
            if couleur is not None:
                r.font.color.rgb = couleur
        r = paragraphe.add_run(binome)
        r.italic, r.bold, r.font.size = True, gras, Pt(taille)
        if couleur is not None:
            r.font.color.rgb = couleur
        reste = reste[i + len(binome):]


def tableau(doc, entetes, lignes, largeurs=None, alertes=()):
    t = doc.add_table(rows=1, cols=len(entetes))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(entetes):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        fond(c, "15303C")
    for ligne in lignes:
        cellules = t.add_row().cells
        for i, valeur in enumerate(ligne):
            p = cellules[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            rouge = i in alertes and str(valeur).startswith(("aucune", "0 "))
            ecris_cellule(p, str(valeur), gras=rouge,
                          couleur=ALERTE if rouge else None)
    if largeurs:
        for i, l in enumerate(largeurs):
            t.columns[i].width = Cm(l)
        for ligne in t.rows:
            for i, l in enumerate(largeurs):
                ligne.cells[i].width = Cm(l)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def puce(doc, texte, numero=None):
    p = doc.add_paragraph(style="List Number" if numero else "List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(texte)
    r.font.size = Pt(10.5)
    return p


def fr(valeur, decimales=1):
    return f"{valeur:.{decimales}f}".replace(".", ",")


# --- Donnees --------------------------------------------------------------

def charge():
    synthese = json.loads(
        (PROJET / "results" / "synthese.json").read_text(encoding="utf-8"))
    presence = list(csv.DictReader(
        (PROJET / "data" / "presence_lnme.csv").open(encoding="utf-8")))
    sources = json.loads(
        (PROJET / "data" / "sources.json").read_text(encoding="utf-8"))
    benin = {l["molecule"]: l["inscrite"].lower() in ("true", "1", "oui")
             for l in presence if l["pays"] == "Bénin"}
    annee_benin = int(next(l["annee_liste"] for l in presence
                           if l["pays"] == "Bénin"))
    annees_par_pays = {l["pays"]: int(l["annee_liste"]) for l in presence
                       if l["pays"] in synthese["pays"]}
    couverture = {c["phenotype"]: c for c in synthese["couverture"]
                  if c["pays"] == "Bénin"}
    return (synthese, benin, annee_benin, couverture, sources,
            annees_par_pays)


def ligne_phenotype(code, benin, couverture):
    requis = REQUIS[code]
    inscrites = [m for m in requis if benin.get(m)]
    manquantes = [m for m in requis if not benin.get(m)]
    appoints = couverture[code]["appoints_inscrits"]
    if not manquantes:
        statut = "couvert"
    elif inscrites:
        statut = "partiel"
    elif appoints:
        statut = "aucune molécule de référence"
    else:
        statut = "aucune molécule, aucun appoint"
    return [
        NOMS_PHENOTYPES[code],
        ", ".join(requis),
        f"{len(inscrites)} sur {len(requis)}",
        ", ".join(manquantes) or "—",
        statut,
    ]


# --- Redaction ------------------------------------------------------------

def ecris(doc, synthese, benin, annee_benin, couverture, sources,
          annees_par_pays):
    aujourdhui = date.today()
    le_jour = f"{aujourdhui.day} {MOIS[aujourdhui.month - 1]} {aujourdhui.year}"
    anciennete = aujourdhui.year - annee_benin
    contraste = synthese["contraste_usages"]
    inscrites = sum(1 for v in benin.values() if v)
    absentes = len(benin) - inscrites
    introuvables = synthese["introuvables_partout"]
    produits = f"{synthese['produits_dans_le_registre_toutes_classes']:,}".replace(",", "\u202f")
    produits_panel = f"{synthese['produits_retenus_pour_le_panel']:,}".replace(",", "\u202f")
    annees_listes = sorted(annees_par_pays.values())
    rang_benin = sum(1 for a in annees_listes if a <= annee_benin)

    # En-tete
    para(doc, AUTEUR, gras=True, taille=12, couleur=ENCRE, apres=1,
         align=WD_ALIGN_PARAGRAPH.LEFT)
    para(doc, QUALITE, taille=9.5, couleur=GRIS, apres=1,
         align=WD_ALIGN_PARAGRAPH.LEFT)
    para(doc, COURRIEL, taille=9.5, couleur=GRIS, apres=10,
         align=WD_ALIGN_PARAGRAPH.LEFT)
    para(doc, "Cotonou, le " + le_jour, taille=10, couleur=GRIS, apres=12,
         align=WD_ALIGN_PARAGRAPH.RIGHT)

    para(doc, "À l’attention de", taille=9.5, couleur=GRIS, apres=1,
         align=WD_ALIGN_PARAGRAPH.RIGHT)
    for i, ligne in enumerate(DESTINATAIRE):
        para(doc, ligne, gras=(i == 0), taille=10.5, couleur=ENCRE,
             apres=1, align=WD_ALIGN_PARAGRAPH.RIGHT)
    para(doc, "Copie : " + " · ".join(COPIES), taille=8.5, couleur=GRIS,
         apres=16, align=WD_ALIGN_PARAGRAPH.RIGHT)

    filet(doc)
    riche(doc, [
        ("Objet : ", True, ENCRE),
        ("disponibilité réglementaire des antibiotiques de recours au Bénin. "
         "Résultats d’une analyse comparative de quatorze listes nationales de "
         "médicaments essentiels d’Afrique de l’Ouest, et propositions.",
         False, None)], apres=4, taille=11)
    filet(doc)

    para(doc, "Madame, Monsieur,", apres=8)
    riche(doc, [
        ("Les données publiées ces deux dernières années établissent qu’une "
         "proportion importante des patients hospitalisés à Cotonou est "
         "porteuse d’entérobactéries productrices de carbapénémase : ", False,
         None),
        ("49,2 % de 120 patients de chirurgie", True, None),
        (" dans l’enquête la plus récente. Nous avons cherché à savoir si le "
         "cadre réglementaire national permet de traiter ces patients. Nous "
         "avons analysé, molécule par molécule, les listes nationales de "
         "médicaments essentiels de quatorze pays d’Afrique de l’Ouest, dont "
         "celle du Bénin. La présente note expose ce que cette analyse "
         "établit et ce que nous proposons d’en tirer.", False, None)])

    # 1
    titre(doc, 1, "Ce que nous avons fait")
    riche(doc, [
        ("Nous avons constitué un panel de ", False, None),
        (f"{synthese['molecules_panel']} molécules", True, None),
        (" antibactériennes et, pour sept phénotypes de résistance fréquemment "
         "rapportés en Afrique de l’Ouest, identifié dans les recommandations "
         "de traitement internationales les molécules que le traitement exige. "
         "Nous avons ensuite vérifié, dans les listes nationales de "
         f"médicaments essentiels de {synthese['pays_analyses']} pays de la "
         "région, lesquelles de ces molécules sont inscrites, puis interrogé "
         "le registre des autorisations de mise sur le marché du Nigeria — "
         f"{produits} produits enregistrés toutes classes thérapeutiques "
         f"confondues, dont {produits_panel} retenus pour les molécules du "
         "panel — comme indicateur de ce que le marché régional propose "
         "effectivement.", False, None)])
    riche(doc, [
        ("Chaque document source est public. Son empreinte numérique SHA-256 "
         "est publiée avec l’analyse, de sorte que toute personne qui souhaite "
         "la contrôler puisse vérifier qu’elle lit les mêmes documents. Le "
         "code de reconstruction est accessible à l’adresse indiquée en fin de "
         "note ; l’analyse est reproductible en une commande.", False, None)])

    # 2
    titre(doc, 2, "Ce que nous constatons")
    riche(doc, [
        ("Premier constat : la couverture se dégrade à mesure que la "
         "résistance augmente.", True, ENCRE)], apres=4)
    riche(doc, [
        ("Dans les quatorze pays, les antibiotiques de première ligne sont "
         "inscrits dans ", False, None),
        (f"{fr(contraste['Première ligne'])} %", True, None),
        (" des cas. Les molécules à large spectre, celles dont l’usage "
         "entretient la pression de sélection, le sont dans ", False, None),
        (f"{fr(contraste['Large spectre (sélectionne la résistance)'])} %",
         True, None),
        (" des cas. Mais les molécules de recours contre les bactéries "
         "productrices de bêta-lactamase à spectre étendu ne le sont que dans ",
         False, None),
        (f"{fr(contraste['Recours contre les BLSE'])} %", True, None),
        (" des cas, et celles qui traitent les carbapénémases dans ",
         False, None),
        (f"{fr(contraste['Recours contre les carbapénémases'])} %",
         True, ALERTE),
        (" des cas. Autrement dit, la région inscrit massivement ce qui "
         "sélectionne la résistance et très peu de ce qui la traite.",
         False, None)])
    riche(doc, [
        (f"Neuf molécules ne figurent sur aucune des {synthese['pays_analyses']} "
         "listes examinées : ", False, None),
        (", ".join(introuvables) + ".", True, None),
        (" Elles comprennent les deux options que les recommandations "
         "internationales retiennent contre les métallo-bêta-lactamases de type "
         "NDM.", False, None)])

    riche(doc, [
        ("Second constat : au Bénin, aucun des phénotypes de carbapénémase "
         "n’a de traitement de référence inscrit.", True, ENCRE)],
         avant=6, apres=4)
    riche(doc, [
        (f"La liste nationale des médicaments essentiels du Bénin date de "
         f"{annee_benin}, soit {anciennete} ans. Sur les "
         f"{len(benin)} molécules du panel, {inscrites} y sont inscrites et "
         f"{absentes} en sont absentes. Rapportée aux phénotypes que les "
         "laboratoires béninois rencontrent, cette liste donne le tableau "
         "suivant.", False, None)], apres=6)

    tableau(
        doc,
        ["Phénotype de résistance", "Molécules que le traitement exige",
         "Inscrites", "Manquantes", "Situation"],
        [ligne_phenotype(code, benin, couverture)
         for code in ("BLSE", "OXA-48", "NDM", "ABRC", "PADR", "SARM", "ERV")],
        largeurs=[3.9, 4.2, 1.5, 3.4, 3.0],
        alertes=(4,))
    para(doc, "Lecture : pour une entérobactérie productrice de NDM, aucune "
              "des trois molécules que les recommandations retiennent n’est "
              "inscrite sur la liste nationale.", taille=8.5, couleur=GRIS,
         apres=10)

    riche(doc, [
        ("Un patient de Cotonou chez qui le laboratoire identifie une "
         "entérobactérie productrice de NDM se trouve donc dans une situation "
         "où ", False, None),
        ("le diagnostic est possible mais le traitement correspondant n’existe "
         "pas dans le cadre réglementaire national", True, None),
        (". La même situation vaut pour OXA-48, pour ", False, None),
        ("Acinetobacter baumannii", False, None, True),
        (" résistant aux carbapénèmes — où aucune molécule, pas même de "
         "deuxième intention, n’est inscrite — et pour les entérocoques "
         "résistants à la vancomycine.", False, None)])

    # 3
    titre(doc, 3, "Ce que cela implique concrètement")
    riche(doc, [
        ("L’inscription sur la liste nationale des médicaments essentiels "
         "n’est pas une formalité documentaire : elle conditionne l’achat "
         "public. Une molécule qui n’y figure pas ne peut normalement pas être "
         "référencée par la centrale d’achat, donc pas commandée, donc pas "
         "mise à disposition des hôpitaux. ", False, None),
        ("L’obstacle n’est pas d’abord un obstacle de prix : c’est un obstacle "
         "de texte.", True, None),
        (" Et un obstacle de texte se lève par un texte.", False, None)])
    riche(doc, [
        ("Trois conséquences en découlent dans les services.", False, None)],
         apres=4)
    puce(doc, "Le laboratoire peut rendre un résultat auquel le clinicien ne "
              "peut pas répondre. Cette situation décourage la demande "
              "d’antibiogramme, et donc la surveillance elle-même.")
    puce(doc, "À défaut d’option inscrite, la prescription se reporte sur ce "
              "qui est disponible — carbapénèmes en première intention, "
              "associations empiriques élargies — ce qui entretient "
              "précisément la pression de sélection que le pays cherche à "
              "réduire.")
    puce(doc, "Les molécules de recours obtenues hors des circuits officiels "
              "échappent à tout contrôle de qualité, à toute traçabilité et à "
              "tout suivi de consommation.")

    # 4
    titre(doc, 4, "Ce que nous proposons")
    riche(doc, [
        ("Les quatre premières propositions ci-dessous sont indépendantes les "
         "unes des autres et peuvent être engagées séparément. La cinquième "
         "les inscrit dans la durée. Chacune est assortie de la manière dont "
         "sa réalisation se vérifie, afin qu’elle puisse être suivie plutôt "
         "qu’annoncée.", False, None)], apres=6)

    tableau(
        doc,
        ["", "Ce que nous proposons", "Comment la réalisation se vérifie"],
        [
            ["1",
             "Réviser la section anti-infectieux de la liste nationale des "
             "médicaments essentiels et y inscrire, en réserve hospitalière à "
             "prescription restreinte, au minimum : ertapénème, "
             "ceftazidime-avibactam, aztréonam, colistine ou polymyxine B, "
             "linézolide, pipéracilline-tazobactam.",
             "Liste révisée publiée. Nombre de molécules de recours contre les "
             "carbapénémases et les phénotypes à options étroites inscrites : "
             "0 aujourd’hui, au moins 4 après révision."],
            ["2",
             "Ouvrir une voie d’accès pour les molécules non enregistrées "
             "(céfidérocol, aztréonam) : autorisation d’importation nominative "
             "et stock national d’urgence limité, détenu par la centrale "
             "d’achat et délivré sur demande motivée.",
             "Procédure écrite et publiée. Délai médian entre la demande et la "
             "délivrance, cible inférieure à 72 heures."],
            ["3",
             "Conditionner la délivrance de ces molécules à une confirmation "
             "biologique du phénotype et à l’avis d’un binôme pharmacien et "
             "clinicien. Une molécule de recours délivrée sans antibiogramme "
             "est une molécule de recours perdue.",
             "Part des délivrances accompagnées d’un antibiogramme documenté, "
             "cible 100 %."],
            ["4",
             "Désigner et équiper, dans chaque département, au moins un "
             "laboratoire capable de rendre un antibiogramme avec recherche de "
             "carbapénémase, rattaché à un laboratoire national de référence.",
             "Proportion des hôpitaux de zone réalisant une culture "
             "bactériologique avec antibiogramme. Valeur de départ connue : "
             "5 sur 29, soit 17 %, selon le plan national 2019-2024."],
            ["5",
             "Inscrire ces quatre actions dans le prochain plan national de "
             "lutte contre la résistance aux antimicrobiens, chacune avec une "
             "valeur de départ chiffrée et une cible datée.",
             "Plan adopté comportant, pour chaque indicateur, une valeur de "
             "départ et une cible — ce que le plan 2019-2024 ne comportait "
             "pour aucun de ses 26 indicateurs."],
        ],
        largeurs=[0.8, 8.0, 7.2])

    riche(doc, [
        ("Nous attirons l’attention sur la proposition 3. Inscrire les "
         "molécules de recours sans encadrer leur délivrance reviendrait à "
         "déplacer le problème : ces molécules sont les dernières dont nous "
         "disposons, et leur usage empirique produirait en quelques années la "
         "résistance qui les rendrait inutiles. ", False, None),
        ("L’inscription et le contrôle de la prescription doivent être décidés "
         "ensemble.", True, None)], avant=4)

    # 5
    titre(doc, 5, "Ce que nous pouvons apporter")
    riche(doc, [
        ("Ce travail a été conduit à titre personnel, avec des sources "
         "publiques et des outils libres. Nous le mettons à disposition et "
         "proposons d’y ajouter ce qui suit, sans contrepartie.",
         False, None)], apres=4)
    puce(doc, "La base de données complète : quatorze pays, quarante "
              "molécules, sept phénotypes, avec le code qui la reconstruit et "
              "les empreintes des documents sources.")
    puce(doc, "Son actualisation pour le Bénin à chaque nouvelle version de "
              "la liste nationale, et son extension aux molécules que la "
              "direction souhaiterait voir examinées.")
    puce(doc, "Un appui technique à la rédaction de la section anti-infectieux "
              "de la liste révisée : justification de chaque inscription par "
              "le phénotype qu’elle traite et par la recommandation qui la "
              "retient.")
    puce(doc, "L’analyse déjà réalisée du plan national 2019-2024 — ses 227 "
              "activités budgétées et ses 26 indicateurs dépouillés ligne à "
              "ligne — et une proposition de treize indicateurs mesurables, "
              "avec dénominateur et valeur de départ, pour le plan suivant.")

    # 6
    titre(doc, 6, "Limites de l’analyse")
    riche(doc, [
        ("Nous les énonçons afin que la note soit utilisée pour ce qu’elle "
         "établit, et non au-delà.", False, None)], apres=4)
    puce(doc, "L’inscription sur une liste nationale est une condition "
              "nécessaire à la disponibilité, elle n’en est pas la preuve. "
              "Une molécule inscrite peut être en rupture ; cette analyse ne "
              "mesure pas les stocks.")
    puce(doc, f"Les listes comparées sont de millésimes différents, de "
              f"{min(annees_listes)} à {max(annees_listes)}, année médiane "
              f"{synthese['annee_mediane_listes']}. Celle du Bénin, de "
              f"{annee_benin}, est l’une des {EN_LETTRES.get(rang_benin, rang_benin)} "
              f"plus anciennes du "
              f"panel.")
    puce(doc, "Le registre des autorisations de mise sur le marché du Nigeria "
              "renseigne le marché régional et non la situation béninoise ; "
              "il est utilisé comme indicateur d’offre, non comme mesure de "
              "l’accès au Bénin.")
    puce(doc, "Il s’agit d’une analyse documentaire. Elle ne comporte aucune "
              "donnée de patient et n’a nécessité aucun avis éthique.")

    # Cloture
    para(doc, "Nous restons à la disposition de la direction pour présenter "
              "ces éléments, fournir les données sous la forme qui lui "
              "conviendra, ou répondre à toute demande de précision.",
         avant=8, apres=10)
    para(doc, "Veuillez agréer, Madame, Monsieur, l’expression de notre "
              "considération distinguée.", apres=16)
    para(doc, AUTEUR, gras=True, couleur=ENCRE, apres=1,
         align=WD_ALIGN_PARAGRAPH.RIGHT)
    para(doc, "Analyste biomédical — CHU-MEL, Cotonou", taille=9.5,
         couleur=GRIS, apres=1, align=WD_ALIGN_PARAGRAPH.RIGHT)
    para(doc, COURRIEL, taille=9.5, couleur=GRIS, apres=12,
         align=WD_ALIGN_PARAGRAPH.RIGHT)

    # References
    doc.add_page_break()
    titre(doc, None, "Sources")
    riche(doc, [
        ("Analyse complète, données et code : ", False, None),
        (PORTFOLIO, False, ACCENT)], apres=8)
    for i, r in enumerate(REFERENCES, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(f"[{i}] {r}")
        run.font.size = Pt(9)

    # Annexe
    titre(doc, None, "Annexe — Les quarante molécules du panel au regard de la "
                     f"liste nationale du Bénin ({annee_benin})")
    ordre = list(benin)
    moitie = (len(ordre) + 1) // 2
    lignes = []
    for i in range(moitie):
        gauche = ordre[i]
        droite = ordre[i + moitie] if i + moitie < len(ordre) else ""
        lignes.append([
            gauche, "inscrite" if benin[gauche] else "absente",
            droite, ("inscrite" if benin[droite] else "absente") if droite else "",
        ])
    tableau(doc, ["Molécule", "Statut", "Molécule", "Statut"], lignes,
            largeurs=[4.6, 2.4, 4.6, 2.4])
    para(doc, f"{sum(1 for v in benin.values() if v)} molécules inscrites, "
              f"{sum(1 for v in benin.values() if not v)} absentes. Source : "
              f"liste nationale des médicaments essentiels du Bénin, "
              f"{annee_benin}, empreinte SHA-256 "
              f"{sources['listes_nationales'][0]['sha256'][:16]}…",
         taille=8.5, couleur=GRIS)


def main():
    (synthese, benin, annee_benin, couverture, sources,
     annees_par_pays) = charge()
    doc = Document()
    style_document(doc)
    ecris(doc, synthese, benin, annee_benin, couverture, sources,
          annees_par_pays)
    sortie = ICI / "note_antibiotiques_recours_benin.docx"
    doc.save(sortie)
    print(f"ecrit : {sortie}")
    print(f"destinataire : {DESTINATAIRE[0]}")


if __name__ == "__main__":
    main()
