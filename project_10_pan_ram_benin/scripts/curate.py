#!/usr/bin/env python3
"""Depouillement du PAN-RAM Benin 2019-2024 et controles de coherence interne.

Deux sections du plan portent des tableaux structures : la planification
operationnelle (section V), qui decline les interventions en activites
datees, budgetees et assorties d'un indicateur, et le cadre de
suivi-evaluation (section VII), qui porte un indicateur par intervention
strategique. Ce script les lit page a page selon le gabarit declare dans
gabarit.py, les ecrit en CSV, puis confronte le plan a lui-meme :

  - la somme des couts annuels d'une activite egale-t-elle son total ?
  - l'annee ou une activite est programmee est-elle celle ou elle est
    financee ?
  - la somme des activites d'un axe egale-t-elle le montant que la synthese
    budgetaire annonce pour cet axe ?
  - chaque intervention strategique porte-t-elle un indicateur ?
  - les indicateurs portent-ils une valeur de depart et une cible ?

Aucun resultat n'est code en dur : tout provient du PDF dont
data/sources.json porte l'empreinte SHA-256.

Usage :
    python3 -I scripts/curate.py
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pdfplumber  # noqa: E402

import gabarit as G  # noqa: E402
from lecture import lignes_de_page  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
PDF = RACINE / "data" / "source" / "pan-ram-benin-2019-2024.pdf"
DATA = RACINE / "data"


def normalise_entite(texte: str) -> str:
    """Recolle un sigle coupe par un retour a la ligne dans sa cellule.

    Les cellules "Entite responsable" sont etroites : "Direction de
    l'Elevage" y est rendu "Directio n de l'Elevag e". Les espaces internes
    sont retires puis reintroduits apres les separateurs, ce qui regroupe
    les variantes d'un meme sigle.
    """
    colle = re.sub(r"\s+", "", texte)
    colle = re.sub(r"[;,]", ", ", colle)
    colle = re.sub(r"\s+", " ", colle).strip().strip(",").strip()
    return G.ENTITES_RECOLLEES.get(colle, colle)


def montant(texte: str) -> int | None:
    """Convertit une cellule de cout en entier, en milliers de francs CFA.

    Les nombres sont parfois coupes par un retour a la ligne dans des
    cellules etroites ("1000 0" pour 10 000) ou ecrits avec une espace de
    milliers ("7 000") : les espaces internes sont retires.
    """
    net = texte.replace(" ", "").replace("\u00a0", "")
    return int(net) if net.isdigit() else None


# --------------------------------------------------------------------------
# Section V : planification operationnelle
# --------------------------------------------------------------------------

def est_activite(ligne: dict) -> bool:
    """Une ligne decrit une activite si elle porte un libelle et un budget."""
    return bool(ligne["libelle"]) and montant(ligne["total"]) is not None


def construit(ligne: dict, code: str, contexte: dict, page: int) -> dict:
    """Normalise une ligne du plan operationnel."""
    couts = {i: montant(ligne[f"cout{i}"]) for i in range(1, 6)}
    programmees = [i for i in range(1, 6)
                   if ligne[f"an{i}"].strip().lower() == "x"]
    financees = [i for i, v in couts.items() if v]
    total = montant(ligne["total"])
    somme = sum(v for v in couts.values() if v) or None
    famille, composite = G.classe_indicateur(ligne["indicateur"])
    sources = {m.strip().upper()
               for m in ligne["financement"].replace(",", " ").split()
               if m.strip()}
    segments = code.split(".") if code else contexte["action"].split(".")
    return {
        "code": code,
        "code_absent": not code,
        "axe": segments[0],
        "strategie": ".".join(segments[:2]),
        "intervention": ".".join(segments[:3]),
        "action": ".".join(segments[:4]),
        "page": page,
        "libelle": ligne["libelle"],
        "responsable": normalise_entite(ligne["responsable"]),
        "lieu": ligne["lieu"],
        "annees_programmees": programmees,
        "annees_financees": financees,
        "cout_par_annee": couts,
        "total_declare": total,
        "somme_annees": somme,
        "financement": sorted(sources),
        "indicateur": ligne["indicateur"],
        "famille_indicateur": famille,
        "indicateur_composite": composite,
    }


def depouille_operationnel(pdf) -> tuple[list[dict], dict]:
    """Extrait les activites budgetees de la section V."""
    activites: list[dict] = []
    pages_vues: list[int] = []
    contexte = {"intervention": "", "action": ""}

    for numero, page in enumerate(pdf.pages, start=1):
        lignes = lignes_de_page(page, G.GRILLE_OPERATIONNELLE,
                                G.COUVERTURE_OPERATIONNELLE)
        if not lignes:
            continue
        vue = False
        for ligne in lignes:
            brut = ligne["code"].strip()
            activite = G.RE_CODE_ACTIVITE.match(brut)
            if activite:
                contexte["action"] = ".".join(
                    activite.group(1).split(".")[:4])
                activites.append(construit(ligne, activite.group(1),
                                           contexte, numero))
                vue = True
                continue
            quatre = brut.rstrip(".").split(".")
            if len(quatre) == 4 and all(p.isdigit() for p in quatre):
                contexte["action"] = ".".join(quatre)
                continue
            if G.RE_CODE_INTERVENTION.match(brut):
                contexte["intervention"] = brut.rstrip(".")
                continue
            if not brut and contexte["action"] and est_activite(ligne):
                # Activite reelle, budgetee, mais laissee sans code par le
                # document : elle est rattachee a l'action en cours.
                activites.append(construit(ligne, "", contexte, numero))
                vue = True
        if vue:
            pages_vues.append(numero)

    etendue = {"page_premiere": min(pages_vues) if pages_vues else None,
               "page_derniere": max(pages_vues) if pages_vues else None,
               "pages": pages_vues}
    return activites, etendue


# --------------------------------------------------------------------------
# Section VII : cadre de suivi-evaluation
# --------------------------------------------------------------------------

def depouille_suivi(pdf) -> list[dict]:
    """Extrait les indicateurs du cadre de suivi-evaluation."""
    indicateurs: list[dict] = []
    for numero, page in enumerate(pdf.pages, start=1):
        for ligne in lignes_de_page(page, G.GRILLE_SUIVI, G.COUVERTURE_SUIVI):
            trouve = G.RE_CODE_INTERVENTION.match(ligne["code"].strip())
            if not trouve or not ligne["indicateur"]:
                continue
            code = trouve.group(1)
            famille, composite = G.classe_indicateur(ligne["indicateur"])
            indicateurs.append({
                "code": code,
                "axe": code.split(".")[0],
                "page": numero,
                "intervention": ligne["intervention"],
                "indicateur": ligne["indicateur"],
                "moyen": ligne["moyen"],
                "frequence": ligne["frequence"],
                "source": ligne["source"],
                "methode": ligne["methode"],
                "valeur": ligne["valeur"],
                "reference": ligne["reference"],
                "famille": famille,
                "composite": composite,
                "cible_exprimable": G.CIBLE_EXPRIMABLE[famille],
                "source_generique": G.source_generique(ligne["source"]),
                "valeur_renseignee": bool(ligne["valeur"].strip()),
                "reference_renseignee": bool(ligne["reference"].strip()),
            })
    return indicateurs


# --------------------------------------------------------------------------
# Controles
# --------------------------------------------------------------------------

def controles(activites: list[dict], suivi: list[dict], etendue: dict) -> dict:
    """Confronte le plan a lui-meme et retourne le releve des ecarts."""
    budget_axe: Counter[str] = Counter()
    budget_annee: Counter[int] = Counter()
    for a in activites:
        budget_axe[a["axe"]] += a["total_declare"] or 0
        for annee, valeur in a["cout_par_annee"].items():
            if valeur:
                budget_annee[annee] += valeur

    total_releve = sum(budget_axe.values())
    ecarts_axes = [
        {"axe": axe, "synthese": G.BUDGET_SYNTHESE[axe],
         "somme_activites": budget_axe.get(axe, 0),
         "ecart": budget_axe.get(axe, 0) - G.BUDGET_SYNTHESE[axe]}
        for axe in sorted(G.BUDGET_SYNTHESE)
    ]

    total_incoherent = [
        {"code": a["code"] or "(sans code)", "page": a["page"],
         "total_declare": a["total_declare"], "somme_annees": a["somme_annees"]}
        for a in activites
        if a["somme_annees"] is not None
        and a["total_declare"] != a["somme_annees"]
    ]
    desaccord = [
        {"code": a["code"] or "(sans code)", "page": a["page"],
         "programmees": a["annees_programmees"],
         "financees": a["annees_financees"]}
        for a in activites
        if a["annees_programmees"] and a["annees_financees"]
        and a["annees_programmees"] != a["annees_financees"]
    ]
    motifs: Counter[str] = Counter()
    for ecart in desaccord:
        prog, fin = ecart["programmees"], ecart["financees"]
        if len(fin) > len(prog):
            motifs["annees financees plus nombreuses que programmees"] += 1
        elif len(fin) < len(prog):
            motifs["annees financees moins nombreuses que programmees"] += 1
        elif all(b - a == 1 for a, b in zip(prog, fin)):
            motifs["financement decale d'un an"] += 1
        else:
            motifs["autre discordance"] += 1

    sans_calendrier = [a["code"] or "(sans code)" for a in activites
                       if not a["annees_programmees"]]
    sans_code = [{"page": a["page"], "action": a["action"],
                  "libelle": a["libelle"][:90]}
                 for a in activites if a["code_absent"]]

    occurrences = Counter(a["code"] for a in activites if a["code"])
    repetes = [{"code": code, "occurrences": n,
                "pages": [a["page"] for a in activites if a["code"] == code]}
               for code, n in sorted(occurrences.items()) if n > 1]

    financement = Counter()
    budget_par_source = Counter()
    for a in activites:
        cle = "+".join(a["financement"]) or "(non renseigne)"
        financement[cle] += 1
        budget_par_source[cle] += a["total_declare"] or 0

    responsables = Counter(a["responsable"] or "(non renseigne)"
                           for a in activites)

    familles_activites = Counter(a["famille_indicateur"] for a in activites)
    familles_suivi = Counter(s["famille"] for s in suivi)

    planifiees = sorted({a["intervention"] for a in activites})
    suivies = sorted({s["code"] for s in suivi})

    return {
        "pages_plan_operationnel": [etendue["page_premiere"],
                                    etendue["page_derniere"]],
        "activites": len(activites),
        "activites_sans_code": sans_code,
        "codes_repetes": repetes,
        "axes": len({a["axe"] for a in activites}),
        "strategies": len({a["strategie"] for a in activites}),
        "interventions_planifiees": len(planifiees),
        "actions": len({a["action"] for a in activites}),
        "budget_par_axe_activites": dict(sorted(budget_axe.items())),
        "budget_par_annee": dict(sorted(budget_annee.items())),
        "budget_total_activites": total_releve,
        "budget_total_synthese": G.BUDGET_SYNTHESE_TOTAL,
        "budget_total_resume_executif": G.BUDGET_RESUME_EXECUTIF,
        "ecart_synthese_resume": (G.BUDGET_SYNTHESE_TOTAL
                                  - G.BUDGET_RESUME_EXECUTIF),
        "ecart_activites_synthese": total_releve - G.BUDGET_SYNTHESE_TOTAL,
        "ecarts_par_axe": ecarts_axes,
        "activites_total_incoherent": total_incoherent,
        "activites_calendrier_hors_financement": desaccord,
        "motifs_discordance_calendrier": dict(motifs.most_common()),
        "activites_sans_calendrier": sans_calendrier,
        "activites_sans_budget": [a["code"] or "(sans code)"
                                  for a in activites
                                  if a["total_declare"] is None],
        "financement_par_combinaison": dict(financement.most_common()),
        "budget_par_combinaison": dict(budget_par_source.most_common()),
        "responsables": dict(responsables.most_common()),
        "familles_indicateurs_activites": dict(familles_activites.most_common()),
        "familles_indicateurs_suivi": dict(familles_suivi.most_common()),
        "indicateurs_suivi": len(suivi),
        "interventions_suivies": len(suivies),
        "interventions_sans_indicateur": sorted(set(planifiees) - set(suivies)),
        "indicateurs_avec_valeur": sum(1 for s in suivi
                                       if s["valeur_renseignee"]),
        "indicateurs_avec_reference": sum(1 for s in suivi
                                          if s["reference_renseignee"]),
        "indicateurs_source_generique": sum(1 for s in suivi
                                            if s["source_generique"]),
        "indicateurs_composites": sum(1 for s in suivi if s["composite"]),
    }


# --------------------------------------------------------------------------
# Ecriture
# --------------------------------------------------------------------------

COLONNES_ACTIVITES = [
    "code", "code_absent", "axe", "strategie", "intervention", "action",
    "page", "libelle", "responsable", "lieu", "annees_programmees",
    "annees_financees", "cout_an1", "cout_an2", "cout_an3", "cout_an4",
    "cout_an5", "total_declare", "somme_annees", "financement", "indicateur",
    "famille_indicateur", "indicateur_composite",
]

COLONNES_SUIVI = [
    "code", "axe", "page", "intervention", "indicateur", "moyen", "frequence",
    "source", "methode", "valeur", "reference", "famille", "composite",
    "cible_exprimable", "source_generique", "valeur_renseignee",
    "reference_renseignee",
]


def ecrit_activites(activites: list[dict]) -> None:
    chemin = DATA / "activites.csv"
    with chemin.open("w", newline="", encoding="utf-8") as flux:
        plume = csv.DictWriter(flux, fieldnames=COLONNES_ACTIVITES)
        plume.writeheader()
        for a in activites:
            ligne = {c: a.get(c, "") for c in COLONNES_ACTIVITES}
            ligne["annees_programmees"] = " ".join(
                str(i) for i in a["annees_programmees"])
            ligne["annees_financees"] = " ".join(
                str(i) for i in a["annees_financees"])
            for i in range(1, 6):
                ligne[f"cout_an{i}"] = a["cout_par_annee"][i] or ""
            ligne["financement"] = " ".join(a["financement"])
            ligne["somme_annees"] = a["somme_annees"] or ""
            plume.writerow(ligne)
    print(f"  ecrit : {chemin.relative_to(RACINE)} ({len(activites)} lignes)")


def ecrit_suivi(suivi: list[dict]) -> None:
    chemin = DATA / "indicateurs_suivi.csv"
    with chemin.open("w", newline="", encoding="utf-8") as flux:
        plume = csv.DictWriter(flux, fieldnames=COLONNES_SUIVI,
                               extrasaction="ignore")
        plume.writeheader()
        plume.writerows(suivi)
    print(f"  ecrit : {chemin.relative_to(RACINE)} ({len(suivi)} lignes)")


def main() -> int:
    if not PDF.exists():
        print("Document absent. Lancer d'abord scripts/fetch_data.py.",
              file=sys.stderr)
        return 1
    print(f"Lecture de {PDF.name}")
    with pdfplumber.open(PDF) as pdf:
        activites, etendue = depouille_operationnel(pdf)
        suivi = depouille_suivi(pdf)
    print(f"  activites budgetees  : {len(activites)}"
          f" (pages {etendue['page_premiere']} a {etendue['page_derniere']})")
    print(f"  indicateurs de suivi : {len(suivi)}")
    ecrit_activites(activites)
    ecrit_suivi(suivi)
    bilan = controles(activites, suivi, etendue)
    chemin = DATA / "controles.json"
    chemin.write_text(json.dumps(bilan, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"  ecrit : {chemin.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
