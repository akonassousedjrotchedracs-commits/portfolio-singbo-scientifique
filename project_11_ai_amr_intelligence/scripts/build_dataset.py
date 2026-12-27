#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construction du jeu de donnees genotype-phenotype a partir des fichiers BV-BRC.

Produit deux tableaux :

  results/jeu_genomes.csv   une ligne par genome : phenotype pour chaque
                            carbapeneme, type MLST, metadonnees, et le nombre
                            de genes de resistance annotes ;
  results/matrice_genes.csv une ligne par genome, une colonne par gene de
                            resistance, codee 0 ou 1.

Les choix d'exclusion sont explicites et comptes dans results/construction.json :

  - genomes « Deprecated » ecartes : BV-BRC les marque comme retires ;
  - phenotypes « Intermediate » ecartes de la cible binaire, mais conserves
    dans le tableau des genomes, pour qu'on puisse verifier ce qui a ete retire ;
  - genomes sans type MLST ecartes : sans eux l'evaluation groupee par lignee
    clonale, qui est le coeur de ce travail, ne peut pas etre calculee.

Usage : python3 scripts/build_dataset.py
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data"
RESULTATS = RACINE / "results"
CARBAPENEMES = ("meropenem", "imipenem", "ertapenem", "doripenem")


def type_mlst(brut: str | None) -> str:
    """Extrait le numero de sequence type d'un champ MLST de BV-BRC.

    Le champ ressemble a « MLST.klebsiella.258 ». Un genome peut en porter
    plusieurs, separes par des virgules ; on retient le premier, et on note
    les cas multiples pour pouvoir les compter.
    """
    if not brut:
        return ""
    for part in str(brut).split(","):
        m = re.search(r"\.(\d+)\s*$", part.strip())
        if m:
            return f"ST{m.group(1)}"
    return ""


