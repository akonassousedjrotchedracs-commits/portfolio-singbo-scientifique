#!/usr/bin/env python3
"""Établit, pays par pays, quelles molécules du panel sont réellement inscrites.

Chercher un nom de molécule dans le texte d'une liste nationale ne suffit pas.
Quatre pièges ont été rencontrés et sont traités ici — chacun fausserait le
résultat, et trois d'entre eux le fausseraient dans le sens de la thèse, ce qui
est la direction la plus dangereuse :

1. **Trois langues.** Les listes sont en français, en anglais ou en portugais :
   amoxicillin / amoxicilline / amoxicilina, vancomycin / vancomicina,
   amikacine / amicacina. Une racine anglaise cherchée dans un texte portugais
   échoue en silence, et la molécule est comptée absente. Texte et racines sont
   donc ramenés à une graphie commune.

2. **Mentions narratives.** La liste du Ghana contient un paragraphe de politique
   de bon usage qui énumère des antibiotiques de réserve en citant une liste
   internationale. Ces noms ne sont pas des inscriptions au formulaire.

3. **Annexes de matériel.** La liste de Côte d'Ivoire comporte une annexe de
   disques pour antibiogramme — du consommable de laboratoire, pas des
   médicaments. Ses lignes portent le nom d'une molécule sans forme ni dosage.

4. **Sections antituberculeuses.** L'amikacine et le linézolide figurent sur
   plusieurs listes au seul titre de la tuberculose multirésistante. Les compter
   comme disponibles contre les bactéries résistantes serait faux.

La parade aux pièges 2 et 3 est la même : une inscription au formulaire porte
une forme galénique **et** un dosage sur sa ligne. Le travail se fait donc ligne
par ligne, en conservant la mise en page du document.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import MOLECULES

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
RESULTATS = RACINE / "results"

SEUIL_TEXTE = 5000       # en deçà, le PDF est une image : on l'océrise
VOISINAGE_TB = 3         # lignes examinées de part et d'autre pour le contexte
FENETRE_ENTREE = 2       # une entrée peut déborder sur les lignes voisines

EQUIVALENCES = [("ph", "f"), ("th", "t"), ("y", "i"), ("k", "c"),
                ("ll", "l"), ("mm", "m"), ("nn", "n"), ("ss", "s"),
                ("ff", "f"), ("tt", "t"), ("pp", "p"), ("rr", "r"),
                ("cc", "c"), ("ae", "e"), ("oe", "e")]

FORMES = [r"injection", r"injectable", r"inj\b", r"perfusion", r"infusion",
          r"comprimes?\b", r"comprimidos?\b", r"tablets?\b", r"caps(ule|ula)s?\b",
          r"gelules?\b", r"powder", r"poudre", r"vial", r"flacons?\b",
          r"frascos?\b", r"ampoules?\b", r"ampolas?\b", r"suspensa?o",
          r"suspension", r"sirop", r"sirup", r"sirop", r"xarope", r"solution",
          r"solucao", r"sachets?\b", r"granules?\b", r"ovules?\b",
          r"suppositoires?\b", r"supositorios?\b", r"collire", r"pomade",
          r"creme", r"parenterale?\b", r"orale?\b", r"intraveineuse",
          r"gouttes?\b", r"drops?\b"]
FORMES = [re.sub(r"[yk]", lambda m: {"y": "i", "k": "c"}[m.group()], f) for f in FORMES]
RE_FORME = re.compile("|".join(FORMES))
RE_DOSAGE = re.compile(r"\d[\d\s.,]*\s*(mg|g|ui|iu|mui|ml|mcg|ug|%)\b")

# Reconnaissance d'une entrée antituberculeuse. Le critère ne peut pas être le
# simple voisinage du mot « tuberculose » : au Cabo Verde, une note de bas de
# page sur la gentamicine le contient, et en Côte d'Ivoire le bloc des
# antituberculeux jouxte celui des antibiotiques de réserve. Deux inscriptions
# parfaitement valides s'en trouvaient écartées.
#
# Le signal retenu est donc la présence d'un **voisinage d'antituberculeux
# spécifiques** : une molécule listée au milieu de la bédaquiline, de la
# delamanide et de l'acide para-aminosalicylique appartient à un schéma
# antituberculeux. Le mot « tuberculose » ne compte que s'il figure sur la
# ligne même de la molécule.
TB_MEDICAMENTS = ["bedaquilin", "pretomanid", "delamanid", "aminosalicil",
                  "isoniazid", "rifampicin", "rifampin", "pirazinamid",
                  "etambutol", "etionamid", "protionamid", "cicloserin",
                  "terizidon", "capreomicin", "clofazimin", "rifapentine"]
TB_MOTS_LIGNE = ["tuberculos", "antituberculeu", "anti-tuberculo", "mdr-tb", "tb-mdr"]
TB_MINIMUM = 2           # antituberculeux distincts exigés dans la fenêtre

PERIMETRE = {
    "Mali": ("liste des centres de santé de référence (CSRef), niveau district — "
             "périmètre plus étroit qu'une liste nationale hospitalière"),
}


# --- Normalisation -------------------------------------------------------

def normalise(texte: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texte)
                   if unicodedata.category(c) != "Mn").lower()


def translitere(texte: str) -> str:
    """Graphie commune au français, à l'anglais et au portugais."""
    sortie = normalise(texte)
    for avant, apres in EQUIVALENCES:
        sortie = sortie.replace(avant, apres)
    return re.sub(r"[ \t\u00a0]+", " ", sortie)


