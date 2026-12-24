#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reprend l'analyse en levant quatre limites du premier travail.

1. L'echantillon de commodite est mesure : depots rapportes a la population.
2. Le support genetique du gene est etabli sur les enregistrements longs.
3. Les variantes sont nommees par le catalogue de reference, non par
   l'annotation des deposants.
4. L'unite d'independance devient le lot de soumission GenBank.

Lit les fichiers produits par densite.py, contexte.py, nomenclature.py,
enrichir.py et phylogenie.py. Ecrit results/synthese_approfondie.json et
trois figures.

    python3 -I scripts/approfondir.py
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import analyse

RACINE = Path(__file__).resolve().parents[1]
DATA, RESULTATS = RACINE / "data", RACINE / "results"
ENCRE, ESTOMPE, TRAIT = "#12303d", "#64757d", "#dde7ea"
PLASMIDE, CHROMOSOME, INCERTAIN = "#0b6b5e", "#c8a44b", "#aab4ba"
ALERTE = "#b3261e"
VARIANTES = [("NDM", ["NDM-1", "NDM-5"]),
             ("OXA-48-like", ["OXA-48", "OXA-181", "OXA-232"])]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": TRAIT,
    "axes.labelcolor": ENCRE, "xtick.color": ESTOMPE, "ytick.color": ESTOMPE,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 100,
})


def lire_csv(chemin):
    return list(csv.DictReader(Path(chemin).open(encoding="utf-8")))


def lire_json(chemin):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def fr(valeur, decimales=1):
    return f"{valeur:.{decimales}f}".replace(".", ",")


def jeu_enrichi():
    """Sequences des deux familles, avec nom de catalogue et lot de soumission."""
    lignes = analyse.charger()
    nomenclature = {l["accession"]: l for l in lire_csv(DATA / "nomenclature.csv")}
    contexte = {l["accession"]: l for l in lire_csv(DATA / "contexte_genetique.csv")}
    for ligne in lignes:
        n = nomenclature.get(ligne["accession"], {})
        ligne["variante_annotation"] = ligne["variante"]
        ligne["variante_catalogue"] = n.get("variante_catalogue", "")
        ligne["statut_nomenclature"] = n.get("statut", "")
        # La variante retenue est celle du catalogue quand il la nomme.
        ligne["variante"] = (ligne["variante_catalogue"]
                             or f"hors catalogue ({ligne['variante_annotation']})")
        ligne["lot_de_soumission"] = contexte.get(
            ligne["accession"], {}).get("lot_de_soumission", "")
    return lignes


def par_lot(lignes):
    """Une observation par lot de soumission et par variante.

    Les enregistrements deposes ensemble par la meme equipe, le meme jour,
    depuis la meme adresse, decrivent une seule etude : ils ne constituent pas
    autant d'observations independantes.
    """
    vus, sortie = set(), []
    for ligne in lignes:
        cle = (ligne["lot_de_soumission"] or ligne["accession"],
               ligne["variante"], ligne["region_oms"])
        if cle not in vus:
            vus.add(cle)
            sortie.append(ligne)
    return sortie


def tests_par_unite(lignes):
    """Rejoue les tests d'association aux trois unites d'independance."""
    unites = [
        ("toutes les séquences", lignes),
        ("protéotype × pays × année", analyse.deduplication(lignes)),
        ("lot de soumission", par_lot(lignes)),
    ]
    resultats = []
    for nom, jeu in unites:
        for famille, variantes in VARIANTES:
            try:
                resultat, _, _ = analyse.test_association(
                    jeu, famille, variantes, effectif_min=5)
            except ValueError as souci:
                resultat = {"famille": famille,
                            "variantes": " vs ".join(variantes),
                            "erreur": str(souci)}
            resultat["unite"] = nom
            resultat["observations_du_jeu"] = len(jeu)
            resultats.append(resultat)
    return resultats


def statistiques_alignement(chemin):
    """Colonnes variables et colonnes informatives pour la parcimonie."""
    sequences = []
    courante = []
    for ligne in Path(chemin).read_text(encoding="utf-8").splitlines():
        if ligne.startswith(">"):
            if courante:
                sequences.append("".join(courante))
            courante = []
        else:
            courante.append(ligne.strip())
    if courante:
        sequences.append("".join(courante))
    colonnes = len(sequences[0])
    variables = informatives = 0
    for i in range(colonnes):
        # Les residus ambigus (X, N, ?) ne sont pas un etat : les
        # compter ferait passer pour variable une colonne qui ne
        # porte qu'une incertitude de sequencage.
        colonne = Counter(s[i] for s in sequences if s[i] not in "-?NX")
        if len(colonne) > 1:
            variables += 1
            if sum(1 for n in colonne.values() if n >= 2) >= 2:
                informatives += 1
    return {"sequences": len(sequences), "colonnes": colonnes,
            "colonnes_variables": variables,
            "colonnes_informatives": informatives}


