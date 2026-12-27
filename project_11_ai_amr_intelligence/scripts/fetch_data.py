#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Telechargement des donnees genotype-phenotype depuis BV-BRC.

Trois jeux sont recuperes, pour Klebsiella pneumoniae uniquement :

  1. genome_amr  : les antibiogrammes dont l'evidence est « Laboratory Method ».
                   Les mesures « Computational Method » sont ecartees : ce sont
                   des predictions d'un autre modele, pas des mesures.
  2. genome      : les metadonnees de chaque genome retenu, dont le type MLST,
                   qui sert a regrouper les lignees clonales a l'evaluation.
  3. sp_gene     : le contenu en genes de resistance annotes, source NDARO
                   (AMRFinderPlus) et CARD.

Chaque reponse est ecrite telle quelle, et un manifeste note la date, la
requete exacte, le nombre d'enregistrements et l'empreinte SHA-256 du fichier.

Usage : python3 scripts/fetch_data.py [--out data]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://www.bv-brc.org/api"
UA = "portfolio-carbapenemases/1.0 (usage academique)"
TAXON_KPNEUMONIAE = 573
CARBAPENEMES = ("meropenem", "imipenem", "ertapenem", "doripenem")
PAGE = 5000
PAUSE = 0.4


def requete(table: str, filtre: str, select: str, limite: int = PAGE,
            depart: int = 0, essais: int = 4) -> list[dict]:
    """Une page de resultats. Renvoie une liste, vide si la page depasse la fin."""
    # La syntaxe RQL de BV-BRC veut ses parentheses et ses virgules telles
    # quelles. Seuls les espaces et les guillemets des valeurs citees doivent
    # etre encodes : curl le fait tout seul, urllib non, et le serveur renvoie
    # 400 sur un guillemet brut.
    url = (f"{API}/{table}/?{filtre}&select({select})"
           f"&limit({limite},{depart})&http_accept=application/json"
           ).replace(" ", "%20").replace('"', "%22")
    derniere = None
    for n in range(essais):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as rep:
                return json.loads(rep.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            derniere = exc
            if n < essais - 1:
                time.sleep(2 ** n)
    raise RuntimeError(f"echec apres {essais} essais : {url}\n{derniere}")


def tout(table: str, filtre: str, select: str, etiquette: str) -> list[dict]:
    """Toutes les pages d'une requete."""
    acc: list[dict] = []
    depart = 0
    while True:
        page = requete(table, filtre, select, PAGE, depart)
        if not page:
            break
        acc.extend(page)
        print(f"    {etiquette} : {len(acc)} enregistrements", flush=True)
        if len(page) < PAGE:
            break
        depart += PAGE
        time.sleep(PAUSE)
    return acc


def par_lots(table: str, ids: list[str], champ: str, filtre_sup: str,
             select: str, etiquette: str, taille: int = 40) -> list[dict]:
    """Interroge une table pour une longue liste d'identifiants, par lots."""
    acc: list[dict] = []
    for i in range(0, len(ids), taille):
        lot = ids[i:i + taille]
        liste = ",".join(lot)
        filtre = f"and(in({champ},({liste})){filtre_sup})"
        depart = 0
        while True:
            page = requete(table, filtre, select, PAGE, depart)
            if not page:
                break
            acc.extend(page)
            if len(page) < PAGE:
                break
            depart += PAGE
        print(f"    {etiquette} : lot {i // taille + 1}/"
              f"{(len(ids) + taille - 1) // taille}, {len(acc)} lignes", flush=True)
        time.sleep(PAUSE)
    return acc


def ecrire(chemin: Path, donnees: list[dict]) -> dict:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    texte = json.dumps(donnees, ensure_ascii=False, indent=1, sort_keys=True)
    chemin.write_text(texte, encoding="utf-8")
    return {
        "fichier": chemin.name,
        "enregistrements": len(donnees),
        "octets": len(texte.encode("utf-8")),
        "sha256": hashlib.sha256(texte.encode("utf-8")).hexdigest(),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data", help="repertoire de sortie")
    args = ap.parse_args()
    sortie = Path(args.out)

    manifeste: dict = {
        "source": "BV-BRC (Bacterial and Viral Bioinformatics Resource Center)",
        "api": API,
        "telecharge_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "organisme": "Klebsiella pneumoniae",
        "taxon_id": TAXON_KPNEUMONIAE,
        "requetes": {},
        "fichiers": [],
    }

    # 1. antibiogrammes de laboratoire
    print("  1/3 antibiogrammes (evidence = Laboratory Method)")
    ab = ",".join(CARBAPENEMES)
    f_amr = (f'and(eq(taxon_id,{TAXON_KPNEUMONIAE}),'
             f'eq(evidence,"Laboratory Method"),in(antibiotic,({ab})))')
    s_amr = ("genome_id,genome_name,antibiotic,resistant_phenotype,"
             "measurement,measurement_value,measurement_sign,"
             "laboratory_typing_method,testing_standard,evidence,taxon_id")
    amr = tout("genome_amr", f_amr, s_amr, "antibiogrammes")
    manifeste["requetes"]["genome_amr"] = f_amr
    manifeste["fichiers"].append(ecrire(sortie / "bvbrc_amr.json", amr))

    genomes = sorted({str(x["genome_id"]) for x in amr if x.get("genome_id")})
    print(f"    -> {len(genomes)} genomes distincts avec phenotype")

    # 2. metadonnees de genome, dont MLST
    print("  2/3 metadonnees de genome")
    s_gen = ("genome_id,genome_name,strain,mlst,species,isolation_country,"
             "geographic_group,collection_year,host_name,isolation_source,"
             "genome_status,contigs,genome_length,bioproject_accession,"
             "assembly_accession,sra_accession,public")
    gen = par_lots("genome", genomes, "genome_id", "", s_gen, "genomes")
    manifeste["requetes"]["genome"] = f"in(genome_id,(...{len(genomes)} ids...))"
    manifeste["fichiers"].append(ecrire(sortie / "bvbrc_genomes.json", gen))

    # 3. genes de resistance annotes
    print("  3/3 genes de resistance (NDARO et CARD)")
    s_sp = "genome_id,gene,product,property,source,evidence,classification"
    # Source NDARO (AMRFinderPlus) seulement : c'est le catalogue curé de
    # genes de resistance acquis, avec des noms exploitables. CARD renvoie ici
    # des lignes sans nom de gene et PATRIC des systemes d'efflux generiques,
    # qui ne font pas des variables interpretables.
    sp = par_lots("sp_gene", genomes, "genome_id",
                  ',eq(property,"Antibiotic Resistance"),eq(source,NDARO)',
                  s_sp, "genes")
    manifeste["requetes"]["sp_gene"] = (
        'and(in(genome_id,(...)),eq(property,"Antibiotic Resistance"),'
        'eq(source,NDARO))')
    manifeste["fichiers"].append(ecrire(sortie / "bvbrc_sp_gene.json", sp))

    manifeste["genomes_avec_phenotype"] = len(genomes)
    (sortie / "sources.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")

    print()
    print(f"  manifeste : {sortie / 'sources.json'}")
    for f in manifeste["fichiers"]:
        print(f"    {f['fichier']:24s} {f['enregistrements']:7d} enr. "
              f"{f['octets'] / 1e6:7.2f} Mo  {f['sha256'][:16]}...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
