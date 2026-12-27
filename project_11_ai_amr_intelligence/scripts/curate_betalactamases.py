#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tri des proteines ramenees par la requete « produit contenant lactamase ».

La requete initiale etait trop large. Le repliement dit « metallo-beta-
lactamase » est partage par une superfamille entiere d'hydrolases qui n'ont
rien a voir avec les antibiotiques : PhnP, enzyme du metabolisme des
phosphonates, les glyoxalases, diverses nucleases. Les laisser dans le jeu
revient a moyenner des representations de proteines sans rapport avec la
question posee.

Ce script separe en trois classes, sur le libelle du produit annote :

  enzyme_de_resistance   beta-lactamase nommee, de classe A, B, C ou D, avec
                         une famille identifiee (SHV, TEM, CTX-M, OXA, KPC,
                         NDM, VIM, IMP, GES, LEN, OKP, CMY...) ;
  homologue_de_repliement  « superfamily », « domain protein », « -like »,
                         hydrolases metal-dependantes, PBP : meme repliement,
                         autre fonction ;
  indetermine            libelle trop vague pour trancher (« beta-lactamase »
                         seul, « putative beta-lactamase »).

Seule la premiere classe sert aux piliers 2 et 3. Les deux autres sont
comptees et publiees, pour que le tri soit verifiable.

Usage : python3 scripts/curate_betalactamases.py
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data"
RESULTATS = RACINE / "results"

# Familles de beta-lactamases reellement impliquees dans la resistance.
FAMILLES = (r"SHV|TEM|CTX-M|OXA|KPC|NDM|VIM|IMP|GES|LEN|OKP|CMY|CARB|PSE|"
            r"ACT|DHA|FOX|MIR|SME|IMI|NMC|BEL|PER|VEB|TLA|LAP|SFO|BIL|MOX")
# Une famille nommee quelque part dans le libelle suffit : « Beta-lactamase
# OXA-1 precursor » est une enzyme de resistance au meme titre que « Class D
# beta-lactamase => OXA-48 family ». Exiger le mot « family » apres le nom
# laissait passer la premiere forme.
RESISTANCE = re.compile(
    rf"(\b({FAMILLES})\b|carbapenem-hydrolyzing|carbapenemase"
    rf"|extended-spectrum beta-lactamase)", re.I)
REPLIEMENT = re.compile(
    r"(superfamily|domain protein|beta-lactamase-like|lactamase-like"
    r"|metal-dependent hydrolase|PhnP|penicillin binding protein|PBP"
    r"|hydroxyacylglutathione|glyoxalase|ribonuclease|RNase)", re.I)
# Carbapenemases proprement dites, parmi les enzymes de resistance.
CARBAPENEMASE = re.compile(
    r"(\bKPC\b|\bNDM\b|\bVIM\b|\bIMP-|\bGES\b|OXA-48|OXA-181|OXA-232"
    r"|OXA-23\b|OXA-24\b|OXA-58\b|carbapenem-hydrolyzing|carbapenemase)", re.I)


def classer(produits: set[str]) -> str:
    """Le repliement est teste en premier.

    L'ordre compte. « Beta-lactamase class C-like and penicillin binding
    proteins (PBPs) superfamily » contient des mots qui ressemblent a une
    famille, mais c'est un libelle de superfamille structurale. On ecarte donc
    d'abord ce qui porte une marque de repliement, puis on reconnait une
    enzyme de resistance a sa famille nommee. Une sequence dont un libelle dit
    explicitement « carbapenem-hydrolyzing » ou « carbapenemase » est gardee
    comme enzyme meme si un autre de ses libelles parle de superfamille.
    """
    if any(CARBAPENEMASE.search(p) for p in produits):
        return "enzyme_de_resistance"
    if any(REPLIEMENT.search(p) for p in produits):
        return "homologue_de_repliement"
    if any(RESISTANCE.search(p) for p in produits):
        return "enzyme_de_resistance"
    return "indetermine"


def main() -> int:
    traits = json.loads(
        (DONNEES / "bvbrc_betalactamases.json").read_text(encoding="utf-8"))
    par_md5: dict[str, set[str]] = collections.defaultdict(set)
    for t in traits:
        m = t.get("aa_sequence_md5")
        if m:
            par_md5[m].add(t.get("product") or "")

    classes = {m: classer(ps) for m, ps in par_md5.items()}
    compte = collections.Counter(classes.values())
    retenus = sorted(m for m, c in classes.items() if c == "enzyme_de_resistance")
    carba = sorted(m for m in retenus
                   if any(CARBAPENEMASE.search(p) for p in par_md5[m]))

    print(f"  {len(par_md5)} sequences distinctes ramenees par la requete")
    for c, n in compte.most_common():
        print(f"    {c:26s} {n:5d}  ({n / len(par_md5) * 100:4.1f} %)")
    print(f"  dont carbapenemases parmi les enzymes de resistance : {len(carba)}")

    def libelle_decisif(m: str, c: str) -> str:
        """Le libelle qui a reellement decide du classement, pas le premier
        par ordre alphabetique : une meme sequence porte souvent plusieurs
        annotations, et afficher la mauvaise rendrait le tri invérifiable."""
        ps = sorted(par_md5[m])
        if c == "enzyme_de_resistance":
            for x in ps:
                if RESISTANCE.search(x):
                    return x
        elif c == "homologue_de_repliement":
            for x in ps:
                if REPLIEMENT.search(x):
                    return x
        return ps[0] if ps else ""

    exemples = {c: sorted({libelle_decisif(m, cc) for m, cc in classes.items()
                           if cc == c})[:8] for c in compte}

    rapport = {
        "trie_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "motif_resistance": RESISTANCE.pattern,
        "motif_repliement": REPLIEMENT.pattern,
        "motif_carbapenemase": CARBAPENEMASE.pattern,
        "sequences_ramenees": len(par_md5),
        "repartition": dict(compte),
        "enzymes_de_resistance": len(retenus),
        "carbapenemases": len(carba),
        "exemples_par_classe": exemples,
        "md5_enzymes_de_resistance": retenus,
        "md5_carbapenemases": carba,
    }
    RESULTATS.mkdir(parents=True, exist_ok=True)
    (RESULTATS / "tri_betalactamases.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")

    print()
    for c, ex in exemples.items():
        print(f"  ── {c}")
        for e in ex[:4]:
            print(f"     {e[:86]}")
    print()
    print("  results/tri_betalactamases.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