def main() -> int:
    amr = json.loads((DONNEES / "bvbrc_amr.json").read_text(encoding="utf-8"))
    gen = json.loads((DONNEES / "bvbrc_genomes.json").read_text(encoding="utf-8"))
    sp = json.loads((DONNEES / "bvbrc_sp_gene.json").read_text(encoding="utf-8"))

    journal: dict = {
        "construit_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "entrees": {"mesures": len(amr), "genomes": len(gen), "lignes_genes": len(sp)},
        "exclusions": {},
    }

    meta = {str(g["genome_id"]): g for g in gen}

    # phenotypes par genome et par antibiotique
    pheno: dict[str, dict[str, str]] = collections.defaultdict(dict)
    conflits = 0
    for x in amr:
        gid = str(x["genome_id"])
        ab = (x.get("antibiotic") or "").lower()
        ph = (x.get("resistant_phenotype") or "").strip()
        if ab not in CARBAPENEMES or not ph:
            continue
        ancien = pheno[gid].get(ab)
        if ancien and ancien != ph:
            # deux mesures discordantes pour le meme couple : on les ecarte
            pheno[gid][ab] = "discordant"
            conflits += 1
        elif ancien != "discordant":
            pheno[gid][ab] = ph
    journal["exclusions"]["mesures_discordantes"] = conflits

    # contenu en genes
    genes_par_genome: dict[str, set[str]] = collections.defaultdict(set)
    sans_nom = 0
    for x in sp:
        gid = str(x["genome_id"])
        nom = (x.get("gene") or "").strip()
        if not nom:
            sans_nom += 1
            continue
        genes_par_genome[gid].add(nom)
    journal["exclusions"]["lignes_gene_sans_nom"] = sans_nom

    # selection des genomes
    retenus: list[str] = []
    ecarte_deprecie = ecarte_sans_mlst = ecarte_sans_genes = 0
    for gid in sorted(pheno):
        g = meta.get(gid)
        if not g:
            continue
        if (g.get("genome_status") or "") == "Deprecated":
            ecarte_deprecie += 1
            continue
        if not type_mlst(g.get("mlst")):
            ecarte_sans_mlst += 1
            continue
        if not genes_par_genome.get(gid):
            ecarte_sans_genes += 1
            continue
        retenus.append(gid)
    journal["exclusions"]["genomes_deprecies"] = ecarte_deprecie
    journal["exclusions"]["genomes_sans_mlst"] = ecarte_sans_mlst
    journal["exclusions"]["genomes_sans_gene_annote"] = ecarte_sans_genes
    journal["genomes_retenus"] = len(retenus)

    # tableau des genomes
    RESULTATS.mkdir(parents=True, exist_ok=True)
    colonnes = (["genome_id", "genome_name", "mlst_st", "pays", "annee", "hote",
                 "source_isolat", "statut", "nb_genes_resistance"]
                + [f"pheno_{a}" for a in CARBAPENEMES])
    with (RESULTATS / "jeu_genomes.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(colonnes)
        for gid in retenus:
            g = meta[gid]
            w.writerow([gid, g.get("genome_name", ""), type_mlst(g.get("mlst")),
                        g.get("isolation_country", ""), g.get("collection_year", ""),
                        g.get("host_name", ""), g.get("isolation_source", ""),
                        g.get("genome_status", ""), len(genes_par_genome[gid])]
                       + [pheno[gid].get(a, "") for a in CARBAPENEMES])

    # matrice de genes : on garde les genes vus dans au moins 10 genomes,
    # pour ne pas fabriquer des milliers de colonnes vides
    freq = collections.Counter()
    for gid in retenus:
        freq.update(genes_par_genome[gid])
    gardes = sorted(g for g, n in freq.items() if n >= 10)
    journal["genes_distincts_observes"] = len(freq)
    journal["genes_retenus_seuil_10"] = len(gardes)

    with (RESULTATS / "matrice_genes.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["genome_id"] + gardes)
        for gid in retenus:
            presents = genes_par_genome[gid]
            w.writerow([gid] + [1 if g in presents else 0 for g in gardes])

    # repartition des phenotypes sur les genomes retenus
    journal["phenotypes"] = {}
    for a in CARBAPENEMES:
        c = collections.Counter(pheno[gid].get(a, "absent") for gid in retenus)
        journal["phenotypes"][a] = dict(c)

    journal["mlst_types_distincts"] = len({type_mlst(meta[g].get("mlst")) for g in retenus})

    # Les exclusions ne sont pas neutres : il faut pouvoir le lire.
    # Un genome sans annotation NDARO n'est pas un genome sans gene de
    # resistance. Verification faite sur un echantillon, ces genomes portent
    # des annotations CARD, ARDB et PATRIC : c'est AMRFinderPlus qui n'a pas
    # ete passe sur eux. On ne peut pas leur attribuer un vecteur de genes
    # vide sans inventer une donnee, donc ils sortent ; mais ils sortent de
    # facon orientee, et le rapport ci-dessous chiffre cet ecart.
    ecarts = {}
    pheno_mero = {g: pheno[g].get("meropenem", "") for g in pheno}
    for nom, condition in (
            ("retenus", lambda g: g in set(retenus)),
            ("ecartes_sans_gene_ndaro", lambda g: bool(meta.get(g))
             and g not in genes_par_genome)):
        lot = [g for g in pheno_mero if condition(g)]
        r = sum(1 for g in lot if pheno_mero[g] == "Resistant")
        sv = sum(1 for g in lot if pheno_mero[g] == "Susceptible")
        ecarts[nom] = {
            "genomes": len(lot), "meropenem_R": r, "meropenem_S": sv,
            "part_R_pct": round(r * 100 / (r + sv), 1) if r + sv else None}
    journal["biais_d_exclusion"] = ecarts

    # Mesures sans interpretation S/I/R : elles portent une valeur de CMI mais
    # BV-BRC n'en donne pas la lecture. Les interpreter demanderait d'appliquer
    # une grille de concentrations critiques, choix methodologique qui n'est pas
    # fait ici. Le nombre est publie pour que la perte soit visible.
    sans_lecture = sum(1 for x in amr
                       if not (x.get("resistant_phenotype") or "").strip())
    journal["mesures_sans_interpretation_SIR"] = {
        "nombre": sans_lecture,
        "part_pct": round(sans_lecture * 100 / len(amr), 1),
        "toutes_avec_valeur_de_mesure": all(
            (x.get("measurement_value") or "").strip() for x in amr
            if not (x.get("resistant_phenotype") or "").strip()),
    }
    (RESULTATS / "construction.json").write_text(
        json.dumps(journal, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"  entrees  : {len(amr)} mesures, {len(gen)} genomes, {len(sp)} lignes de genes")
    print(f"  exclus   : {ecarte_deprecie} deprecies, {ecarte_sans_mlst} sans MLST, "
          f"{ecarte_sans_genes} sans gene annote")
    print(f"  retenus  : {len(retenus)} genomes, "
          f"{journal['mlst_types_distincts']} types MLST")
    print(f"  genes    : {len(freq)} distincts, {len(gardes)} retenus (vus >= 10 fois)")
    for a in CARBAPENEMES:
        p = journal["phenotypes"][a]
        print(f"  {a:12s} R={p.get('Resistant', 0):5d} S={p.get('Susceptible', 0):5d} "
              f"I={p.get('Intermediate', 0):4d} absent={p.get('absent', 0):5d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
