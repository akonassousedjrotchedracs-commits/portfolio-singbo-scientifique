#!/usr/bin/env python3
"""Evaluabilite du PAN-RAM Benin 2019-2024 : figures et synthese.

Evaluer un plan, c'est comparer ce qu'il annonce a ce qu'il obtient. Encore
faut-il que le plan dise ce qu'il vise, en quelle quantite et a partir de
quel point de depart. Ce script mesure dans quelle mesure le PAN-RAM du
Benin le dit, a partir du depouillement produit par curate.py, et produit la
grille d'indicateurs qui permettrait de le dire.

Il ecrit :
  - results/synthese.json           les grandeurs rapportees dans la page
  - results/grille_indicateurs.csv  la grille proposee
  - results/fig_*.png               quatre figures

Usage :
    python3 -I scripts/analyse.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gabarit as G  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
RESULTATS = RACINE / "results"

ENCRE = "#15303c"
ACCENT = "#0b6b5e"
ALERTE = "#b3261e"
GRIS = "#8a9199"
SABLE = "#c8a44b"

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "font.size": 9,
    "axes.edgecolor": "#c8d0d4", "axes.labelcolor": ENCRE,
    "text.color": ENCRE, "xtick.color": ENCRE, "ytick.color": ENCRE,
    "axes.titlesize": 11, "axes.titleweight": "bold",
    "figure.facecolor": "white", "savefig.bbox": "tight",
})


def lire_csv(nom: str) -> list[dict]:
    with (DATA / nom).open(encoding="utf-8") as flux:
        return list(csv.DictReader(flux))


def lire_json(nom: str) -> dict:
    return json.loads((DATA / nom).read_text(encoding="utf-8"))


def milliards(milliers: float) -> float:
    """Convertit des milliers de francs CFA en milliards."""
    return milliers / 1_000_000


def fr(valeur: float, decimales: int = 2, signe: bool = False) -> str:
    """Écrit un nombre à la française, virgule décimale comprise."""
    forme = f"{{:{'+' if signe else ''}.{decimales}f}}".format(valeur)
    return forme.replace(".", ",")


# --------------------------------------------------------------------------
# Figure 1 : architecture et budget du plan
# --------------------------------------------------------------------------

def figure_architecture(controles: dict, activites: list[dict]) -> None:
    axes_ordre = sorted(G.AXES)
    nombre = Counter(a["axe"] for a in activites)
    budget = controles["budget_par_axe_activites"]
    synthese = G.BUDGET_SYNTHESE

    fig, (gauche, droite) = plt.subplots(
        1, 2, figsize=(11.2, 4.3), gridspec_kw={"width_ratios": [1, 1.15]})

    y = np.arange(len(axes_ordre))
    gauche.barh(y, [nombre[a] for a in axes_ordre], color=ACCENT, height=.62)
    for i, axe in enumerate(axes_ordre):
        gauche.text(nombre[axe] + 1.2, i, str(nombre[axe]), va="center",
                    fontsize=9, fontweight="bold", color=ENCRE)
    gauche.set_yticks(y)
    gauche.set_yticklabels([G.AXES_COURTS[a].replace("\n", " ")
                            for a in axes_ordre], fontsize=8.5)
    gauche.invert_yaxis()
    gauche.set_xlabel("activités budgétées")
    gauche.set_xlim(0, max(nombre.values()) * 1.18)
    gauche.set_title("Activités inscrites au plan opérationnel", loc="left")
    gauche.spines[["top", "right"]].set_visible(False)

    largeur = .36
    droite.barh(y - largeur / 2, [milliards(synthese[a]) for a in axes_ordre],
                height=largeur, color=ENCRE, label="synthèse budgétaire du plan")
    droite.barh(y + largeur / 2, [milliards(budget.get(a, 0)) for a in axes_ordre],
                height=largeur, color=SABLE, label="somme des activités relevées")
    for i, axe in enumerate(axes_ordre):
        ecart = budget.get(axe, 0) - synthese[axe]
        if ecart:
            droite.text(milliards(max(synthese[axe], budget.get(axe, 0))) + .04,
                        i, fr(milliards(ecart), 3, signe=True), va="center",
                        fontsize=8, color=ALERTE, fontweight="bold")
    droite.set_yticks(y)
    droite.set_yticklabels([f"Axe {a}" for a in axes_ordre], fontsize=8.5)
    droite.invert_yaxis()
    droite.set_xlabel("milliards de francs CFA")
    droite.set_xlim(0, milliards(max(synthese.values())) * 1.3)
    droite.set_title("Budget annoncé et budget retrouvé", loc="left")
    droite.legend(loc="upper center", bbox_to_anchor=(.5, -.18), ncol=2,
                  frameon=False, fontsize=8)
    droite.spines[["top", "right"]].set_visible(False)

    fig.suptitle(
        "Architecture du PAN-RAM Bénin 2019-2024 : "
        f"{controles['activites']} activités, "
        f"{fr(milliards(controles['budget_total_activites']))} milliards "
        "de francs CFA retrouvés",
        fontsize=11.5, fontweight="bold", color=ENCRE, x=.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, .93))
    fig.savefig(RESULTATS / "fig_architecture_budget.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# Figure 2 : evaluabilite des indicateurs
# --------------------------------------------------------------------------

def figure_evaluabilite(controles: dict, suivi: list[dict]) -> None:
    familles = ["proportion", "denombrement", "existence", "autre", "absent"]
    couleurs = {"proportion": ACCENT, "denombrement": SABLE,
                "existence": GRIS, "autre": "#b9c3c8", "absent": ALERTE}

    suivi_compte = controles["familles_indicateurs_suivi"]
    actes_compte = controles["familles_indicateurs_activites"]
    jeux = [("Cadre de suivi-évaluation\n(1 indicateur par intervention)",
             suivi_compte, controles["indicateurs_suivi"]),
            ("Plan opérationnel\n(1 indicateur par activité)",
             actes_compte, controles["activites"])]

    fig, (haut, bas) = plt.subplots(
        2, 1, figsize=(11.2, 5.4), gridspec_kw={"height_ratios": [1.25, 1]})

    for rang, (titre, compte, total) in enumerate(jeux):
        gauche = 0.0
        for famille in familles:
            valeur = compte.get(famille, 0)
            if not valeur:
                continue
            part = 100 * valeur / total
            haut.barh(rang, part, left=gauche, height=.52,
                      color=couleurs[famille],
                      edgecolor="white", linewidth=1.2)
            if part > 5:
                haut.text(gauche + part / 2, rang, f"{valeur}",
                          ha="center", va="center", fontsize=9.5,
                          color="white", fontweight="bold")
            gauche += part
    haut.set_yticks(range(len(jeux)))
    haut.set_yticklabels([t for t, _, _ in jeux], fontsize=8.5)
    haut.invert_yaxis()
    haut.set_xlim(0, 100)
    haut.set_xlabel("part des indicateurs (%)")
    haut.set_title("Ce que les indicateurs du plan permettent de mesurer",
                   loc="left")
    haut.spines[["top", "right", "left"]].set_visible(False)
    poignees = [plt.Rectangle((0, 0), 1, 1, color=couleurs[f])
                for f in familles]
    haut.legend(poignees, [G.LIBELLES_FAMILLES[f] for f in familles],
                loc="upper center", bbox_to_anchor=(.5, -.42), ncol=3,
                frameon=False, fontsize=8.2)

    total_suivi = controles["indicateurs_suivi"]
    criteres = [
        ("Valeur de départ renseignée", controles["indicateurs_avec_valeur"]),
        ("Cible chiffrée renseignée", controles["indicateurs_avec_reference"]),
        ("Source de vérification nommant\nun système d'information",
         total_suivi - controles["indicateurs_source_generique"]),
        ("Cible exprimable en pourcentage",
         sum(1 for s in suivi if s["cible_exprimable"] == "pourcentage")),
    ]
    y = np.arange(len(criteres))
    bas.barh(y, [total_suivi] * len(criteres), height=.55, color="#eef2f3")
    bas.barh(y, [v for _, v in criteres], height=.55,
             color=[ACCENT if v else ALERTE for _, v in criteres])
    for i, (_, valeur) in enumerate(criteres):
        bas.text(valeur + total_suivi * .012, i,
                 f"{valeur} / {total_suivi}", va="center", fontsize=9,
                 fontweight="bold", color=ALERTE if valeur == 0 else ENCRE)
    bas.set_yticks(y)
    bas.set_yticklabels([c for c, _ in criteres], fontsize=8.5)
    bas.invert_yaxis()
    bas.set_xlim(0, total_suivi)
    bas.set_xlabel(f"indicateurs du cadre de suivi-évaluation (n = {total_suivi})")
    bas.set_title("Ce qu'il faudrait pour qu'un bilan soit possible", loc="left")
    bas.spines[["top", "right", "left"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(RESULTATS / "fig_evaluabilite_indicateurs.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# Figure 3 : coherence interne
# --------------------------------------------------------------------------

def figure_coherence(controles: dict) -> None:
    total = controles["activites"]
    lignes = [
        ("Années programmées différentes\ndes années financées",
         len(controles["activites_calendrier_hors_financement"]), total),
        ("Total déclaré différent de la somme\ndes montants annuels",
         len(controles["activites_total_incoherent"]), total),
        ("Code d'activité employé\nplusieurs fois",
         sum(c["occurrences"] for c in controles["codes_repetes"]), total),
        ("Aucun calendrier et aucun budget",
         len(controles["activites_sans_budget"]), total),
        ("Aucun code d'activité",
         len(controles["activites_sans_code"]), total),
    ]
    fig, (gauche, droite) = plt.subplots(
        1, 2, figsize=(11.2, 3.9), gridspec_kw={"width_ratios": [1.25, 1]})

    y = np.arange(len(lignes))
    gauche.barh(y, [100 * n / t for _, n, t in lignes], height=.6,
                color=[ALERTE if 100 * n / t > 10 else SABLE
                       for _, n, t in lignes])
    for i, (_, n, t) in enumerate(lignes):
        gauche.text(100 * n / t + .6, i,
                    f"{n} activité{'s' if n > 1 else ''}"
                    f"  ({fr(100 * n / t, 1)} %)",
                    va="center", fontsize=8.5, color=ENCRE)
    gauche.set_yticks(y)
    gauche.set_yticklabels([libelle for libelle, _, _ in lignes], fontsize=8.2)
    gauche.invert_yaxis()
    gauche.set_xlim(0, 45)
    gauche.set_xlabel(f"part des {total} activités du plan opérationnel (%)")
    gauche.set_title("Discordances internes au plan opérationnel", loc="left")
    gauche.spines[["top", "right", "left"]].set_visible(False)

    motifs = controles["motifs_discordance_calendrier"]
    etiquettes = {
        "annees financees plus nombreuses que programmees":
            "plus d'années\nfinancées que\nprogrammées",
        "annees financees moins nombreuses que programmees":
            "moins d'années\nfinancées que\nprogrammées",
        "financement decale d'un an": "financement\ndécalé d'un an",
    }
    cles = list(motifs)
    droite.bar(range(len(cles)), [motifs[c] for c in cles],
               color=[ALERTE, SABLE, GRIS][:len(cles)], width=.6)
    for i, cle in enumerate(cles):
        droite.text(i, motifs[cle] + .8, str(motifs[cle]), ha="center",
                    fontsize=9.5, fontweight="bold", color=ENCRE)
    droite.set_xticks(range(len(cles)))
    droite.set_xticklabels([etiquettes.get(c, c) for c in cles], fontsize=7.4)
    droite.set_ylabel("activités")
    droite.set_ylim(0, max(motifs.values()) * 1.22)
    droite.set_title("Nature des discordances de calendrier", loc="left")
    droite.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(RESULTATS / "fig_coherence_interne.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# Figure 4 : calendrier financier et dependance exterieure
# --------------------------------------------------------------------------

def figure_financement(controles: dict) -> None:
    annees = sorted(int(a) for a in controles["budget_par_annee"])
    montants = [milliards(controles["budget_par_annee"][str(a)])
                for a in annees]
    total = sum(montants)

    fig, (gauche, droite) = plt.subplots(
        1, 2, figsize=(11.2, 3.9), gridspec_kw={"width_ratios": [1.3, 1]})

    couleurs = [ALERTE if m == min(montants) else ACCENT for m in montants]
    # Le plan ne rattache pas ses cinq annees de mise en oeuvre a des annees
    # civiles : elles sont donc designees comme il le fait, "AN1" a "AN5".
    gauche.bar([f"AN{a}" for a in annees], montants,
               color=couleurs, width=.62)
    for i, montant in enumerate(montants):
        gauche.text(i, montant + .04,
                    f"{fr(montant)}\n{fr(100 * montant / total, 0)} %",
                    ha="center", fontsize=8.5, color=ENCRE)
    gauche.set_ylabel("milliards de francs CFA")
    gauche.set_ylim(0, max(montants) * 1.3)
    gauche.set_title("Répartition du coût du plan sur ses cinq années",
                     loc="left")
    gauche.spines[["top", "right"]].set_visible(False)

    combinaisons = controles["budget_par_combinaison"]
    etiquettes = {
        "BN+PTF": "Budget national\net partenaires",
        "BN+FC+PTF": "Budget national,\nfonds commun\net partenaires",
        "(non renseigne)": "Source non\nrenseignée",
    }
    cles = list(combinaisons)
    valeurs = [milliards(combinaisons[c]) for c in cles]
    somme = sum(valeurs)
    droite.bar(range(len(cles)), valeurs,
               color=[SABLE, "#d8c38a", GRIS][:len(cles)], width=.6)
    for i, valeur in enumerate(valeurs):
        droite.text(i, valeur + .08, f"{fr(100 * valeur / somme, 1)} %",
                    ha="center", fontsize=9, fontweight="bold", color=ENCRE)
    droite.set_xticks(range(len(cles)))
    droite.set_xticklabels([etiquettes.get(c, c) for c in cles], fontsize=8)
    droite.set_ylabel("milliards de francs CFA")
    droite.set_ylim(0, max(valeurs) * 1.25)
    droite.set_title("Sources de financement déclarées", loc="left")
    droite.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(RESULTATS / "fig_financement_calendrier.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# Grille proposee et synthese
# --------------------------------------------------------------------------

def ecrit_grille() -> None:
    colonnes = ["axe", "intervention", "indicateur", "numerateur",
                "denominateur", "reference", "source_reference",
                "source_donnees", "frequence"]
    chemin = RESULTATS / "grille_indicateurs.csv"
    with chemin.open("w", newline="", encoding="utf-8") as flux:
        plume = csv.DictWriter(flux, fieldnames=colonnes)
        plume.writeheader()
        plume.writerows(G.GRILLE_PROPOSEE)
    print(f"  ecrit : {chemin.relative_to(RACINE)} "
          f"({len(G.GRILLE_PROPOSEE)} indicateurs)")


def synthese(controles: dict, activites: list[dict],
             suivi: list[dict]) -> dict:
    total = controles["activites"]
    avec_ptf = sum(n for cle, n in
                   controles["financement_par_combinaison"].items()
                   if "PTF" in cle)
    annees = controles["budget_par_annee"]
    budget_total = controles["budget_total_activites"]
    return {
        "document": {
            "titre": ("Plan d'Action National multisectoriel de lutte contre "
                      "la Resistance aux Antimicrobiens en Republique du "
                      "Benin, 2019-2024"),
            "pages": 95,
            "pages_plan_operationnel": controles["pages_plan_operationnel"],
        },
        "architecture": {
            "axes": controles["axes"],
            "strategies": controles["strategies"],
            "interventions": controles["interventions_planifiees"],
            "actions": controles["actions"],
            "activites": total,
        },
        "budget": {
            "total_activites_milliers_fcfa": budget_total,
            "total_synthese_milliers_fcfa": controles["budget_total_synthese"],
            "total_resume_executif_milliers_fcfa":
                controles["budget_total_resume_executif"],
            "ecart_synthese_resume_milliers_fcfa":
                controles["ecart_synthese_resume"],
            "ecart_activites_synthese_milliers_fcfa":
                controles["ecart_activites_synthese"],
            "par_axe": controles["budget_par_axe_activites"],
            "ecarts_par_axe": controles["ecarts_par_axe"],
            "par_annee": annees,
            "part_annee_1_pourcent": round(
                100 * annees["1"] / budget_total, 1),
            "part_annee_2_pourcent": round(
                100 * annees["2"] / budget_total, 1),
        },
        "financement": {
            "combinaisons": controles["financement_par_combinaison"],
            "activites_dependant_de_partenaires": avec_ptf,
            "part_activites_dependant_de_partenaires_pourcent": round(
                100 * avec_ptf / total, 1),
            "activites_sans_source_declaree":
                controles["financement_par_combinaison"].get(
                    "(non renseigne)", 0),
        },
        "pilotage": {
            "entites_responsables_distinctes": len(controles["responsables"]),
            "premiere_entite": next(iter(controles["responsables"])),
            "activites_premiere_entite": next(
                iter(controles["responsables"].values())),
            "part_premiere_entite_pourcent": round(
                100 * next(iter(controles["responsables"].values())) / total, 1),
            "activites_sans_responsable":
                controles["responsables"].get("(non renseigne)", 0),
        },
        "suivi_evaluation": {
            "indicateurs": controles["indicateurs_suivi"],
            "interventions": controles["interventions_planifiees"],
            "interventions_sans_indicateur":
                controles["interventions_sans_indicateur"],
            "avec_valeur_de_depart": controles["indicateurs_avec_valeur"],
            "avec_cible": controles["indicateurs_avec_reference"],
            "source_generique": controles["indicateurs_source_generique"],
            "composites": controles["indicateurs_composites"],
            "familles": controles["familles_indicateurs_suivi"],
            "cibles_exprimables": dict(
                Counter(s["cible_exprimable"] for s in suivi).most_common()),
        },
        "indicateurs_activites": {
            "familles": controles["familles_indicateurs_activites"],
            "sans_indicateur":
                controles["familles_indicateurs_activites"].get("absent", 0),
            "part_sans_indicateur_pourcent": round(
                100 * controles["familles_indicateurs_activites"].get(
                    "absent", 0) / total, 1),
        },
        "coherence_interne": {
            "calendrier_hors_financement": len(
                controles["activites_calendrier_hors_financement"]),
            "part_calendrier_hors_financement_pourcent": round(
                100 * len(controles["activites_calendrier_hors_financement"])
                / total, 1),
            "motifs": controles["motifs_discordance_calendrier"],
            "total_incoherent": len(controles["activites_total_incoherent"]),
            "detail_total_incoherent":
                controles["activites_total_incoherent"],
            "codes_repetes": controles["codes_repetes"],
            "activites_sans_code": controles["activites_sans_code"],
            "activites_sans_budget": controles["activites_sans_budget"],
        },
        "references_disponibles": G.REFERENCES_DISPONIBLES,
        "grille_proposee": {
            "indicateurs": len(G.GRILLE_PROPOSEE),
            "avec_reference_tiree_du_plan": sum(
                1 for g in G.GRILLE_PROPOSEE if g["source_reference"]),
        },
    }


def main() -> int:
    RESULTATS.mkdir(parents=True, exist_ok=True)
    controles = lire_json("controles.json")
    activites = lire_csv("activites.csv")
    suivi = lire_csv("indicateurs_suivi.csv")
    print("Figures :")
    figure_architecture(controles, activites)
    figure_evaluabilite(controles, suivi)
    figure_coherence(controles)
    figure_financement(controles)
    for nom in sorted(p.name for p in RESULTATS.glob("fig_*.png")):
        print(f"  ecrit : results/{nom}")
    ecrit_grille()
    bilan = synthese(controles, activites, suivi)
    chemin = RESULTATS / "synthese.json"
    chemin.write_text(json.dumps(bilan, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"  ecrit : {chemin.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
