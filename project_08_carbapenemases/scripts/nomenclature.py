#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nomme chaque proteine par identite exacte au catalogue de reference du NCBI.

Le jeu principal nommait les variantes par l'annotation majoritaire des
deposants. Une variante systematiquement mal annotee restait donc mal nommee.
Ce script remplace ce choix par une regle qui ne depend plus des deposants :
la sequence proteique est comparee, acide amine par acide amine, au catalogue
de reference de NCBI Pathogen Detection, qui fait autorite pour la
nomenclature des beta-lactamases.

Ecrit  data/nomenclature.csv  et  data/nomenclature.json.

    python3 -I scripts/nomenclature.py
"""
import csv
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
REFERENCE = DATA / "reference"
AGENT = "portfolio-carbapenemases/1.0 (usage academique)"
BASE = ("https://ftp.ncbi.nlm.nih.gov/pathogen/Antimicrobial_resistance/"
        "AMRFinderPlus/database/latest/")
FAMILLES_CATALOGUE = {"blaNDM": "NDM", "blaOXA-48_fam": "OXA-48-like"}


def telecharge(nom):
    cible = REFERENCE / nom
    if cible.exists():
        return cible
    REFERENCE.mkdir(parents=True, exist_ok=True)
    for tentative in range(4):
        try:
            requete = urllib.request.Request(BASE + nom,
                                             headers={"User-Agent": AGENT})
            with urllib.request.urlopen(requete, timeout=180) as reponse:
                cible.write_bytes(reponse.read())
            return cible
        except (urllib.error.URLError, TimeoutError) as souci:
            if tentative == 3:
                raise
            print(f"  reprise ({souci})", file=sys.stderr)
            time.sleep(2 ** tentative)
    return cible


def lire_fasta(chemin):
    entrees, etiquette, morceaux = [], None, []
    for ligne in chemin.read_text(encoding="utf-8", errors="replace").splitlines():
        if ligne.startswith(">"):
            if etiquette is not None:
                entrees.append((etiquette, "".join(morceaux)))
            etiquette, morceaux = ligne[1:], []
        else:
            morceaux.append(ligne.strip())
    if etiquette is not None:
        entrees.append((etiquette, "".join(morceaux)))
    return entrees


def catalogue():
    """Alleles de reference des deux familles : sequence -> nom, et nom -> sequence."""
    chemin = telecharge("AMRProt.fa")
    version = telecharge("version.txt").read_text(encoding="utf-8").strip()
    empreinte = hashlib.sha256(chemin.read_bytes()).hexdigest()
    par_sequence, par_nom = {}, {}
    for etiquette, sequence in lire_fasta(chemin):
        colonnes = etiquette.split("|")
        if len(colonnes) < 5:
            continue
        allele, famille = colonnes[3], colonnes[4]
        if famille not in FAMILLES_CATALOGUE or not allele:
            continue
        nom = allele.removeprefix("bla")
        # Le catalogue termine ses proteines par l'asterisque du codon-stop,
        # que les traductions GenBank ne portent pas.
        sequence = sequence.rstrip("*").strip()
        par_sequence.setdefault(sequence, (nom, FAMILLES_CATALOGUE[famille]))
        par_nom[nom] = sequence
    return par_sequence, par_nom, version, empreinte, len(chemin.read_bytes())


def identite(a, b):
    """Pourcentage d'identite, aligne par les extremites quand les longueurs different."""
    if len(a) == len(b):
        egaux = sum(1 for x, y in zip(a, b) if x == y)
        return 100.0 * egaux / len(a)
    court, long_ = (a, b) if len(a) < len(b) else (b, a)
    meilleur = 0
    for decalage in range(len(long_) - len(court) + 1):
        egaux = sum(1 for i, x in enumerate(court)
                    if x == long_[decalage + i])
        meilleur = max(meilleur, egaux)
    return 100.0 * meilleur / len(long_)


def plus_proche(proteine, par_nom, famille):
    """Allele de reference le plus proche, par identite."""
    candidats = [(nom, seq) for nom, seq in par_nom.items()
                 if (nom.startswith("NDM") if famille == "NDM"
                     else nom.startswith("OXA"))]
    if not candidats:
        return "", 0.0
    meilleur_nom, meilleur_score = "", -1.0
    for nom, seq in candidats:
        score = identite(proteine, seq)
        if score > meilleur_score:
            meilleur_nom, meilleur_score = nom, score
    return meilleur_nom, round(meilleur_score, 2)


def proteines_du_jeu():
    """Proteine de chaque enregistrement retenu."""
    traductions = {}
    with (DATA / "ncbi_brut.jsonl").open(encoding="utf-8") as fichier:
        for ligne in fichier:
            enregistrement = json.loads(ligne)
            if enregistrement.get("traductions"):
                traductions[enregistrement["accession"]] = \
                    enregistrement["traductions"][0]
    return traductions


