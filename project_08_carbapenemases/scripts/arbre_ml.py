#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dessine l'arbre de maximum de vraisemblance des protéotypes récurrents.

Reprend la figure de parenté du premier travail en remplaçant la distance
simple par une estimation de maximum de vraisemblance sous le modèle de
substitution LG avec hétérogénéité des vitesses entre sites, et le
rééchantillonnage des colonnes porte cette fois sur l'arbre de vraisemblance.

Écrit results/fig_arbre_ml_*.png, results/arbre_ml_recurrentes_*.newick
et complète results/phylogenie.json.

    python3 -I scripts/arbre_ml.py [--replicats 200]
"""
import argparse
import collections
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from Bio import Phylo

import analyse
import phylogenie

RACINE = Path(__file__).resolve().parents[1]
DATA, RESULTATS = RACINE / "data", RACINE / "results"
ENCRE, ESTOMPE, TRAIT = "#12303d", "#64757d", "#dde7ea"
COULEURS = analyse.COULEURS


def effectifs(famille):
    with (DATA / "sequences_curees.csv").open(encoding="utf-8") as fichier:
        return collections.Counter(
            l["proteotype"] for l in csv.DictReader(fichier)
            if l["famille"] == famille and l["proteine_complete"] == "oui")


def dessine(famille, court, replicats):
    source = RESULTATS / f"proteines_recurrentes_{court}.fasta"
    alignement = RESULTATS / f"alignement_ml_recurrentes_{court}.fasta"
    phylogenie.aligner(source, alignement)
    newick = phylogenie.arbre(alignement)
    (RESULTATS / f"arbre_ml_recurrentes_{court}.newick").write_text(
        newick + "\n", encoding="utf-8")
    scores = phylogenie.soutien(alignement, newick, replicats, germe=2027)

    chemin = RESULTATS / f"arbre_ml_recurrentes_{court}.newick"
    arbre = Phylo.read(chemin, "newick")
    arbre.root_at_midpoint()
    toutes = {f.name for f in arbre.get_terminals()}
    ancre = sorted(toutes)[0]
    for clade in arbre.get_nonterminals():
        feuilles = frozenset(f.name for f in clade.get_terminals())
        if not (1 < len(feuilles) < len(toutes) - 1):
            clade.confidence = None
            continue
        if ancre in feuilles:
            feuilles = frozenset(toutes - feuilles)
        clade.confidence = scores.get(feuilles)

    compte = effectifs(famille)
    etiquettes, variantes = {}, {}
    for feuille in arbre.get_terminals():
        identifiant, variante = feuille.name.split("|")
        variante = variante.replace("_", " ")
        etiquettes[feuille.name] = f"{variante} · {compte[identifiant]} séq."
        variantes[etiquettes[feuille.name]] = variante

    figure, axe = plt.subplots(figsize=(9.5, max(4.2, .36 * len(toutes))))
    Phylo.draw(
        arbre, axes=axe, do_show=False,
        label_func=lambda c: etiquettes.get(c.name, "") if c.is_terminal() else "",
        show_confidence=False,
        branch_labels=lambda c: (f"{c.confidence:.0f}"
                                 if c.confidence is not None and c.confidence >= 50
                                 else None),
        label_colors=lambda t: COULEURS.get(variantes.get(t, ""), ENCRE))
    axe.set_xlabel("Longueur de branche : substitutions attendues par site")
    axe.set_ylabel("")
    axe.set_yticks([])
    for cote in ("top", "right", "left"):
        axe.spines[cote].set_visible(False)
    couvertes = sum(compte[n.split("|")[0]] for n in toutes)
    total = sum(compte.values())
    axe.set_title(f"{famille} : {len(toutes)} protéines vues au moins deux "
                  f"fois, soit {100 * couvertes / total:.0f} % des séquences",
                  loc="left", color=ENCRE, fontweight="bold")
    soutenues = sum(1 for v in scores.values() if v >= 70)
    figure.suptitle(
        f"Maximum de vraisemblance, modèle LG + Γ · soutien sur {replicats} "
        f"rééchantillonnages des colonnes · {soutenues} branche"
        f"{'s' if soutenues > 1 else ''} sur {len(scores)} atteint"
        f"{'' if soutenues > 1 else ''} 70 %",
        x=0.01, ha="left", color=ESTOMPE, fontsize=9, y=1.0)
    analyse.enregistrer(figure, f"fig_arbre_ml_{court}.png")
    return {"famille": famille, "proteines_affichees": len(toutes),
            "proteines_totales": len(compte),
            "part_sequences_couvertes_pct": round(100 * couvertes / total, 1),
            "branches_internes": len(scores),
            "branches_soutenues_70": soutenues,
            "soutien_maximal": max(scores.values()) if scores else None}


def main():
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--replicats", type=int, default=200)
    arguments = analyseur.parse_args()
    recapitulatif = json.loads(
        (RESULTATS / "phylogenie.json").read_text(encoding="utf-8"))
    recapitulatif["arbres_recurrents"] = []
    for famille, court in (("NDM", "NDM"), ("OXA-48-like", "OXA_48_like")):
        bilan = dessine(famille, court, arguments.replicats)
        recapitulatif["arbres_recurrents"].append(bilan)
        print(json.dumps(bilan, ensure_ascii=False))
    recapitulatif["replicats_arbres_recurrents"] = arguments.replicats
    (RESULTATS / "phylogenie.json").write_text(
        json.dumps(recapitulatif, ensure_ascii=False, indent=2),
        encoding="utf-8")


if __name__ == "__main__":
    main()
