#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teste l'association variante-région sans jeter de données.

Regrouper les dépôts en ne gardant qu'une observation par lot de soumission
résout la non-indépendance en écartant la plus grande partie du jeu. La
solution correcte conserve toutes les séquences et déplace le hasard au bon
niveau : le label de région est permuté entre les lots, pas entre les
séquences. La structure de grappe est alors préservée sous l'hypothèse nulle.

Le script mesure aussi la redondance elle-même : corrélation intra-lot,
effet de grappe et nombre effectif d'observations indépendantes.

Écrit  results/robustesse_lots.json  et  results/fig_grappes.png.

    python3 -I scripts/robustesse.py [--tirages 20000]
"""
import argparse
import csv
import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

import analyse

RACINE = Path(__file__).resolve().parents[1]
DATA, RESULTATS = RACINE / "data", RACINE / "results"
ENCRE, ESTOMPE, TRAIT = "#12303d", "#64757d", "#dde7ea"
ALERTE, APPUI = "#b3261e", "#0b4f5c"
VARIANTES = [("NDM", ["NDM-1", "NDM-5"]),
             ("OXA-48-like", ["OXA-48", "OXA-181", "OXA-232"])]
EFFECTIF_MIN = 5

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": TRAIT,
    "axes.labelcolor": ENCRE, "xtick.color": ESTOMPE, "ytick.color": ESTOMPE,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 100,
})


def jeu():
    """Séquences des deux familles, avec nom de catalogue et lot."""
    nomenclature = {l["accession"]: l for l in csv.DictReader(
        (DATA / "nomenclature.csv").open(encoding="utf-8"))}
    contexte = {l["accession"]: l for l in csv.DictReader(
        (DATA / "contexte_genetique.csv").open(encoding="utf-8"))}
    lignes = []
    for ligne in analyse.charger():
        n = nomenclature.get(ligne["accession"], {})
        ligne["variante"] = (n.get("variante_catalogue")
                             or f"hors catalogue ({ligne['variante']})")
        ligne["lot"] = contexte.get(ligne["accession"], {}).get(
            "lot_de_soumission", "") or ligne["accession"]
        lignes.append(ligne)
    return lignes


def concordance(lignes, par_lot):
    """Probabilité que deux séquences portent la même variante."""
    def paires(groupe):
        memes = sum(1 for a, b in itertools.combinations(groupe, 2)
                    if a == b)
        total = len(groupe) * (len(groupe) - 1) // 2
        return memes, total
    if par_lot:
        groupes = defaultdict(list)
        for l in lignes:
            groupes[l["lot"]].append(l["variante"])
        memes = total = 0
        for groupe in groupes.values():
            m, t = paires(groupe)
            memes += m
            total += t
    else:
        memes, total = paires([l["variante"] for l in lignes])
    return (100 * memes / total if total else None), total


def effet_de_grappe(lignes):
    """Effet de grappe et nombre effectif d'observations.

    La variable analysée vaut 1 pour la variante la plus fréquente de la
    famille et 0 sinon. La corrélation intra-grappe est estimée par analyse
    de variance à un facteur, le lot de soumission.
    """
    dominante = Counter(l["variante"] for l in lignes).most_common(1)[0][0]
    grappes = defaultdict(list)
    for l in lignes:
        grappes[l["lot"]].append(1.0 if l["variante"] == dominante else 0.0)
    tailles = np.array([len(v) for v in grappes.values()], dtype=float)
    k, n = len(tailles), tailles.sum()
    if k < 2 or n <= k:
        return None
    moyennes = np.array([np.mean(v) for v in grappes.values()])
    moyenne = np.concatenate([np.array(v) for v in grappes.values()]).mean()
    carres_inter = float((tailles * (moyennes - moyenne) ** 2).sum())
    carres_intra = float(sum(((np.array(v) - np.mean(v)) ** 2).sum()
                             for v in grappes.values()))
    cm_inter = carres_inter / (k - 1)
    cm_intra = carres_intra / (n - k)
    m0 = (n - (tailles ** 2).sum() / n) / (k - 1)
    rho = ((cm_inter - cm_intra) / (cm_inter + (m0 - 1) * cm_intra)
           if (cm_inter + (m0 - 1) * cm_intra) else 0.0)
    rho = max(0.0, min(1.0, rho))
    taille_moyenne = n / k
    deff = 1 + (taille_moyenne - 1) * rho
    return {"variante_dominante": dominante, "lots": k,
            "sequences": int(n), "taille_moyenne_des_lots": round(taille_moyenne, 2),
            "correlation_intra_lot": round(rho, 3),
            "effet_de_grappe": round(deff, 2),
            "observations_effectives": round(n / deff, 1)}


def table(lignes, variantes):
    """Table variante × région, régions rares réunies, comme dans analyse.py."""
    regions, tableau = analyse.tableau_variante_region(
        lignes, lignes[0]["famille"], variantes)
    grandes = [i for i in range(len(regions)) if tableau[i].sum() >= EFFECTIF_MIN]
    petites = [i for i in range(len(regions)) if i not in grandes]
    reduit = tableau[grandes]
    noms = [regions[i] for i in grandes]
    if petites and tableau[petites].sum():
        reduit = np.vstack([reduit, tableau[petites].sum(axis=0, keepdims=True)])
        noms = noms + ["autres régions"]
    return noms, reduit


def permutation_par_lot(lignes, variantes, tirages, germe=2027):
    """Permute la région entre les lots, non entre les séquences.

    Sous l'hypothèse nulle, la région n'a pas d'effet : on peut donc
    réattribuer les régions aux lots au hasard. Les séquences d'un même lot
    restent ensemble, ce qui conserve la redondance observée.
    """
    retenues = [l for l in lignes if l["variante"] in variantes
                and l["region_oms"] != "non renseigné"]
    if not retenues:
        return None
    lots = defaultdict(list)
    for l in retenues:
        lots[l["lot"]].append(l)
    cles = list(lots)
    regions_des_lots = [Counter(x["region_oms"] for x in lots[c]).most_common(1)[0][0]
                        for c in cles]
    noms, observe = table(retenues, variantes)
    if min(observe.shape) < 2:
        return None
    khi2_observe = stats.chi2_contingency(observe)[0]

    hasard = np.random.default_rng(germe)
    index = np.arange(len(cles))
    au_moins = 0
    for _ in range(tirages):
        melange = hasard.permutation(index)
        for position, cle in enumerate(cles):
            region = regions_des_lots[melange[position]]
            for ligne in lots[cle]:
                ligne["region_oms"] = region
        _, tirage = table(retenues, variantes)
        if min(tirage.shape) >= 2:
            khi2 = stats.chi2_contingency(tirage)[0]
            if khi2 >= khi2_observe - 1e-9:
                au_moins += 1
    # Remise en etat des regions d'origine.
    for cle in cles:
        for ligne in lots[cle]:
            ligne["region_oms"] = ligne["region_oms_origine"]
    return {"sequences": int(observe.sum()), "lots": len(cles),
            "regions_testees": "; ".join(noms),
            "khi2": round(float(khi2_observe), 2),
            "p_permutation_par_lot": round((au_moins + 1) / (tirages + 1), 5),
            "v_cramer": round(analyse.v_de_cramer(observe), 3),
            "tirages": tirages}


def figure(bilan):
    familles = list(bilan["familles"])
    figure_, (gauche, droite) = plt.subplots(1, 2, figsize=(13.2, 4.3),
                                             layout="constrained")
    x = np.arange(len(familles))
    largeur = .34
    intra = [bilan["familles"][f]["concordance_intra_lot_pct"] for f in familles]
    hasard = [bilan["familles"][f]["concordance_au_hasard_pct"] for f in familles]
    gauche.bar(x - largeur / 2, intra, largeur, color=ALERTE,
               label="Deux séquences du même lot")
    gauche.bar(x + largeur / 2, hasard, largeur, color=APPUI,
               label="Deux séquences prises au hasard")
    for position, (a, b) in enumerate(zip(intra, hasard)):
        gauche.text(position - largeur / 2, a + 1.5,
                    f"{a:.1f}".replace(".", ",") + " %", ha="center",
                    fontsize=9.5, color=ALERTE, fontweight="bold")
        gauche.text(position + largeur / 2, b + 1.5,
                    f"{b:.1f}".replace(".", ",") + " %", ha="center",
                    fontsize=9.5, color=ESTOMPE)
    gauche.set_xticks(x, familles)
    gauche.set_ylim(0, 105)
    gauche.set_ylabel("Probabilité de porter la même variante")
    gauche.yaxis.grid(True, color=TRAIT)
    gauche.set_axisbelow(True)
    gauche.legend(frameon=False, fontsize=9)
    gauche.set_title("Concordance de variante entre deux séquences",
                     loc="left",
                     color=ENCRE, fontweight="bold", fontsize=11)

    brutes = [bilan["familles"][f]["effet_de_grappe"]["sequences"]
              for f in familles]
    effectives = [bilan["familles"][f]["effet_de_grappe"]["observations_effectives"]
                  for f in familles]
    y = np.arange(len(familles))
    droite.barh(y, brutes, color="#e4ecef", height=.5,
                label="Séquences déposées")
    droite.barh(y, effectives, color=APPUI, height=.5,
                label="Observations effectives")
    for position, (b, e) in enumerate(zip(brutes, effectives)):
        droite.text(b + max(brutes) * .02, position,
                    f"{e:.0f} sur {b}".replace(".", ","), va="center",
                    fontsize=10, color=ENCRE, fontweight="bold")
    droite.set_yticks(y, familles)
    droite.invert_yaxis()
    droite.set_xlim(0, max(brutes) * 1.25)
    droite.set_xlabel("Nombre d’observations")
    droite.legend(frameon=False, loc="lower right", fontsize=9)
    droite.xaxis.grid(True, color=TRAIT)
    droite.set_axisbelow(True)
    droite.set_title("Séquences déposées et observations effectives",
                     loc="left",
                     color=ENCRE, fontweight="bold", fontsize=11)
    figure_.suptitle(
        "Redondance des dépôts : concordance de variante au sein d’un lot "
        "et nombre effectif d’observations indépendantes",
        fontsize=11.5, color=ENCRE, x=0.008, ha="left")
    analyse.enregistrer(figure_, "fig_grappes.png")


def main():
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--tirages", type=int, default=20000)
    arguments = analyseur.parse_args()

    lignes = jeu()
    for ligne in lignes:
        ligne["region_oms_origine"] = ligne["region_oms"]
    bilan = {"tirages": arguments.tirages, "familles": {}}
    for famille, variantes in VARIANTES:
        sous = [l for l in lignes if l["famille"] == famille]
        intra, paires_intra = concordance(sous, True)
        global_, paires_total = concordance(sous, False)
        bloc = {
            "sequences": len(sous),
            "lots": len({l["lot"] for l in sous}),
            "concordance_intra_lot_pct": round(intra, 1),
            "paires_intra_lot": paires_intra,
            "concordance_au_hasard_pct": round(global_, 1),
            "paires_totales": paires_total,
            "effet_de_grappe": effet_de_grappe(sous),
            "test_par_permutation_des_lots": permutation_par_lot(
                sous, variantes, arguments.tirages),
        }
        bilan["familles"][famille] = bloc
        print(f"\n{famille}")
        print(json.dumps(bloc, ensure_ascii=False, indent=2))

    (RESULTATS / "robustesse_lots.json").write_text(
        json.dumps(bilan, ensure_ascii=False, indent=2), encoding="utf-8")
    figure(bilan)


if __name__ == "__main__":
    main()
