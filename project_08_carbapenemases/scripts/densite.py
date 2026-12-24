#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mesure l'inegalite de depot : sequences deposees par habitant et par region.

Dire d'un echantillon qu'il est « de commodite » ne dit pas de combien il
penche. Ce script rapporte le nombre de sequences deposees a la population de
chaque region de l'OMS, en prenant la composition des regions aupres de
l'Observatoire mondial de la sante et la population aupres de la Banque
mondiale.

Ecrit  data/population_regions.csv  et  results/densite_depots.json.

    python3 -I scripts/densite.py
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
RESULTATS = RACINE / "results"
AGENT = "portfolio-carbapenemases/1.0 (usage academique)"
OMS = "https://ghoapi.azureedge.net/api/DIMENSION/COUNTRY/DimensionValues"
BANQUE = "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL"
ANNEES = "2020:2025"

NOMS_REGIONS = {
    "AFR": "Afrique", "AMR": "Amériques", "EMR": "Méditerranée orientale",
    "EUR": "Europe", "SEAR": "Asie du Sud-Est", "WPR": "Pacifique occidental",
}


def appel(url, essais=4):
    for tentative in range(essais):
        try:
            requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(requete, timeout=120) as reponse:
                return reponse.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError) as souci:
            if tentative == essais - 1:
                raise
            print(f"  reprise ({souci})", file=sys.stderr)
            time.sleep(2 ** tentative)
    return ""


def regions_oms():
    """Code ISO3 -> region de l'OMS, tel que l'OMS le publie."""
    valeurs = json.loads(appel(OMS))["value"]
    return {v["Code"]: v["ParentCode"] for v in valeurs
            if v.get("ParentCode") in NOMS_REGIONS}


def populations():
    """Code ISO3 -> (population, annee), derniere annee disponible."""
    retenu = {}
    page = 1
    while True:
        url = BANQUE + "?" + urllib.parse.urlencode(
            {"format": "json", "date": ANNEES, "per_page": "1000",
             "page": str(page)})
        contenu = json.loads(appel(url))
        if len(contenu) < 2 or not contenu[1]:
            break
        for entree in contenu[1]:
            code = entree.get("countryiso3code")
            valeur = entree.get("value")
            annee = entree.get("date")
            if not code or valeur is None:
                continue
            if code not in retenu or annee > retenu[code][1]:
                retenu[code] = (int(valeur), annee)
        if page >= contenu[0]["pages"]:
            break
        page += 1
        time.sleep(0.2)
    return retenu


def main():
    print("composition des régions : Observatoire mondial de la santé")
    appartenance = regions_oms()
    print(f"  {len(appartenance)} territoires rattachés à une région")

    print("populations : Banque mondiale, indicateur SP.POP.TOTL")
    habitants = populations()
    print(f"  {len(habitants)} territoires renseignés")

    par_region = {code: {"population": 0, "territoires": 0,
                         "territoires_sans_population": []}
                  for code in NOMS_REGIONS}
    for code_iso, region in appartenance.items():
        bloc = par_region[region]
        if code_iso in habitants:
            bloc["population"] += habitants[code_iso][0]
            bloc["territoires"] += 1
        else:
            bloc["territoires_sans_population"].append(code_iso)

    curees = [l for l in csv.DictReader(
        (DATA / "sequences_curees.csv").open(encoding="utf-8"))
        if l["famille"] in ("NDM", "OXA-48-like")]
    contexte = {l["accession"]: l for l in csv.DictReader(
        (DATA / "contexte_genetique.csv").open(encoding="utf-8"))}
    sequences = Counter(l["region_oms"] for l in curees)
    lots = {}
    for ligne in curees:
        lot = contexte.get(ligne["accession"], {}).get("lot_de_soumission", "")
        if lot:
            lots.setdefault(ligne["region_oms"], set()).add(lot)

    tableau = []
    for code, nom in NOMS_REGIONS.items():
        bloc = par_region[code]
        n = sequences.get(nom, 0)
        population = bloc["population"]
        tableau.append({
            "region": nom,
            "code": code,
            "territoires": bloc["territoires"],
            "population": population,
            "sequences": n,
            "lots_de_soumission": len(lots.get(nom, ())),
            "sequences_par_100M_habitants": round(
                1e8 * n / population, 2) if population else None,
            "lots_par_100M_habitants": round(
                1e8 * len(lots.get(nom, ())) / population, 2)
            if population else None,
        })
    tableau.sort(key=lambda l: -(l["sequences_par_100M_habitants"] or 0))

    with (DATA / "population_regions.csv").open(
            "w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=list(tableau[0]))
        ecrivain.writeheader()
        ecrivain.writerows(tableau)

    densites = [l for l in tableau if l["sequences_par_100M_habitants"]]
    haute = densites[0]
    basse = densites[-1]
    recapitulatif = {
        "sources": {
            "composition_des_regions": "OMS, Global Health Observatory, "
                                       "dimension COUNTRY",
            "population": "Banque mondiale, SP.POP.TOTL, dernière année "
                          f"disponible dans {ANNEES.replace(':', '-')}",
        },
        "population_couverte": sum(l["population"] for l in tableau),
        "regions": tableau,
        "sequences_sans_region": sequences.get("non renseigné", 0),
        "ecart_extremes": {
            "region_la_plus_dense": haute["region"],
            "densite_haute": haute["sequences_par_100M_habitants"],
            "region_la_moins_dense": basse["region"],
            "densite_basse": basse["sequences_par_100M_habitants"],
            "rapport": round(haute["sequences_par_100M_habitants"]
                             / basse["sequences_par_100M_habitants"], 1)
            if basse["sequences_par_100M_habitants"] else None,
        },
    }
    (RESULTATS / "densite_depots.json").write_text(
        json.dumps(recapitulatif, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print()
    for l in tableau:
        print(f"  {l['region']:<24} {l['population'] / 1e6:8.1f} M hab  "
              f"{l['sequences']:4d} séquences  "
              f"{l['sequences_par_100M_habitants']:7.2f} / 100 M")
    print(f"\nrapport extrême : {recapitulatif['ecart_extremes']['rapport']}")


if __name__ == "__main__":
    main()