TEMOINS = [translitere(t) for t in
           ["amoxicillin", "gentamicin", "metronidazol", "ciprofloxacin"]]


# --- Lecture des documents ----------------------------------------------

def ocerise(chemin: Path) -> str:
    morceaux = []
    with tempfile.TemporaryDirectory() as dossier:
        subprocess.run(["pdftoppm", "-r", "300", "-gray", "-png",
                        str(chemin), f"{dossier}/p"], check=True, capture_output=True)
        for image in sorted(Path(dossier).glob("p-*.png")):
            page = subprocess.run(["tesseract", str(image), "-", "-l", "fra+eng",
                                   "--psm", "6"], capture_output=True, text=True)
            morceaux.append(page.stdout)
    return "\n".join(morceaux)


def lignes_du_document(chemin: Path) -> tuple[list[str], str]:
    """Renvoie (lignes translittérées, origine) ; origine vaut 'texte' ou 'ocr'."""
    sortie = subprocess.run(["pdftotext", "-layout", str(chemin), "-"],
                            capture_output=True, text=True)
    if sortie.returncode == 0 and len(sortie.stdout) >= SEUIL_TEXTE:
        brut, origine = sortie.stdout, "texte"
    else:
        cache = DATA / "ocr" / (chemin.stem + ".txt")
        if not (cache.exists() and cache.stat().st_size > 0):
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(ocerise(chemin), encoding="utf-8")
        brut, origine = cache.read_text(encoding="utf-8", errors="replace"), "ocr"
    brut = brut.replace("-\n", "").replace("\u00ad", "")
    return [translitere(l) for l in brut.split("\n")], origine


# --- Détection -----------------------------------------------------------

def est_une_inscription(lignes: list[str], i: int) -> bool:
    """Une entrée de formulaire porte une forme galénique et un dosage.

    La mise en page sur plusieurs colonnes coupe parfois une entrée en deux :
    le nom de la molécule se retrouve seul sur sa ligne et le dosage sur la
    suivante. La fenêtre couvre donc les lignes voisines. Elle reste assez
    étroite pour exclure les paragraphes narratifs et les annexes de matériel,
    où ni forme ni dosage n'apparaissent alentour.
    """
    debut, fin = max(0, i - FENETRE_ENTREE), min(len(lignes), i + FENETRE_ENTREE + 1)
    fenetre = " ".join(lignes[debut:fin])
    return bool(RE_FORME.search(fenetre)) and bool(RE_DOSAGE.search(fenetre))