# --- Figures --------------------------------------------------------------

def figure_biais(densite, lignes):
    regions = sorted(densite["regions"],
                     key=lambda r: r["sequences_par_100M_habitants"] or 0)
    noms = [r["region"] for r in regions]
    valeurs = [r["sequences_par_100M_habitants"] or 0 for r in regions]
    couleurs = [ALERTE if n == "Afrique" else "#0b4f5c" for n in noms]
    figure, (gauche, droite) = plt.subplots(1, 2, figsize=(13.2, 4.3),
                                            layout="constrained")

    y = np.arange(len(noms))
    gauche.barh(y, valeurs, color=couleurs, height=.62)
    for i, v in enumerate(valeurs):
        gras = noms[i] == "Afrique"
        gauche.text(v + max(valeurs) * .02, i, fr(v, 2), va="center",
                    fontsize=9, color=ALERTE if gras else ESTOMPE,
                    fontweight="bold" if gras else "normal")
    gauche.set_yticks(y, noms)
    gauche.set_xlim(0, max(valeurs) * 1.18)
    gauche.set_xlabel("Séquences déposées pour 100 millions d’habitants")
    gauche.xaxis.grid(True, color=TRAIT)
    gauche.set_axisbelow(True)
    gauche.set_title("Séquences pour 100 millions d’habitants", loc="left",
                     color=ENCRE, fontweight="bold", fontsize=11)

    deposants = {}
    for ligne in lignes:
        if ligne["pays"] != "non renseigné":
            deposants.setdefault(ligne["region_oms"], set()).add(ligne["pays"])
    pays_total = [r["territoires"] for r in regions]
    pays_actifs = [len(deposants.get(r["region"], ())) for r in regions]
    droite.barh(y, pays_total, color="#e4ecef", height=.62)
    droite.barh(y, pays_actifs, color=couleurs, height=.62)
    for i, (total, actifs) in enumerate(zip(pays_total, pays_actifs)):
        droite.text(total + max(pays_total) * .02, i, f"{actifs} / {total}",
                    va="center", fontsize=9, color=ENCRE)
    droite.set_yticks(y, ["" for _ in noms])
    droite.set_xlim(0, max(pays_total) * 1.22)
    droite.set_xlabel("Territoires")
    from matplotlib.patches import Patch
    droite.legend(handles=[Patch(color="#e4ecef",
                                 label="Territoires de la région"),
                           Patch(color="#0b4f5c",
                                 label="Ayant déposé au moins une séquence")],
                  frameon=False, loc="upper center", ncols=2, fontsize=8.5,
                  bbox_to_anchor=(0.5, -0.17))
    droite.xaxis.grid(True, color=TRAIT)
    droite.set_axisbelow(True)
    droite.set_title("Territoires ayant déposé au moins une séquence",
                     loc="left", color=ENCRE,
                     fontweight="bold", fontsize=11)

    rapport = densite["ecart_extremes"]["rapport"]
    figure.suptitle(
        f"Densité de dépôt et couverture territoriale par région de l’OMS ; "
        f"le rapport entre régions extrêmes est de {fr(rapport, 0)} pour 1",
        fontsize=11.5, color=ENCRE, x=0.008, ha="left")
    figure.text(0.008, -0.09,
                "Composition des régions : Observatoire mondial de la santé. "
                "Population : Banque mondiale, SP.POP.TOTL.",
                fontsize=8.5, color=ESTOMPE, ha="left")
    analyse.enregistrer(figure, "fig_biais_depot.png")


