#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Contexte genetique et provenance des depots : leve deux limites du travail.

Les enregistrements deja collectes ne retenaient ni le support du gene
(plasmide ou chromosome), ni l'identifiant de l'etude qui les a deposes. Ce
script les retourne chercher sur NCBI, puis interroge les BioSample pour
retrouver les pays absents des enregistrements nucleotidiques.

Ecrit  data/contexte_genetique.csv  et  data/provenance_biosample.csv.

    python3 -I scripts/enrichir.py
"""
import csv
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
AGENT = "portfolio-carbapenemases/1.0 (usage academique)"
LOT = 150
PAUSE = 0.5


def appel(url, donnees=None, essais=5):
    """Appel HTTP avec reprise : NCBI limite le debit."""
    for tentative in range(essais):
        try:
            requete = urllib.request.Request(
                url, data=donnees, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(requete, timeout=120) as reponse:
                return reponse.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError) as souci:
            if tentative == essais - 1:
                raise
            attente = 2 ** tentative
            print(f"    reprise dans {attente} s ({souci})", file=sys.stderr)
            time.sleep(attente)
    return ""


def champ(motif, texte, defaut=""):
    trouve = re.search(motif, texte, re.S | re.M)
    return re.sub(r"\s+", " ", trouve.group(1)).strip() if trouve else defaut


def lire_contexte(bloc):
    """Extrait d'un enregistrement GenBank le support du gene et sa provenance."""
    accession = champ(r"^VERSION\s+(\S+)", bloc)
    if not accession:
        return None

    locus = champ(r"^LOCUS\s+(.*)$", bloc)
    definition = champ(r"^DEFINITION\s+(.*?)\n(?:ACCESSION|VERSION)", bloc)
    plasmide = champ(r'/plasmid="([^"]*)"', bloc)
    mol_type = champ(r'/mol_type="([^"]+)"', bloc)

    # Un enregistrement est porte par un plasmide si le qualificatif /plasmid
    # existe, ou si la definition ou le LOCUS le nomme.
    marque_definition = bool(re.search(r"\bplasmid\b", definition, re.I))
    marque_locus = "circular" in locus.lower()
    if plasmide or marque_definition:
        support = "plasmide"
    elif re.search(r"\bchromosom", definition, re.I):
        support = "chromosome"
    elif re.search(r"complete genome", definition, re.I):
        support = "chromosome"
    else:
        support = "non precise"

    return {
        "accession": accession,
        "support": support,
        "plasmide_nomme": plasmide,
        "indice_definition": "oui" if marque_definition else "non",
        "indice_qualificatif": "oui" if plasmide else "non",
        "topologie": "circulaire" if marque_locus else "lineaire ou non precisee",
        "mol_type": mol_type,
        "bioproject": champ(r"^DBLINK\s+BioProject:\s*(\S+)", bloc),
        "biosample": champ(r"BioSample:\s*(SAM\S+)", bloc),
        "souche": champ(r'/strain="([^"]+)"', bloc),
        "hote": champ(r'/host="([^"]+)"', bloc),
        "prelevement": champ(r'/isolation_source="([^"]+)"', bloc),
        "organisme": champ(r'/organism="([^"]+)"', bloc),
        "pays_nuccore": champ(r'/(?:geo_loc_name|country)="([^"]+)"', bloc),
        "reference_titre": champ(r"^\s{2}TITLE\s+(.*?)\n\s{2}JOURNAL", bloc),
        **soumission(bloc),
    }


def soumission(bloc):
    """Identifie le lot de soumission : qui a depose, quand et d'ou.

    Les enregistrements ne portent pas d'identifiant d'etude. Le bloc
    REFERENCE dont le JOURNAL commence par « Submitted » en tient lieu : les
    enregistrements deposes ensemble par la meme equipe, le meme jour, depuis
    la meme adresse, partagent ce bloc mot pour mot.
    """
    for reference in re.split(r"\nREFERENCE", bloc)[1:]:
        journal = champ(r"^\s{2}JOURNAL\s+(.*?)(?=\n\s{0,2}\S|\Z)",
                        reference)
        if not journal.startswith("Submitted"):
            continue
        auteurs = champ(r"^\s{2}AUTHORS\s+(.*?)(?=\n\s{2}(?:TITLE|JOURNAL))",
                        reference)
        empreinte = hashlib.sha1(
            (auteurs + "|" + journal).encode("utf-8")).hexdigest()[:12]
        return {"soumission_auteurs": auteurs,
                "soumission_journal": journal,
                "lot_de_soumission": empreinte}
    return {"soumission_auteurs": "", "soumission_journal": "",
            "lot_de_soumission": ""}