def main():
    par_sequence, par_nom, version, empreinte, octets = catalogue()
    print(f"catalogue NCBI {version} : {len(par_nom)} alleles de reference "
          f"pour les deux familles")

    traductions = proteines_du_jeu()
    curees = [l for l in csv.DictReader(
        (DATA / "sequences_curees.csv").open(encoding="utf-8"))
        if l["famille"] in ("NDM", "OXA-48-like")]
    print(f"{len(curees)} enregistrements des deux familles")

    cache = {}
    lignes = []
    for ligne in curees:
        proteine = traductions.get(ligne["accession"], "")
        if not proteine:
            continue
        if proteine not in cache:
            trouve = par_sequence.get(proteine)
            if trouve:
                cache[proteine] = (trouve[0], 100.0, "identite exacte")
            else:
                nom, score = plus_proche(proteine, par_nom, ligne["famille"])
                cache[proteine] = (
                    nom, score,
                    "absente du catalogue" if score < 100 else "identite exacte")
        nom_catalogue, score, statut = cache[proteine]
        annotation = ligne["variante"]
        if statut == "identite exacte":
            accord = ("concordant" if annotation == nom_catalogue
                      else ("nommee par le catalogue"
                            if annotation == "non annotée" else "corrigee"))
        else:
            accord = "non attribuable"
        lignes.append({
            "accession": ligne["accession"],
            "famille": ligne["famille"],
            "proteotype": ligne["proteotype"],
            "variante_annotation": annotation,
            "variante_catalogue": nom_catalogue if statut == "identite exacte" else "",
            "allele_le_plus_proche": nom_catalogue,
            "identite_au_plus_proche_pct": score,
            "statut": statut,
            "accord": accord,
            "proteine_complete": ligne["proteine_complete"],
        })

    champs = list(lignes[0])
    with (DATA / "nomenclature.csv").open("w", encoding="utf-8",
                                          newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=champs)
        ecrivain.writeheader()
        ecrivain.writerows(sorted(lignes, key=lambda l: (l["famille"],
                                                         l["proteotype"])))

    par_proteotype = {}
    for ligne in lignes:
        par_proteotype.setdefault(ligne["proteotype"], ligne)
    accords = Counter(l["accord"] for l in lignes)
    accords_proteotypes = Counter(l["accord"] for l in par_proteotype.values())
    corrections = sorted(
        {(l["proteotype"], l["famille"], l["variante_annotation"],
          l["variante_catalogue"]) for l in lignes if l["accord"] == "corrigee"})
    candidats = sorted(
        {(l["proteotype"], l["famille"], l["allele_le_plus_proche"],
          l["identite_au_plus_proche_pct"], l["proteine_complete"])
         for l in lignes if l["statut"] == "absente du catalogue"},
        key=lambda c: -c[3])

    recapitulatif = {
        "catalogue": {
            "source": "NCBI Pathogen Detection, Reference Gene Catalog "
                      "(AMRFinderPlus)",
            "version": version,
            "octets": octets,
            "sha256": empreinte,
            "alleles_de_reference_des_deux_familles": len(par_nom),
        },
        "enregistrements": len(lignes),
        "proteotypes": len(par_proteotype),
        "accord_par_enregistrement": dict(accords),
        "accord_par_proteotype": dict(accords_proteotypes),
        # Deux indicateurs distincts, volontairement nommes separement :
        # - l'annotation du deposant etait deja exacte ;
        # - le nom de variante est etabli avec exactitude, que ce soit par
        #   l'annotation du deposant, par correction ou par attribution du
        #   catalogue a une sequence laissee sans nom.
        "part_annotation_deposant_exacte_pct": round(
            100 * accords["concordant"] / len(lignes), 1),
        "part_nommee_avec_exactitude_pct": round(
            100 * (accords["concordant"]
                   + accords.get("corrigee", 0)
                   + accords.get("nommee par le catalogue", 0))
            / len(lignes), 1),
        "corrections": [
            {"proteotype": p, "famille": f, "annotation": a, "catalogue": c}
            for p, f, a, c in corrections],
        "candidats_hors_catalogue": [
            {"proteotype": p, "famille": f, "plus_proche": n,
             "identite_pct": s, "proteine_complete": complete}
            for p, f, n, s, complete in candidats],
    }
    (DATA / "nomenclature.json").write_text(
        json.dumps(recapitulatif, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(json.dumps({k: v for k, v in recapitulatif.items()
                      if k not in ("corrections", "candidats_hors_catalogue")},
                     ensure_ascii=False, indent=2))
    print(f"\n{len(corrections)} proteotypes renommes, "
          f"{len(candidats)} absents du catalogue")
    for c in corrections[:10]:
        print(f"  {c[0]} : {c[2]} -> {c[3]}")


if __name__ == "__main__":
    main()