def voisinage_tuberculeux(lignes: list[str], i: int) -> bool:
    if any(translitere(m) in lignes[i] for m in TB_MOTS_LIGNE):
        return True
    debut, fin = max(0, i - VOISINAGE_TB), min(len(lignes), i + VOISINAGE_TB + 1)
    fenetre = " ".join(lignes[debut:fin])
    voisins = {m for m in TB_MEDICAMENTS if translitere(m) in fenetre}
    return len(voisins) >= TB_MINIMUM


def inscriptions(lignes: list[str], termes: list[str],
                 exige: list[str] | None = None) -> list[dict]:
    trouvees = []
    for i, ligne in enumerate(lignes):
        for terme in termes:
            if terme not in ligne:
                continue
            if exige:
                debut = max(0, i - FENETRE_ENTREE)
                fin = min(len(lignes), i + FENETRE_ENTREE + 1)
                fenetre = " ".join(lignes[debut:fin])
                if not all(any(v in fenetre for v in attendu.split("|"))
                           for attendu in exige):
                    continue
            trouvees.append({
                "ligne": i,
                "terme": terme,
                "inscription": est_une_inscription(lignes, i),
                "tuberculose": voisinage_tuberculeux(lignes, i),
                "texte": re.sub(r"\s+", " ", ligne).strip()[:170],
            })
            break
    return trouvees


def depouille_listes(sources: dict) -> tuple[list[dict], list[dict]]:
    detail, presence = [], []
    for fiche in sources["listes_nationales"]:
        lignes, origine = lignes_du_document(DATA / "lnme" / fiche["fichier"])
        plat = " ".join(lignes)
        temoins = sum(1 for t in TEMOINS if t in plat)
        exploitable = origine == "texte" or temoins >= 3

        for molecule, carte in MOLECULES.items():
            termes = [translitere(t) for t in [carte["racine"]] + carte["marques"]]
            exige = [translitere(e) for e in carte.get("exige", [])]
            trouvees = inscriptions(lignes, termes, exige)
            valides = [o for o in trouvees
                       if o["inscription"] and not o["tuberculose"]]
            tb_seul = [o for o in trouvees if o["inscription"] and o["tuberculose"]]
            exemple = (valides or tb_seul or trouvees or [{"texte": ""}])[0]["texte"]
            detail.append({
                "pays": fiche["pays"],
                "annee_liste": fiche["annee_liste"],
                "origine_texte": origine,
                "molecule": molecule,
                "mentions": len(trouvees),
                "inscriptions_valides": len(valides),
                "inscriptions_tuberculose": len(tb_seul),
                "ligne_exemple": exemple,
            })
            presence.append({
                "pays": fiche["pays"],
                "annee_liste": fiche["annee_liste"],
                "origine_texte": origine,
                "temoins_retrouves": temoins,
                "exploitable": int(exploitable),
                "perimetre_restreint": int(fiche["pays"] in PERIMETRE),
                "molecule": molecule,
                "inscrite": int(bool(valides)),
                "tuberculose_seulement": int(bool(tb_seul) and not valides),
                "mention_sans_inscription": int(bool(trouvees) and not valides
                                                and not tb_seul),
            })

        n = sum(1 for p in presence if p["pays"] == fiche["pays"] and p["inscrite"])
        drapeaux = []
        if origine == "ocr":
            drapeaux.append(f"océrisé, {temoins}/4 témoins")
        if fiche["pays"] in PERIMETRE:
            drapeaux.append("périmètre restreint")
        if not exploitable:
            drapeaux.append("NON EXPLOITABLE")
        print(f"  {fiche['pays']:<15} {fiche['annee_liste']}   {n:>2}/{len(MOLECULES)}"
              + (f"   [{' ; '.join(drapeaux)}]" if drapeaux else ""))
    return detail, presence


# --- Registre nigérian ---------------------------------------------------

