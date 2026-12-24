#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Relève ce qui entoure le gène de carbapénémase sur les enregistrements longs.

Savoir qu'un gène est porté par un plasmide ne dit pas ce qui le déplace.
Ce script lit la table de caractéristiques de chaque enregistrement long
identifié par contexte.py, repère la séquence codante de la carbapénémase et
relève ce qui l'entoure : gènes voisins, séquences d'insertion, transposons,
intégrons.

Écrit  data/environnement_genetique.csv  et  data/environnement.json.

    python3 -I scripts/environnement.py
"""
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
CACHE = DATA / "tables_caracteristiques"
AGENT = "portfolio-carbapenemases/1.0 (usage academique)"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
LOT = 20
FENETRE = 10000

# Un nom de gene peut etre colle a un autre mot par un tiret bas, que la
# limite de mot des expressions regulieres ne franchit pas : les bornes sont
# donc ecrites a la main.
CIBLES = {
    "NDM": re.compile(r"(?<![A-Za-z0-9])(?:NDM|New Delhi metallo)"
                      r"(?![A-Za-z0-9])", re.I),
    "OXA-48-like": re.compile(r"(?<![A-Za-z0-9])OXA[ _-]?"
                              r"(?:48|181|204|232|162|244|245|438|484|519|"
                              r"1205|1181|505|731|14\d\d)"
                              r"(?![A-Za-z0-9])", re.I),
}
# Repli quand le deposant n'a annote que « beta-lactamase » : une sequence
# codante de la longueur attendue, dans un enregistrement dont on sait deja
# qu'il porte le gene.
GENERIQUE = re.compile(r"beta[- ]?lactamase|carbapenemase|metallo", re.I)
LONGUEURS = {"NDM": (813, 6), "OXA-48-like": (798, 6)}
# Elements mobiles recherches nommement, d'apres la litterature.
MOTIFS = {
    "ISAba125": re.compile(r"ISAba125", re.I),
    "IS26": re.compile(r"\bIS26\b", re.I),
    "IS5": re.compile(r"\bIS5\b", re.I),
    "IS1999": re.compile(r"IS1999", re.I),
    "Tn125": re.compile(r"Tn125", re.I),
    "Tn1999": re.compile(r"Tn1999", re.I),
    "IS3000": re.compile(r"IS3000", re.I),
    "intégrase d’intégron": re.compile(r"integron integrase|\bintI1?\b", re.I),
    "transposase": re.compile(r"transposase", re.I),
    "recombinase": re.compile(r"recombinase|resolvase", re.I),
    "bleomycine (bleMBL)": re.compile(r"bleomycin", re.I),
}


def appel(url, donnees=None, essais=4):
    for tentative in range(essais):
        try:
            requete = urllib.request.Request(
                url, data=donnees, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(requete, timeout=180) as reponse:
                return reponse.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError) as souci:
            if tentative == essais - 1:
                raise
            print(f"  reprise ({souci})", file=sys.stderr)
            time.sleep(2 ** tentative)
    return ""


def table(accessions):
    """Table de caractéristiques d'un lot d'enregistrements, mise en cache."""
    CACHE.mkdir(parents=True, exist_ok=True)
    manquants = [a for a in accessions if not (CACHE / f"{a}.ft").exists()]
    if manquants:
        contenu = appel(
            EUTILS + "efetch.fcgi",
            urllib.parse.urlencode({"db": "nuccore", "rettype": "ft",
                                    "retmode": "text",
                                    "id": ",".join(manquants)}).encode())
        blocs = re.split(r"(?=^>Feature )", contenu, flags=re.M)
        trouves = {}
        for bloc in blocs:
            entete = re.match(r">Feature\s+(\S+)", bloc)
            if not entete:
                continue
            nom = entete.group(1).split("|")
            cle = nom[1] if len(nom) > 1 else nom[0]
            trouves[cle.split(".")[0]] = bloc
        for accession in manquants:
            bloc = trouves.get(accession.split(".")[0], "")
            (CACHE / f"{accession}.ft").write_text(bloc, encoding="utf-8")
        time.sleep(0.4)
    return {a: (CACHE / f"{a}.ft").read_text(encoding="utf-8")
            for a in accessions}


def analyse_table(texte):
    """Caractéristiques d'un enregistrement : (début, fin, type, description)."""
    traits, courant = [], None
    for ligne in texte.splitlines():
        coordonnees = re.match(r"^(\d+)\t(\d+)\t(\S+)", ligne)
        if coordonnees:
            if courant:
                traits.append(courant)
            debut, fin, genre = coordonnees.groups()
            debut, fin = int(debut), int(fin)
            courant = {"debut": min(debut, fin), "fin": max(debut, fin),
                       "sens": "+" if debut <= fin else "-",
                       "type": genre, "texte": []}
        elif courant is not None and ligne.startswith("\t\t\t"):
            champs = ligne.strip().split("\t", 1)
            if len(champs) == 2 and champs[0] in (
                    "product", "gene", "mobile_element_type", "note",
                    "standard_name", "rpt_family"):
                courant["texte"].append(champs[1])
    if courant:
        traits.append(courant)
    for trait in traits:
        trait["description"] = " ; ".join(trait["texte"])
    return traits


