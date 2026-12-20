"""Cure les enregistrements NCBI : famille, variante, métadonnées géographiques et temporelles.

Usage : python scripts/curate.py
Lit data/ncbi_brut.jsonl et data/references.fasta.
Écrit data/sequences_curees.csv, data/proteines_<famille>.fasta,
results/qualite_metadonnees.csv et results/conflits_annotation.csv.

Deux principes guident cette étape :
  - la famille est décidée par l'identité de la protéine traduite avec une référence,
    jamais par le texte de l'annotation, qui mélange des gènes sans parenté ;
  - la variante est l'étiquette majoritaire des enregistrements qui partagent exactement
    la même protéine ; les désaccords sont comptés et publiés au lieu d'être écrasés.
"""
import collections
import csv
import json
import re
from pathlib import Path

from Bio import Align

RACINE = Path(__file__).resolve().parents[1]
DATA, RESULTATS = RACINE / "data", RACINE / "results"

SEUIL_FAMILLE = 90.0        # identité minimale, en pourcentage, pour rattacher une protéine
LONGUEUR_MIN, LONGUEUR_MAX = 700, 900
ANNEE_MIN, ANNEE_MAX = 1980, 2026

REGIONS_OMS = {
    "AFR": ["Nigeria", "Tanzania"],
    "AMR": ["Argentina", "Brazil", "Canada", "Cuba", "Ecuador", "Mexico", "Panama",
            "Puerto Rico", "USA", "Venezuela"],
    "EMR": ["Egypt", "Iran", "Iraq", "Kuwait", "Pakistan", "United Arab Emirates"],
    "EUR": ["Croatia", "Denmark", "France", "Georgia", "Germany", "Greece", "Italy",
            "Netherlands", "Poland", "Portugal", "Russia", "Spain", "Switzerland",
            "Turkey", "Ukraine", "United Kingdom"],
    "SEAR": ["Bangladesh", "India", "Indonesia", "Myanmar", "Nepal", "Thailand"],
    "WPR": ["China", "Japan", "Malaysia", "New Zealand", "Philippines", "South Korea", "Taiwan"],
}
PAYS_VERS_REGION = {pays: region for region, liste in REGIONS_OMS.items() for pays in liste}

NOMS_OMS = {
    "AFR": "Afrique", "AMR": "Amériques", "EMR": "Méditerranée orientale",
    "EUR": "Europe", "SEAR": "Asie du Sud-Est", "WPR": "Pacifique occidental",
}

MOTS_HUMAINS = ("homo sapiens", "human", "patient")
MOTS_ANIMAUX = ("chicken", "dog", "canine", "calf", "cattle", "swine", "pig", "bovine",
                "oyster", "sparus", "layer", "poultry", "cow", "horse", "sheep", "goat",
                "fish", "shrimp", "duck", "cat", "felis", "bos ", "sus scrofa", "gallus",
                "bird", "mytilus", "mussel", "bovin", "rat", "mouse", "mus musculus")
MOTS_ENVIRONNEMENT = ("water", "soil", "sewage", "river", "effluent", "environment",
                      "surface", "sediment", "plant", "halimione", "sludge", "wastewater")
# Types de prélèvement qui n'ont de sens qu'en clinique humaine : ils servent à
# rattraper les enregistrements dépourvus de champ « hôte ».
PRELEVEMENTS_CLINIQUES = ("urine", "pus", "blood", "wound", "sputum", "clinical", "tracheal",
                          "respiratory", "csf", "cerebrospinal", "rectal swab", "stool",
                          "catheter", "abscess", "bile", "peritoneal", "nicu", "icu",
                          "aspirate", "secretion", "pleural", "ascites", "drain", "throat")


def lire_references():
    references, nom = {}, None
    for ligne in (DATA / "references.fasta").read_text(encoding="utf-8").splitlines():
        if ligne.startswith(">"):
            nom = ligne[1:].split("|")[0]
            references[nom] = ""
        elif nom:
            references[nom] += ligne.strip()
    return references


def identite(aligneur, proteine, reference):
    """Pourcentage de positions identiques dans le meilleur alignement global."""
    alignement = aligneur.align(proteine, reference)[0]
    gauche, droite = alignement[0], alignement[1]
    identiques = sum(1 for a, b in zip(gauche, droite) if a == b and a != "-")
    return 100.0 * identiques / max(len(gauche), 1)


