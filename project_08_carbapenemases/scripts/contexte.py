#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Support genetique des genes blaNDM et blaOXA-48-like : plasmide ou chromosome.

Les enregistrements du jeu principal sont des depots de gene isole, longs de
huit cents paires de bases : ils ne disent rien du replicon qui porte le gene.
Ce script interroge, pour chaque allele observe dans le jeu principal, les
enregistrements longs (au moins cinq kilobases) qui le portent, et lit dans le
resume NCBI la nature du replicon, sa topologie, le nom du plasmide et la
provenance.

Ecrit  data/contexte_long.csv  et  data/contexte_long.json.

    python3 -I scripts/contexte.py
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
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
AGENT = "portfolio-carbapenemases/1.0 (usage academique)"
LONGUEUR = "5000:1000000[SLEN]"
FAMILLES = ("NDM", "OXA-48-like")
CONSTRUCTIONS = ("cloning vector", "synthetic construct",
                 "expression vector", "uncultured")
PAR_REQUETE = 20
PAUSE = 0.4


def appel(url, essais=5):
    for tentative in range(essais):
        try:
            requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(requete, timeout=120) as reponse:
                return reponse.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError) as souci:
            if tentative == essais - 1:
                raise
            time.sleep(2 ** tentative)
            print(f"    reprise ({souci})", file=sys.stderr)
    return ""


def alleles_observes():
    """Alleles annotes dans le jeu principal, par famille."""
    source = DATA / "sequences_curees.csv"
    par_famille = {}
    for ligne in csv.DictReader(source.open(encoding="utf-8")):
        variante = ligne["variante"]
        if ligne["famille"] not in FAMILLES:
            continue
        if variante and variante != "non annotée":
            par_famille.setdefault(ligne["famille"], set()).add(variante)
    return {f: sorted(v) for f, v in par_famille.items()}


def identifiants_longs(alleles):
    """Identifiants des enregistrements longs portant l'un de ces alleles."""
    vus = []
    for debut in range(0, len(alleles), PAR_REQUETE):
        tranche = alleles[debut:debut + PAR_REQUETE]
        clause = " OR ".join(f"bla{a}[Gene Name]" for a in tranche)
        terme = f"({clause}) AND {LONGUEUR}"
        url = EUTILS + "esearch.fcgi?" + urllib.parse.urlencode(
            {"db": "nuccore", "term": terme, "retmode": "json",
             "retmax": "2000"})
        resultat = json.loads(appel(url))["esearchresult"]
        vus.extend(resultat.get("idlist", []))
        print(f"    {len(tranche)} alleles -> {resultat.get('count')} "
              f"enregistrements")
        time.sleep(PAUSE)
    return sorted(set(vus))


def qualificatifs(resume):
    """Decompose les champs subtype et subname du resume NCBI."""
    cles = (resume.get("subtype") or "").split("|")
    valeurs = (resume.get("subname") or "").split("|")
    return dict(zip(cles, valeurs))


def resumes(identifiants, famille):
    lignes = []
    ecartes = []
    for debut in range(0, len(identifiants), 200):
        tranche = identifiants[debut:debut + 200]
        url = EUTILS + "esummary.fcgi?" + urllib.parse.urlencode(
            {"db": "nuccore", "id": ",".join(tranche), "retmode": "json"})
        bloc = json.loads(appel(url))["result"]
        for uid in bloc.get("uids", []):
            resume = bloc[uid]
            q = qualificatifs(resume)
            titre = resume.get("title", "")
            genome = (resume.get("genome") or "").lower()
            if genome == "plasmid" or q.get("plasmid") or re.search(
                    r"\bplasmid\b", titre, re.I):
                support = "plasmide"
            elif genome == "chromosome" or re.search(
                    r"\bchromosome\b|complete genome", titre, re.I):
                support = "chromosome"
            else:
                support = "contig non attribue"
            organisme = resume.get("organism", "")
            if any(c in organisme.lower() for c in CONSTRUCTIONS):
                ecartes.append(organisme)
                continue
            lignes.append({
                "accession": resume.get("accessionversion", ""),
                "famille": famille,
                "support": support,
                "genome_ncbi": resume.get("genome", ""),
                "topologie": resume.get("topology", ""),
                "completude": resume.get("completeness", ""),
                "longueur_nt": resume.get("slen", ""),
                "plasmide_nomme": q.get("plasmid", ""),
                "organisme": resume.get("organism", ""),
                "souche": q.get("strain", ""),
                "hote": q.get("host", ""),
                "prelevement": q.get("isolation_source", ""),
                "pays": q.get("country", "") or q.get("geo_loc_name", ""),
                "date_prelevement": q.get("collection_date", ""),
                "biosample": resume.get("biosample", ""),
                "titre": titre,
            })
        print(f"    resumes : {len(lignes)} cumules"
              + (f", {len(ecartes)} constructions ecartees" if ecartes else ""))
        time.sleep(PAUSE)
    return lignes


def main():
    alleles = alleles_observes()
    toutes = []
    for famille, liste in alleles.items():
        print(f"\n{famille} : {len(liste)} alleles observes dans le jeu "
              f"principal")
        identifiants = identifiants_longs(liste)
        print(f"  {len(identifiants)} enregistrements longs distincts")
        toutes.extend(resumes(identifiants, famille))

    # Un enregistrement peut porter les deux familles : on le garde une fois
    # par famille, mais on le signale.
    compte = Counter(l["accession"] for l in toutes)
    for ligne in toutes:
        ligne["porte_les_deux_familles"] = (
            "oui" if compte[ligne["accession"]] > 1 else "non")

    champs = ["accession", "famille", "support", "genome_ncbi", "topologie",
              "completude", "longueur_nt", "plasmide_nomme", "organisme",
              "souche", "hote", "prelevement", "pays", "date_prelevement",
              "biosample", "porte_les_deux_familles", "titre"]
    cible = DATA / "contexte_long.csv"
    with cible.open("w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=champs,
                                  extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(sorted(toutes, key=lambda l: (l["famille"],
                                                         l["accession"])))

    recapitulatif = {"familles": {}}
    for famille in sorted({l["famille"] for l in toutes}):
        bloc = [l for l in toutes if l["famille"] == famille]
        supports = Counter(l["support"] for l in bloc)
        attribues = supports["plasmide"] + supports["chromosome"]
        recapitulatif["familles"][famille] = {
            "enregistrements_longs": len(bloc),
            "support": dict(supports),
            "part_plasmide_parmi_attribues_pct": (
                round(100 * supports["plasmide"] / attribues, 1)
                if attribues else None),
            "plasmides_nommes_distincts": len({
                l["plasmide_nomme"] for l in bloc if l["plasmide_nomme"]}),
            "especes_distinctes": len({l["organisme"].split(" plasmid")[0]
                                       for l in bloc if l["organisme"]}),
            "especes_les_plus_frequentes": Counter(
                " ".join(l["organisme"].split()[:2])
                for l in bloc if l["organisme"]).most_common(6),
            "pays_distincts": len({l["pays"].split(":")[0].strip()
                                   for l in bloc if l["pays"]}),
            "sans_pays": sum(1 for l in bloc if not l["pays"]),
            "mediane_longueur_nt": sorted(
                int(l["longueur_nt"]) for l in bloc if l["longueur_nt"]
            )[len(bloc) // 2] if bloc else None,
        }
    recapitulatif["enregistrements_portant_les_deux_familles"] = sum(
        1 for a, n in compte.items() if n > 1)
    (DATA / "contexte_long.json").write_text(
        json.dumps(recapitulatif, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"\necrit : {cible}")
    print(json.dumps(recapitulatif, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