def voisin(traits, cible, sens):
    """Trait codant le plus proche d'un côté donné, hors la cible elle-même."""
    candidats = [t for t in traits
                 if t["type"] in ("CDS", "mobile_element", "repeat_region")
                 and t["description"]
                 and not (t["debut"] == cible["debut"] and t["fin"] == cible["fin"])]
    if sens == "amont":
        proches = [t for t in candidats if t["fin"] <= cible["debut"]]
        proches.sort(key=lambda t: cible["debut"] - t["fin"])
    else:
        proches = [t for t in candidats if t["debut"] >= cible["fin"]]
        proches.sort(key=lambda t: t["debut"] - cible["fin"])
    if not proches:
        return "", None
    plus_proche = proches[0]
    distance = (cible["debut"] - plus_proche["fin"] if sens == "amont"
                else plus_proche["debut"] - cible["fin"])
    return plus_proche["description"], distance


def valide_repli(accessions, famille, tables_lues):
    """Exactitude du repère par longueur, mesurée là où le nom suffit.

    Sur les enregistrements dont l'annotation nomme l'enzyme, le repère par
    longueur est appliqué à l'aveugle et comparé au repère par le nom. La
    part d'accord mesure directement le risque pris sur les enregistrements
    où seule la longueur est disponible.
    """
    attendue, marge = LONGUEURS[famille]
    accord = desaccord = 0
    for accession in accessions:
        traits = analyse_table(tables_lues(accession))
        par_nom = [t for t in traits if t["type"] == "CDS"
                   and CIBLES[famille].search(t["description"])]
        if not par_nom:
            continue
        par_longueur = [t for t in traits if t["type"] == "CDS"
                        and GENERIQUE.search(t["description"])
                        and abs(t["fin"] - t["debut"] + 1 - attendue) <= marge]
        if not par_longueur:
            continue
        if (par_longueur[0]["debut"], par_longueur[0]["fin"]) == \
                (par_nom[0]["debut"], par_nom[0]["fin"]):
            accord += 1
        else:
            desaccord += 1
    total = accord + desaccord
    return {"temoins": total, "accord": accord, "desaccord": desaccord,
            "exactitude_pct": round(100 * accord / total, 1) if total else None}


