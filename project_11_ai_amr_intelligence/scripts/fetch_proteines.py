#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recuperation des sequences proteiques de beta-lactamases, pour le pilier 2.

Le pilier 1 ne connait d'un genome que la presence ou l'absence d'un nom de
gene. Ce codage confond des enzymes de proprietes opposees : « blaOXA » couvre
aussi bien OXA-48, qui hydrolyse les carbapenemes, que OXA-1, qui ne les
hydrolyse pas. Le pilier 2 part des sequences elles-memes, pour voir si cette
information supplementaire change quelque chose.

Deux appels en chaine sur BV-BRC :

  genome_feature    les CDS dont le produit contient « lactamase », avec
                    l'empreinte md5 de leur sequence proteique ;
  feature_sequence  la sequence correspondant a chaque empreinte distincte.

Les empreintes dedoublonnent : une meme proteine portee par mille genomes
n'est telechargee qu'une fois.

Usage : python3 scripts/fetch_proteines.py
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_data import par_lots, requete  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data"
RESULTATS = RACINE / "results"


def main() -> int:
    with (RESULTATS / "jeu_genomes.csv").open(encoding="utf-8") as f:
        genomes = sorted({r["genome_id"] for r in csv.DictReader(f)})
    print(f"  {len(genomes)} genomes retenus")

    print("  1/2 recherche des beta-lactamases")
    traits = par_lots(
        "genome_feature", genomes, "genome_id",
        ',eq(feature_type,CDS),eq(product,*lactamase*)',
        "genome_id,patric_id,gene,product,aa_sequence_md5,aa_length",
        "features", taille=25)
    print(f"    {len(traits)} CDS de beta-lactamase")

    md5s = sorted({t["aa_sequence_md5"] for t in traits
                   if t.get("aa_sequence_md5")})
    print(f"    {len(md5s)} sequences proteiques distinctes")

    print("  2/2 telechargement des sequences")
    seqs = par_lots("feature_sequence", md5s, "md5", "",
                    "md5,sequence,sequence_type", "sequences", taille=40)
    par_md5 = {s["md5"]: s.get("sequence", "") for s in seqs}
    print(f"    {len(par_md5)} sequences recuperees")

    DONNEES.mkdir(parents=True, exist_ok=True)
    t_txt = json.dumps(traits, ensure_ascii=False, indent=1, sort_keys=True)
    (DONNEES / "bvbrc_betalactamases.json").write_text(t_txt, encoding="utf-8")
    s_txt = json.dumps(par_md5, ensure_ascii=False, indent=1, sort_keys=True)
    (DONNEES / "bvbrc_sequences_proteiques.json").write_text(s_txt, encoding="utf-8")

    manifeste = {
        "telecharge_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "genomes_interroges": len(genomes),
        "cds_beta_lactamase": len(traits),
        "sequences_distinctes": len(par_md5),
        "sha256_features": hashlib.sha256(t_txt.encode("utf-8")).hexdigest(),
        "sha256_sequences": hashlib.sha256(s_txt.encode("utf-8")).hexdigest(),
    }
    (DONNEES / "sources_proteines.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
    print()
    print(f"  manifeste : data/sources_proteines.json")
    for k, v in manifeste.items():
        print(f"    {k:26s} {str(v)[:60]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