def etiquette_annotation(enregistrement):
    """Nom de variante lisible dans l'annotation, par exemple « NDM-5 » ; sinon une chaîne vide."""
    texte = " ".join(enregistrement["alleles"] + enregistrement["genes"]
                     + enregistrement["produits"] + [enregistrement["titre"]])
    trouves = re.findall(r"(?:bla)?((?:NDM|OXA)-\d+)", texte, re.I)
    return trouves[0].upper() if trouves else ""


def categorie_hote(hote, source):
    """Renvoie la catégorie d'origine et la façon dont elle a été obtenue.

    Le champ « hôte » prime. S'il est absent, un type de prélèvement proprement
    clinique vaut rattachement à l'humain, mais l'origine reste signalée comme déduite.
    """
    champ_hote = hote.lower().strip()
    if any(mot in champ_hote for mot in MOTS_HUMAINS):
        return "humain", "hôte déclaré"
    if any(mot in champ_hote for mot in MOTS_ANIMAUX):
        return "animal", "hôte déclaré"
    if any(mot in champ_hote for mot in MOTS_ENVIRONNEMENT):
        return "environnement", "hôte déclaré"
    prelevement = source.lower().strip()
    if any(mot in prelevement for mot in MOTS_ANIMAUX):
        return "animal", "type de prélèvement"
    if any(mot in prelevement for mot in MOTS_ENVIRONNEMENT):
        return "environnement", "type de prélèvement"
    if any(mot in prelevement for mot in PRELEVEMENTS_CLINIQUES):
        return "humain", "type de prélèvement"
    if champ_hote or prelevement:
        return "autre ou imprécis", "non classable"
    return "non renseigné", "aucune information"


def annee(date_brute):
    annees = [int(a) for a in re.findall(r"\b(\d{4})\b", date_brute)]
    valides = [a for a in annees if ANNEE_MIN <= a <= ANNEE_MAX]
    return valides[0] if valides else ""