# Voies d'administration systémiques. Sans ce filtre, la polymyxine B compte
# dix produits au Nigeria — qui sont tous des collyres et des pommades associant
# néomycine et corticoïde, sans rapport avec un traitement par voie générale.
# Préfixes de classification ATC des anti-infectieux : antibactériens
# systémiques (J01), antimycobactériens (J04), anti-infectieux intestinaux
# (A07AA), nitro-imidazolés antiparasitaires (P01AB, dont le métronidazole).
ATC_ANTI_INFECTIEUX = ("J01", "J04", "A07AA", "P01AB")

VOIES_SYSTEMIQUES = ("oral", "intravenous", "intramuscular", "subcutaneous",
                     "parenteral", "infusion")


def voie_systemique(produit: dict) -> bool:
    voie = translitere(((produit.get("route") or {}).get("name") or ""))
    return any(v in voie for v in VOIES_SYSTEMIQUES)


def composants_presents(produit: dict, exige: list[str]) -> bool:
    """Pour une association, tous les composants doivent figurer au produit."""
    blob = translitere(json.dumps(produit, ensure_ascii=False))
    return all(any(translitere(v) in blob for v in attendu.split("|"))
               for attendu in exige)


def depouille_registre() -> list[dict]:
    brut = json.loads((DATA / "nafdac_brut.json").read_text(encoding="utf-8"))
    lignes = []
    for molecule, carte in MOLECULES.items():
        exige = carte.get("exige", [])
        produits: dict[str, dict] = {}
        for terme in [carte["racine"]] + carte["marques"]:
            for produit in brut.get(terme, {}).get("produits", []):
                if (produit.get("product_category") or {}).get("name") != "Drugs":
                    continue
                if translitere(terme) not in translitere(
                        json.dumps(produit, ensure_ascii=False)):
                    continue
                if not voie_systemique(produit):
                    continue
                if exige and not composants_presents(produit, exige):
                    continue
                produits[produit.get("NAFDAC") or produit.get("product_name")] = produit
        actifs = [p for p in produits.values() if p.get("status") == "Active"]
        exemple = ""
        if produits:
            exemple = ((next(iter(produits.values())).get("ingredient") or {})
                       .get("ingredient_name") or "")
        # Contrôle de cohérence : le registre porte un code de classification
        # ATC sur la plupart de ses fiches, mais son moteur de recherche
        # n'interroge que le nom du produit — on ne peut donc pas énumérer une
        # classe. Le code sert ici de vérification a posteriori : un produit
        # retenu pour un antibiotique doit porter un code d'anti-infectieux.
        codes = Counter((p.get("atc") or "").strip().replace(" ", "")
                        for p in produits.values() if (p.get("atc") or "").strip())
        conformes = sum(n for code, n in codes.items()
                        if code.startswith(ATC_ANTI_INFECTIEUX))
        lignes.append({
            "molecule": molecule,
            "produits_autorises": len(produits),
            "produits_actifs": len(actifs),
            "atc_anti_infectieux": conformes,
            "atc_codes": " ".join(code for code, _ in codes.most_common(3)),
            "ingredient_exemple": exemple[:80],
        })
    return lignes


def main() -> None:
    RESULTATS.mkdir(parents=True, exist_ok=True)
    sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))

    print("1. Listes nationales (molécules du panel inscrites au formulaire)")
    detail, presence = depouille_listes(sources)

    print("\n2. Registre nigérian des autorisations de mise sur le marché")
    registre = depouille_registre()
    print(f"  {sum(1 for l in registre if l['produits_autorises'])}/{len(registre)}"
          " molécules du panel ont au moins un produit autorisé")

    def ecrire(chemin: Path, lignes: list[dict]) -> None:
        with chemin.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0]))
            w.writeheader()
            w.writerows(lignes)
        print(f"  écrit : {chemin.relative_to(RACINE)} ({len(lignes)} lignes)")

    print("\n3. Fichiers produits")
    ecrire(DATA / "lnme_occurrences.csv", detail)
    ecrire(DATA / "presence_lnme.csv", presence)
    ecrire(DATA / "registre_nigeria.csv", registre)


if __name__ == "__main__":
    main()