def main():
    longs = list(csv.DictReader((DATA / "contexte_long.csv").open(encoding="utf-8")))
    par_famille = {}
    for ligne in longs:
        par_famille.setdefault(ligne["famille"], []).append(ligne)
    lignes, recapitulatif = [], {}

    for famille, enregistrements in par_famille.items():
        accessions = [e["accession"] for e in enregistrements]
        print(f"{famille} : {len(accessions)} enregistrements longs")
        voisinages, trouves = [], 0
        for debut in range(0, len(accessions), LOT):
            paquet = accessions[debut:debut + LOT]
            tables = table(paquet)
            for accession in paquet:
                traits = analyse_table(tables[accession])
                cibles = [t for t in traits if t["type"] == "CDS"
                          and CIBLES[famille].search(t["description"])]
                repere = "nom du produit"
                if not cibles:
                    attendue, marge = LONGUEURS[famille]
                    cibles = [t for t in traits if t["type"] == "CDS"
                              and GENERIQUE.search(t["description"])
                              and abs(t["fin"] - t["debut"] + 1 - attendue) <= marge]
                    repere = "longueur de la séquence codante"
                if not cibles:
                    continue
                trouves += 1
                cible = cibles[0]
                amont, distance_amont = voisin(traits, cible, "amont")
                aval, distance_aval = voisin(traits, cible, "aval")
                proches = [t["description"] for t in traits
                           if t["description"]
                           and t["debut"] < cible["fin"] + FENETRE
                           and t["fin"] > cible["debut"] - FENETRE
                           and t is not cible]
                drapeaux = {nom: bool(any(motif.search(p) for p in proches))
                            for nom, motif in MOTIFS.items()}
                voisinages.append(drapeaux)
                lignes.append({
                    "accession": accession, "famille": famille,
                    "repere_par": repere,
                    "produit_cible": cible["description"][:120],
                    "voisin_amont": amont[:110],
                    "distance_amont_nt": distance_amont,
                    "voisin_aval": aval[:110],
                    "distance_aval_nt": distance_aval,
                    "traits_dans_10kb": len(proches),
                    **{f"presence_{nom}": "oui" if valeur else "non"
                       for nom, valeur in drapeaux.items()},
                })
            if (debut + LOT) % 200 < LOT:
                print(f"  {min(debut + LOT, len(accessions))}/{len(accessions)}")

        aval_frequents = Counter(
            l["voisin_aval"] for l in lignes
            if l["famille"] == famille and l["voisin_aval"])
        amont_frequents = Counter(
            l["voisin_amont"] for l in lignes
            if l["famille"] == famille and l["voisin_amont"])
        recapitulatif[famille] = {
            "enregistrements_longs": len(accessions),
            "gene_localise": trouves,
            "validation_du_repli_par_longueur": valide_repli(
                accessions, famille,
                lambda a: (CACHE / f"{a}.ft").read_text(encoding="utf-8")
                if (CACHE / f"{a}.ft").exists() else ""),
            "repere_par": dict(Counter(
                l["repere_par"] for l in lignes if l["famille"] == famille)),
            "elements_mobiles": {
                nom: sum(1 for v in voisinages if v[nom]) for nom in MOTIFS},
            "part_elements_mobiles_pct": {
                nom: round(100 * sum(1 for v in voisinages if v[nom])
                           / max(len(voisinages), 1), 1) for nom in MOTIFS},
            "voisins_aval_frequents": aval_frequents.most_common(8),
            "voisins_amont_frequents": amont_frequents.most_common(8),
            "au_moins_un_element_mobile_pct": round(
                100 * sum(1 for v in voisinages if any(v.values()))
                / max(len(voisinages), 1), 1),
        }
        print(json.dumps(recapitulatif[famille], ensure_ascii=False, indent=2))

    champs = list(lignes[0])
    with (DATA / "environnement_genetique.csv").open(
            "w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=champs)
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
    (DATA / "environnement.json").write_text(
        json.dumps(recapitulatif, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print("\necrit data/environnement_genetique.csv")


if __name__ == "__main__":
    main()


# --- Figure -----------------------------------------------------------------
# Appelable seule : python3 -I -c "import sys; sys.path.insert(0,'scripts');
#   import environnement, json; environnement.figure()"

ELEMENTS_MONTRES = ["ISAba125", "Tn125", "bleomycine (bleMBL)", "IS1999",
                    "Tn1999", "IS26", "IS3000", "intégrase d’intégron",
                    "transposase"]


def figure():
    """Signatures d'éléments mobiles des deux familles, côte à côte."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import analyse

    encre, estompe, trait = "#12303d", "#64757d", "#dde7ea"
    couleurs = {"NDM": "#b3261e", "OXA-48-like": "#0b4f5c"}
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.edgecolor": trait, "axes.labelcolor": encre,
        "xtick.color": estompe, "ytick.color": estompe,
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.dpi": 100})

    bilan = json.loads((DATA / "environnement.json").read_text(
        encoding="utf-8"))
    familles = list(bilan)
    figure_, (gauche, droite) = plt.subplots(
        1, 2, figsize=(13.2, 5.2), layout="constrained",
        gridspec_kw={"width_ratios": [1.35, 1]})

    y = np.arange(len(ELEMENTS_MONTRES))
    hauteur = .36
    for rang, famille in enumerate(familles):
        parts = [bilan[famille]["part_elements_mobiles_pct"][nom]
                 for nom in ELEMENTS_MONTRES]
        decalage = (rang - (len(familles) - 1) / 2) * hauteur
        gauche.barh(y + decalage, parts, hauteur,
                    color=couleurs.get(famille, estompe),
                    label=f"{famille} (n = "
                          f"{bilan[famille]['gene_localise']})")
        for position, part in zip(y + decalage, parts):
            if part > 0:
                gauche.text(part + 1.2, position,
                            f"{part:.0f}".replace(".", ",") + " %",
                            va="center", fontsize=8.5, color=encre)
    noms_affiches = [nom.replace("bleomycine", "bléomycine")
                     for nom in ELEMENTS_MONTRES]
    gauche.set_yticks(y, noms_affiches)
    gauche.invert_yaxis()
    gauche.set_xlim(0, 108)
    gauche.set_xlabel("Part des enregistrements où l’élément est présent "
                      "dans les 10 kb entourant le gène")
    gauche.legend(frameon=False, fontsize=9, loc="center right",
                  bbox_to_anchor=(1.0, .42))
    gauche.xaxis.grid(True, color=trait)
    gauche.set_axisbelow(True)
    gauche.set_title("Fréquence de chaque élément dans la fenêtre de 10 kb",
                     loc="left",
                     color=encre, fontweight="bold", fontsize=11)

    categories = ["bléomycine\n(bleMBL)", "séquence d’insertion\nou transposase",
                  "autre gène"]
    for rang, famille in enumerate(familles):
        voisins = (bilan[famille]["voisins_amont_frequents"]
                   + bilan[famille]["voisins_aval_frequents"])
        total = sum(n for _, n in voisins) or 1
        bleo = sum(n for nom, n in voisins if MOTIFS["bleomycine (bleMBL)"]
                   .search(nom))
        mobile = sum(n for nom, n in voisins
                     if MOTIFS["transposase"].search(nom)
                     or re.search(r"\bIS\d|insertion sequence", nom, re.I))
        parts = [100 * bleo / total, 100 * mobile / total,
                 100 * (total - bleo - mobile) / total]
        decalage = (rang - (len(familles) - 1) / 2) * hauteur
        droite.barh(np.arange(3) + decalage, parts, hauteur,
                    color=couleurs.get(famille, estompe))
        for position, part in zip(np.arange(3) + decalage, parts):
            droite.text(part + 1.2, position,
                        f"{part:.0f}".replace(".", ",") + " %", va="center",
                        fontsize=8.5, color=encre)
    droite.set_yticks(np.arange(3), categories)
    droite.invert_yaxis()
    droite.set_xlim(0, 100)
    droite.set_xlabel("Part des voisins immédiats les plus fréquents")
    droite.xaxis.grid(True, color=trait)
    droite.set_axisbelow(True)
    droite.set_title("Composition des voisins immédiats", loc="left",
                     color=encre, fontweight="bold", fontsize=11)

    figure_.suptitle(
        "Éléments mobiles relevés dans les 10 000 paires de bases entourant "
        "le gène, par famille",
        fontsize=11.5, color=encre, x=0.008, ha="left")
    analyse.enregistrer(figure_, "fig_environnement.png")