def figure_contexte(contexte):
    familles = ["NDM", "OXA-48-like"]
    figure, (gauche, droite) = plt.subplots(
        1, 2, figsize=(13.2, 4.3), layout="constrained",
        gridspec_kw={"width_ratios": [1, 1.15]})

    cles = ["plasmide", "chromosome", "contig non attribue"]
    jolis = ["Plasmide", "Chromosome", "Réplicon non attribué"]
    couleurs = [PLASMIDE, CHROMOSOME, INCERTAIN]
    y = np.arange(len(familles))
    totaux = np.array([contexte["familles"][f]["enregistrements_longs"]
                       for f in familles], dtype=float)
    cumul = np.zeros(len(familles))
    for cle, joli, couleur in zip(cles, jolis, couleurs):
        brut = np.array([contexte["familles"][f]["support"].get(cle, 0)
                         for f in familles], dtype=float)
        part = 100 * brut / totaux
        gauche.barh(y, part, left=cumul, color=couleur, height=.5, label=joli)
        for i, (p, c, b) in enumerate(zip(part, cumul, brut)):
            if p >= 8:
                gauche.text(c + p / 2, i, f"{fr(p)} %\n({int(b)})",
                            ha="center", va="center", color="white",
                            fontsize=9, fontweight="bold", linespacing=1.3)
        cumul += part
    gauche.set_yticks(y, [f"{f}\n{int(t)} enregistrements"
                          for f, t in zip(familles, totaux)])
    gauche.invert_yaxis()
    gauche.set_xlim(0, 100)
    gauche.set_xlabel("Part des enregistrements longs (≥ 5 kb)")
    gauche.legend(frameon=False, loc="upper center", ncols=3, fontsize=8.5,
                  bbox_to_anchor=(0.5, -0.22))
    gauche.xaxis.grid(True, color=TRAIT)
    gauche.set_axisbelow(True)
    gauche.set_title("Réplicon porteur du gène", loc="left",
                     color=ENCRE, fontweight="bold", fontsize=11)

    especes = contexte["familles"]["NDM"]["especes_les_plus_frequentes"][:6][::-1]
    noms = [n for n, _ in especes]
    valeurs = [c for _, c in especes]
    y2 = np.arange(len(noms))
    droite.barh(y2, valeurs, color="#0b4f5c", height=.62)
    for i, v in enumerate(valeurs):
        droite.text(v + max(valeurs) * .02, i, str(v), va="center",
                    fontsize=9, color=ESTOMPE)
    droite.set_yticks(y2, noms, fontstyle="italic")
    droite.set_xlim(0, max(valeurs) * 1.14)
    droite.set_xlabel("Enregistrements longs portant blaNDM")
    droite.xaxis.grid(True, color=TRAIT)
    droite.set_axisbelow(True)
    especes_total = contexte["familles"]["NDM"]["especes_distinctes"]
    droite.set_title(f"Espèces hôtes les plus fréquentes de blaNDM "
                      f"({especes_total} espèces au total)",
                     loc="left", color=ENCRE, fontweight="bold", fontsize=11)

    part = contexte["familles"]["NDM"]["part_plasmide_parmi_attribues_pct"]
    figure.suptitle(
        f"Réplicon porteur et spectre d’hôtes ; parmi les réplicons "
        f"identifiés, {fr(part, 0)} % des blaNDM sont plasmidiques",
        fontsize=11.5, color=ENCRE, x=0.008, ha="left")
    analyse.enregistrer(figure, "fig_contexte_genetique.png")


def figure_robustesse(tests, phylogenie):
    figure, (gauche, droite) = plt.subplots(1, 2, figsize=(13.2, 4.6),
                                            layout="constrained")

    unites = ["toutes les séquences", "protéotype × pays × année",
              "lot de soumission"]
    etiquettes = ["Toutes les\nséquences", "Protéotype ×\npays × année",
                  "Lot de\nsoumission"]
    largeur = .35
    x = np.arange(len(unites))
    for rang, (famille, couleur) in enumerate(
            [("NDM", "#0b4f5c"), ("OXA-48-like", "#39b5c0")]):
        hauteurs, notes = [], []
        for unite in unites:
            t = next((t for t in tests if t["unite"] == unite
                      and t["famille"] == famille), None)
            v = t.get("v_cramer") if t else None
            hauteurs.append(v if isinstance(v, (int, float)) else 0)
            if t and isinstance(t.get("p"), float):
                notes.append(("p < 0,001" if t["p"] < 0.001
                              else "p = " + fr(t["p"], 3))
                             + f"\nn = {t['sequences']}")
            else:
                notes.append("test\nimpossible")
        barres = gauche.bar(x + (rang - .5) * largeur, hauteurs, largeur,
                            color=couleur, label=famille)
        for barre, note in zip(barres, notes):
            gauche.text(barre.get_x() + barre.get_width() / 2,
                        barre.get_height() + .03, note, ha="center",
                        fontsize=8, color=ESTOMPE, linespacing=1.3)
    gauche.axhline(0, color=TRAIT)
    gauche.set_xticks(x, etiquettes, fontsize=9)
    gauche.set_ylabel("V de Cramér")
    gauche.set_ylim(0, 1.3)
    gauche.set_yticks([0, .2, .4, .6, .8, 1.0])
    gauche.yaxis.grid(True, color=TRAIT)
    gauche.set_axisbelow(True)
    gauche.legend(frameon=False, fontsize=9, loc="upper left")
    gauche.set_title("Taille de l’association selon l’unité d’indépendance",
                     loc="left", color=ENCRE, fontweight="bold", fontsize=11)

    familles = list(phylogenie["familles"])
    y = np.arange(len(familles))
    internes = [phylogenie["familles"][f]["branches_internes"]
                for f in familles]
    soutenues = [phylogenie["familles"][f]["branches_soutenues_70"]
                 for f in familles]
    droite.barh(y, internes, color=INCERTAIN, height=.5,
                label="Branches internes")
    droite.barh(y, soutenues, color=ALERTE, height=.5, label="Soutien ≥ 70 %")
    for i, (total, bonnes) in enumerate(zip(internes, soutenues)):
        droite.text(total + max(internes) * .03, i, f"{bonnes} sur {total}",
                    va="center", fontsize=10, color=ENCRE, fontweight="bold")
    droite.set_yticks(y, [f"{f}\n{phylogenie['familles'][f]['proteines']} "
                          "protéines" for f in familles])
    droite.invert_yaxis()
    droite.set_xlim(0, max(internes) * 1.3)
    droite.set_xlabel("Branches de l’arbre de maximum de vraisemblance "
                      "(LG + Γ)")
    droite.legend(frameon=False, loc="lower right", fontsize=9)
    droite.xaxis.grid(True, color=TRAIT)
    droite.set_axisbelow(True)
    droite.set_title(f"Soutien des branches, {phylogenie['replicats']} "
                     "rééchantillonnages", loc="left", color=ENCRE,
                     fontweight="bold", fontsize=11)

    figure.suptitle(
        "Robustesse : taille de l’association selon l’unité comptée, et "
        "soutien des branches de l’arbre", fontsize=11.5, color=ENCRE, x=0.008, ha="left")
    analyse.enregistrer(figure, "fig_robustesse.png")