def main():
    RESULTATS.mkdir(exist_ok=True)
    references = lire_references()
    bruts = [json.loads(ligne) for ligne in (DATA / "ncbi_brut.jsonl").open(encoding="utf-8")]

    retenus = [x for x in bruts
               if len(x["traductions"]) == 1 and LONGUEUR_MIN < len(x["sequence"]) < LONGUEUR_MAX]
    print(f"{len(bruts)} enregistrements bruts, {len(retenus)} avec une séquence codante unique")

    aligneur = Align.PairwiseAligner(scoring="blastp", mode="global")
    proteines_uniques = sorted({x["traductions"][0] for x in retenus})
    print(f"{len(proteines_uniques)} protéines distinctes à comparer aux références")
    appartenance = {}
    for proteine in proteines_uniques:
        scores = {fam: identite(aligneur, proteine, ref) for fam, ref in references.items()}
        meilleure = max(scores, key=scores.get)
        appartenance[proteine] = (
            meilleure if scores[meilleure] >= SEUIL_FAMILLE else "hors périmètre",
            round(scores[meilleure], 2))

    # Étiquette de variante : annotation majoritaire parmi les enregistrements d'une même protéine.
    annotations = collections.defaultdict(collections.Counter)
    for x in retenus:
        etiquette = etiquette_annotation(x)
        if etiquette:
            annotations[x["traductions"][0]][etiquette] += 1

    identifiants, variantes, conflits = {}, {}, []
    for index, proteine in enumerate(
            sorted(proteines_uniques, key=lambda p: -sum(annotations[p].values())), start=1):
        famille = appartenance[proteine][0]
        prefixe = "HORS" if famille == "hors périmètre" else famille
        identifiants[proteine] = f"{prefixe}-P{index:03d}"
        compte = annotations[proteine]
        if not compte:
            variantes[proteine] = "non annotée"
            continue
        majoritaire, effectif = compte.most_common(1)[0]
        variantes[proteine] = majoritaire
        minoritaires = sum(compte.values()) - effectif
        if minoritaires:
            conflits.append({
                "proteotype": identifiants[proteine], "famille": famille,
                "etiquette_retenue": majoritaire, "effectif_retenu": effectif,
                "etiquettes_minoritaires": "; ".join(
                    f"{nom} x{n}" for nom, n in compte.most_common()[1:]),
                "effectif_minoritaire": minoritaires,
            })

    lignes = []
    for x in retenus:
        proteine = x["traductions"][0]
        famille, score = appartenance[proteine]
        pays = x["lieu_brut"].split(":")[0].strip()
        cat_hote, base_hote = categorie_hote(x["hote_brut"], x["source_brute"])
        lignes.append({
            "accession": x["accession"], "famille": famille, "variante": variantes[proteine],
            "proteotype": identifiants[proteine], "identite_reference_pct": score,
            "organisme": x["organisme"], "pays": pays or "non renseigné",
            "region_oms": NOMS_OMS.get(PAYS_VERS_REGION.get(pays, ""), "non renseigné"),
            "annee": annee(x["date_brute"]), "categorie_hote": cat_hote, "base_categorie_hote": base_hote,
            "longueur_nt": len(x["sequence"]), "longueur_aa": len(proteine),
            "proteine_complete": "oui" if len(proteine) == len(references.get(famille, "")) else "non",
        })

    with (DATA / "sequences_curees.csv").open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=list(lignes[0]))
        ecrivain.writeheader()
        ecrivain.writerows(sorted(lignes, key=lambda l: (l["famille"], l["variante"], l["accession"])))

    # Protéines distinctes de chaque famille, pour l'alignement et l'arbre.
    for famille in references:
        vues = {}
        for ligne, x in zip(lignes, retenus):
            if ligne["famille"] == famille and ligne["proteine_complete"] == "oui":
                vues.setdefault(x["traductions"][0], ligne)
        chemin = DATA / f"proteines_{famille.replace('-', '_')}.fasta"
        with chemin.open("w", encoding="utf-8") as fichier:
            for proteine, ligne in sorted(vues.items(), key=lambda kv: kv[1]["proteotype"]):
                # MAFFT tronque les identifiants au premier espace : on les en prive.
                etiquette_sans_espace = ligne["variante"].replace(" ", "_")
                fichier.write(f">{ligne['proteotype']}|{etiquette_sans_espace}\n{proteine}\n")
        total_famille = [l for l in lignes if l["famille"] == famille]
        tronquees = sum(1 for l in total_famille if l["proteine_complete"] == "non")
        print(f"{famille} : {len(total_famille)} séquences, dont {tronquees} à protéine "
              f"incomplète écartées de l'arbre ; {len(vues)} protéines complètes distinctes")

    familles = sorted({l["famille"] for l in lignes})
    with (RESULTATS / "qualite_metadonnees.csv").open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["famille", "sequences", "proteine_complete", "proteine_complete_pct",
                           "avec_pays", "avec_pays_pct", "avec_annee", "avec_annee_pct",
                           "avec_hote", "avec_hote_pct", "pays_distincts"])
        for famille in familles:
            sous = [l for l in lignes if l["famille"] == famille]
            pays = sum(1 for l in sous if l["pays"] != "non renseigné")
            ans = sum(1 for l in sous if l["annee"] != "")
            hotes = sum(1 for l in sous if l["categorie_hote"] != "non renseigné")
            n = len(sous)
            complets = sum(1 for l in sous if l["proteine_complete"] == "oui")
            ecrivain.writerow([famille, n, complets, round(100 * complets / n, 1),
                               pays, round(100 * pays / n, 1), ans,
                               round(100 * ans / n, 1), hotes, round(100 * hotes / n, 1),
                               len({l["pays"] for l in sous if l["pays"] != "non renseigné"})])

    with (RESULTATS / "conflits_annotation.csv").open("w", newline="", encoding="utf-8") as fichier:
        champs = ["proteotype", "famille", "etiquette_retenue", "effectif_retenu",
                  "etiquettes_minoritaires", "effectif_minoritaire"]
        ecrivain = csv.DictWriter(fichier, fieldnames=champs)
        ecrivain.writeheader()
        ecrivain.writerows(sorted(conflits, key=lambda c: -c["effectif_minoritaire"]))

    hors = [l for l in lignes if l["famille"] == "hors périmètre"]
    if hors:
        compte_hors = collections.Counter(l["variante"] for l in hors)
        with (RESULTATS / "hors_perimetre.csv").open("w", newline="", encoding="utf-8") as fichier:
            ecrivain = csv.writer(fichier)
            ecrivain.writerow(["gene_annote", "sequences"])
            ecrivain.writerows(compte_hors.most_common())
        print(f"\n{len(hors)} séquences écartées : la requête les ramène, "
              f"mais leur protéine n'appartient à aucune des deux familles")
        print("  " + ", ".join(f"{nom} ({n})" for nom, n in compte_hors.most_common(8)))

    print(f"\n{len(conflits)} protéotypes portent des étiquettes contradictoires "
          f"({sum(c['effectif_minoritaire'] for c in conflits)} enregistrements concernés)")
    for conflit in sorted(conflits, key=lambda c: -c["effectif_minoritaire"])[:5]:
        print(f"  {conflit['proteotype']} : {conflit['etiquette_retenue']} "
              f"x{conflit['effectif_retenu']} contre {conflit['etiquettes_minoritaires']}")


if __name__ == "__main__":
    main()