def contexte_des_accessions(accessions):
    """Retourne les enregistrements GenBank, lus par lots."""
    lignes = []
    for debut in range(0, len(accessions), LOT):
        tranche = accessions[debut:debut + LOT]
        url = EUTILS + "efetch.fcgi?" + urllib.parse.urlencode(
            {"db": "nuccore", "rettype": "gb", "retmode": "text",
             "id": ",".join(tranche)})
        texte = appel(url)
        blocs = [b for b in texte.split("\n//\n") if b.strip()]
        for bloc in blocs:
            ligne = lire_contexte(bloc)
            if ligne:
                lignes.append(ligne)
        print(f"  lot {debut // LOT + 1} : {len(tranche)} demandes, "
              f"{len(blocs)} enregistrements, {len(lignes)} cumules")
        time.sleep(PAUSE)
    return lignes


def geographie_des_biosample(identifiants):
    """Interroge les BioSample pour retrouver un pays absent du nuccore."""
    trouve = {}
    for debut in range(0, len(identifiants), 100):
        tranche = identifiants[debut:debut + 100]
        url = EUTILS + "efetch.fcgi?" + urllib.parse.urlencode(
            {"db": "biosample", "rettype": "full", "retmode": "xml",
             "id": ",".join(tranche)})
        texte = appel(url)
        for bloc in re.split(r"</BioSample>", texte):
            accession = champ(r'<BioSample[^>]*accession="(SAM\w+)"', bloc)
            if not accession:
                continue
            lieu = (champ(r'attribute_name="geo_loc_name"[^>]*>([^<]+)<', bloc)
                    or champ(r'harmonized_name="geo_loc_name"[^>]*>([^<]+)<', bloc)
                    or champ(r'attribute_name="country"[^>]*>([^<]+)<', bloc))
            if lieu and lieu.lower() not in ("missing", "not applicable",
                                             "not collected", "unknown",
                                             "not provided"):
                trouve[accession] = lieu
        print(f"  BioSample : {len(trouve)} pays retrouves sur "
              f"{min(debut + 100, len(identifiants))} interroges")
        time.sleep(PAUSE)
    return trouve


def main():
    source = DATA / "sequences_curees.csv"
    if not source.exists():
        sys.exit("Lancer d'abord scripts/curate.py")
    curees = list(csv.DictReader(source.open(encoding="utf-8")))
    accessions = sorted({l["accession"] for l in curees})
    print(f"{len(accessions)} enregistrements a enrichir")

    lignes = contexte_des_accessions(accessions)
    par_accession = {l["accession"]: l for l in lignes}
    manquants = [a for a in accessions if a not in par_accession]
    if manquants:
        print(f"  {len(manquants)} enregistrements non revenus : "
              f"{', '.join(manquants[:5])}")

    # Pays manquant dans le nuccore : le BioSample le porte parfois.
    sans_pays = [l for l in lignes
                 if not l["pays_nuccore"] and l["biosample"]]
    print(f"\n{len(sans_pays)} enregistrements sans pays portent un BioSample")
    recuperes = geographie_des_biosample(
        sorted({l["biosample"] for l in sans_pays})) if sans_pays else {}
    for ligne in lignes:
        ligne["pays_biosample"] = recuperes.get(ligne["biosample"], "")
        ligne["pays_retenu"] = ligne["pays_nuccore"] or ligne["pays_biosample"]
        ligne["origine_du_pays"] = (
            "nuccore" if ligne["pays_nuccore"]
            else ("biosample" if ligne["pays_biosample"] else "absent"))

    champs = ["accession", "support", "plasmide_nomme", "indice_definition",
              "indice_qualificatif", "topologie", "mol_type", "bioproject",
              "biosample", "souche", "organisme", "hote", "prelevement",
              "pays_nuccore", "pays_biosample", "pays_retenu",
              "origine_du_pays", "reference_titre", "soumission_auteurs",
              "soumission_journal", "lot_de_soumission"]
    cible = DATA / "contexte_genetique.csv"
    with cible.open("w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=champs,
                                  extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(sorted(lignes, key=lambda l: l["accession"]))

    recapitulatif = {
        "enregistrements": len(lignes),
        "avec_bioproject": sum(1 for l in lignes if l["bioproject"]),
        "avec_biosample": sum(1 for l in lignes if l["biosample"]),
        "bioprojects_distincts": len({l["bioproject"] for l in lignes
                                      if l["bioproject"]}),
        "biosamples_distincts": len({l["biosample"] for l in lignes
                                     if l["biosample"]}),
        "support": {s: sum(1 for l in lignes if l["support"] == s)
                    for s in ("plasmide", "chromosome", "non precise")},
        "plasmides_nommes": len({l["plasmide_nomme"] for l in lignes
                                 if l["plasmide_nomme"]}),
        "pays_recuperes_via_biosample": sum(
            1 for l in lignes if l["origine_du_pays"] == "biosample"),
        "pays_absents_apres_recuperation": sum(
            1 for l in lignes if l["origine_du_pays"] == "absent"),
        "lots_de_soumission_distincts": len({l["lot_de_soumission"]
                                             for l in lignes
                                             if l["lot_de_soumission"]}),
        "sans_lot_de_soumission": sum(1 for l in lignes
                                      if not l["lot_de_soumission"]),
    }
    (DATA / "enrichissement.json").write_text(
        json.dumps(recapitulatif, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"\necrit : {cible}")
    print(json.dumps(recapitulatif, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