def main():
    lignes = jeu_enrichi()
    densite = lire_json(RESULTATS / "densite_depots.json")
    contexte = lire_json(DATA / "contexte_long.json")
    nomenclature = lire_json(DATA / "nomenclature.json")
    phylogenie = lire_json(RESULTATS / "phylogenie.json")
    enrichissement = lire_json(DATA / "enrichissement.json")

    tests = tests_par_unite(lignes)
    for t in tests:
        p = t.get("p")
        print(f"  {t['unite']:<26} {t['famille']:<12} "
              f"n = {t.get('sequences', 0):4} "
              f"V = {t.get('v_cramer', '—')} "
              f"p = {p:.3g}" if isinstance(p, float) else
              f"  {t['unite']:<26} {t['famille']:<12} test impossible")

    alignements = {
        famille: statistiques_alignement(
            RESULTATS / f"alignement_ml_{famille.replace('-', '_')}.fasta")
        for famille in ("NDM", "OXA_48_like")}

    figure_biais(densite, lignes)
    figure_contexte(contexte)
    figure_robustesse(tests, phylogenie)

    with (RESULTATS / "tests_par_unite.csv").open(
            "w", encoding="utf-8", newline="") as fichier:
        champs = ["unite", "observations_du_jeu", "famille", "variantes",
                  "regions_testees", "regions_regroupees", "sequences",
                  "khi2", "ddl", "p", "p_permutation", "v_cramer",
                  "effectifs_attendus_sous_5"]
        ecrivain = csv.DictWriter(fichier, fieldnames=champs,
                                  extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(tests)

    synthese = {
        "sequences": len(lignes),
        "lots_de_soumission": enrichissement["lots_de_soumission_distincts"],
        "observations_par_lot": len(par_lot(lignes)),
        "observations_par_proteotype_pays_annee": len(
            analyse.deduplication(lignes)),
        "densite_depots": densite["ecart_extremes"],
        "densite_par_region": densite["regions"],
        "contexte_genetique": contexte["familles"],
        "contexte_du_jeu_principal": {
            "enregistrements": enrichissement["enregistrements"],
            "support_non_precise": enrichissement["support"]["non precise"],
            "avec_biosample": enrichissement["avec_biosample"],
            "avec_bioproject": enrichissement["avec_bioproject"],
        },
        "nomenclature": {
            "catalogue": nomenclature["catalogue"],
            "accord_par_enregistrement": nomenclature["accord_par_enregistrement"],
            "part_concordante_pct": nomenclature["part_concordante_pct"],
            "corrections": nomenclature["corrections"],
            "candidats_complets_hors_catalogue": [
                c for c in nomenclature["candidats_hors_catalogue"]
                if c["proteine_complete"] == "oui"],
        },
        "phylogenie": phylogenie,
        "alignements": alignements,
        "tests_par_unite": tests,
    }
    (RESULTATS / "synthese_approfondie.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nsynthese_approfondie.json écrit")


if __name__ == "__main__":
    main()
