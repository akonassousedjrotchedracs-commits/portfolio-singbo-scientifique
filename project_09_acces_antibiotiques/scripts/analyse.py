#!/usr/bin/env python3
"""Confronte le besoin thérapeutique documenté à la disponibilité réelle.

Le besoin vient de la littérature de traitement (fichier panel.py) : pour chaque
phénotype de résistance, les molécules que la prise en charge exige. La
disponibilité vient de deux sources indépendantes : les listes nationales de
médicaments essentiels, qui gouvernent l'approvisionnement public, et le
registre nigérian des autorisations de mise sur le marché, qui décrit l'offre
du plus grand marché pharmaceutique de la région.

Une molécule absente des deux n'est pas difficile à obtenir : elle n'existe pas
dans le circuit légal.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import MOLECULES, PHENOTYPES, PRESSION_SELECTION, PREMIERE_LIGNE

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
RESULTATS = RACINE / "results"

ENCRE = "#15303c"
ACCENT = "#0b6b5e"
ALERTE = "#b3261e"
GRIS = "#8a9199"

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "font.size": 9,
    "axes.edgecolor": "#c8d0d4", "axes.labelcolor": ENCRE,
    "text.color": ENCRE, "xtick.color": ENCRE, "ytick.color": ENCRE,
    "axes.titlesize": 11, "axes.titleweight": "bold",
    "figure.facecolor": "white", "savefig.bbox": "tight",
})


def lire(nom: str) -> list[dict]:
    with (DATA / nom).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


# --- Construction de la matrice -----------------------------------------

def matrice() -> tuple[list[str], dict, dict]:
    presence = lire("presence_lnme.csv")
    pays, meta = [], {}
    for r in presence:
        if r["pays"] not in meta:
            pays.append(r["pays"])
            meta[r["pays"]] = {
                "annee": int(r["annee_liste"]),
                "origine": r["origine_texte"],
                "exploitable": r["exploitable"] == "1",
                "perimetre_restreint": r["perimetre_restreint"] == "1",
            }
    etat = {(r["pays"], r["molecule"]): (
        "inscrite" if r["inscrite"] == "1"
        else "tuberculose" if r["tuberculose_seulement"] == "1"
        else "mention" if r["mention_sans_inscription"] == "1"
        else "absente") for r in presence}
    retenus = [p for p in pays if meta[p]["exploitable"]]
    return retenus, meta, etat


def couverture(pays: list[str], etat: dict) -> list[dict]:
    """Part des molécules exigées par chaque phénotype qui sont inscrites."""
    lignes = []
    for phenotype in PHENOTYPES:
        for p in pays:
            requis = phenotype["requis"]
            presents = [m for m in requis if etat[(p, m)] == "inscrite"]
            utiles = [m for m in phenotype["utiles"] if etat[(p, m)] == "inscrite"]
            lignes.append({
                "phenotype": phenotype["code"],
                "pays": p,
                "requis_total": len(requis),
                "requis_inscrits": len(presents),
                "appoints_inscrits": len(utiles),
                "statut": ("couvert" if len(presents) == len(requis)
                           else "partiel" if presents
                           else "sans appoint" if not utiles
                           else "appoint seul"),
                "molecules_manquantes": " ; ".join(m for m in requis
                                                   if etat[(p, m)] != "inscrite"),
            })
    return lignes


# --- Figures -------------------------------------------------------------

GROUPES = [
    ("Première ligne", PREMIERE_LIGNE),
    ("Large spectre", PRESSION_SELECTION),
    ("Recours · BLSE", ["méropénème", "imipénème", "ertapénème",
                                 "pipéracilline-tazobactam", "amikacine",
                                 "fosfomycine", "témocilline"]),
    ("Recours · carbapénémases", ["ceftazidime-avibactam", "aztréonam",
                                           "céfidérocol", "ceftolozane-tazobactam",
                                           "colistine", "polymyxine B",
                                           "tigécycline", "ampicilline-sulbactam"]),
    ("Recours · Gram positif", ["vancomycine", "téicoplanine",
                                         "linézolide", "daptomycine"]),
]
CODES = {"inscrite": 3, "tuberculose": 2, "mention": 1, "absente": 0}


def figure_matrice(pays: list[str], meta: dict, etat: dict) -> None:
    molecules = [m for _, g in GROUPES for m in g]
    grille = np.array([[CODES[etat[(p, m)]] for p in pays] for m in molecules])
    hauteur = 0.30 * len(molecules) + 2.6
    fig, ax = plt.subplots(figsize=(2.2 + 0.58 * len(pays), hauteur))
    couleurs = ListedColormap(["#f2f4f5", "#fde2c4", "#c7d9ca", ACCENT])
    ax.imshow(grille, cmap=couleurs, vmin=0, vmax=3, aspect="auto")

    ax.set_xticks(range(len(pays)))
    ax.set_xticklabels([f"{p}{' *' if meta[p]['perimetre_restreint'] else ''}"
                        f"\n{meta[p]['annee']}" for p in pays],
                       rotation=55, ha="right", fontsize=7.5)
    ax.set_yticks(range(len(molecules)))
    ax.set_yticklabels(molecules, fontsize=7.5)
    for x in range(len(pays) + 1):
        ax.axvline(x - 0.5, color="white", lw=1.1)
    for y in range(len(molecules) + 1):
        ax.axhline(y - 0.5, color="white", lw=1.1)

    debut = 0
    for titre, groupe in GROUPES:
        fin = debut + len(groupe)
        if fin < len(molecules):
            ax.axhline(fin - 0.5, color=ENCRE, lw=1.6)
        milieu = (debut + fin) / 2 - 0.5
        ax.annotate(titre, xy=(len(pays) - 0.35, milieu), xycoords="data",
                    rotation=270, va="center", ha="left", fontsize=7.5,
                    color=GRIS, fontweight="bold", annotation_clip=False)
        debut = fin
    ax.tick_params(length=0)
    legende = [plt.Rectangle((0, 0), 1, 1, fc=c) for c in
               [ACCENT, "#c7d9ca", "#fde2c4", "#f2f4f5"]]
    ax.legend(legende, ["inscrite au formulaire",
                        "inscrite au seul titre de la tuberculose",
                        "citée sans forme ni dosage", "absente"],
              loc="lower center", bbox_to_anchor=(0.5, 1.004), ncol=2,
              frameon=False, fontsize=7.5)
    ax.set_title("Molécules inscrites aux listes nationales de médicaments essentiels",
                 pad=44)
    if any(meta[p]["perimetre_restreint"] for p in pays):
        fig.text(0.5, -0.004, "* liste de niveau district, au périmètre plus "
                 "étroit qu'une liste nationale hospitalière",
                 ha="center", fontsize=7, color=GRIS)
    fig.savefig(RESULTATS / "fig_matrice_disponibilite.png")
    plt.close(fig)


def figure_contraste(pays: list[str], etat: dict) -> dict:
    """Disponibilité moyenne par catégorie : la pression contre le recours."""
    categories = [
        ("Première ligne", PREMIERE_LIGNE),
        ("Large spectre\n(sélectionne la résistance)", PRESSION_SELECTION),
        ("Recours\ncontre les BLSE", GROUPES[2][1]),
        ("Recours contre les\ncarbapénémases", GROUPES[3][1]),
    ]
    parts, details = [], {}
    for titre, groupe in categories:
        taux = [sum(1 for m in groupe if etat[(p, m)] == "inscrite") / len(groupe)
                for p in pays]
        parts.append(100 * float(np.mean(taux)))
        details[titre.replace("\n", " ")] = round(100 * float(np.mean(taux)), 1)

    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    couleurs = [GRIS, ALERTE, "#c98a2e", ENCRE]
    barres = ax.bar(range(len(parts)), parts, color=couleurs, width=0.62)
    for b, v in zip(barres, parts):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.6, f"{v:.0f} %".replace(".", ","),
                ha="center", fontsize=10, fontweight="bold")
    ax.set_xticks(range(len(parts)))
    ax.set_xticklabels([t for t, _ in categories], fontsize=8.5)
    ax.set_ylabel("part moyenne des molécules inscrites (%)")
    ax.set_ylim(0, 100)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6ebed", lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title(f"Part moyenne des molécules inscrites, par groupe d'usage\n"
                 f"moyenne sur {len(pays)} pays d'Afrique de l'Ouest", pad=12)
    fig.savefig(RESULTATS / "fig_contraste_usages.png")
    plt.close(fig)
    return details


def figure_phenotypes(pays: list[str], couv: list[dict]) -> None:
    codes = [p["code"] for p in PHENOTYPES]
    noms = {p["code"]: p["nom"] for p in PHENOTYPES}
    statuts = ["couvert", "partiel", "appoint seul", "sans appoint"]
    couleurs = {"couvert": ACCENT, "partiel": "#c98a2e",
                "appoint seul": "#e0b36a", "sans appoint": ALERTE}
    compte = {c: {s: 0 for s in statuts} for c in codes}
    for ligne in couv:
        compte[ligne["phenotype"]][ligne["statut"]] += 1

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    bas = np.zeros(len(codes))
    for s in statuts:
        valeurs = np.array([compte[c][s] for c in codes], dtype=float)
        ax.bar(range(len(codes)), valeurs, bottom=bas, color=couleurs[s],
               width=0.64, label=s)
        for i, v in enumerate(valeurs):
            if v:
                ax.text(i, bas[i] + v / 2, int(v), ha="center", va="center",
                        fontsize=8.5, color="white", fontweight="bold")
        bas += valeurs
    ax.set_xticks(range(len(codes)))
    ax.set_xticklabels([f"{c}\n" + noms[c].split()[0].lower() for c in codes],
                       fontsize=8)
    ax.set_ylabel(f"nombre de pays (sur {len(pays)})")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, ncol=4,
              loc="lower center", bbox_to_anchor=(0.5, 1.01))
    ax.set_title("Couverture du traitement exigé, par phénotype de résistance", pad=30)
    fig.savefig(RESULTATS / "fig_couverture_phenotypes.png")
    plt.close(fig)


def figure_marche_nigeria(registre: list[dict]) -> None:
    ordre = [m for _, g in GROUPES for m in g]
    par_molecule = {r["molecule"]: int(r["produits_autorises"]) for r in registre}
    valeurs = [par_molecule.get(m, 0) for m in ordre]

    fig, ax = plt.subplots(figsize=(7.6, 0.27 * len(ordre) + 1.9))
    couleurs = [ALERTE if m in PRESSION_SELECTION else
                (GRIS if m in PREMIERE_LIGNE else ENCRE) for m in ordre]
    y = np.arange(len(ordre))
    ax.barh(y, valeurs, color=couleurs, height=0.68)
    for i, v in enumerate(valeurs):
        ax.text(v + max(valeurs) * 0.012, i, str(v), va="center", fontsize=7.5,
                color=ALERTE if v == 0 else ENCRE,
                fontweight="bold" if v == 0 else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels(ordre, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("produits ayant une autorisation de mise sur le marché")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#eef2f3", lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Nigeria : offre du marché pharmaceutique, molécule par molécule",
                 pad=10)
    fig.savefig(RESULTATS / "fig_marche_nigeria.png")
    plt.close(fig)


# --- Synthèse ------------------------------------------------------------

def main() -> None:
    RESULTATS.mkdir(parents=True, exist_ok=True)
    pays, meta, etat = matrice()
    registre = lire("registre_nigeria.csv")
    sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))

    couv = couverture(pays, etat)
    figure_matrice(pays, meta, etat)
    contraste = figure_contraste(pays, etat)
    figure_phenotypes(pays, couv)
    figure_marche_nigeria(registre)

    inscrits = {m: sum(1 for p in pays if etat[(p, m)] == "inscrite")
                for m in MOLECULES}
    marche = {r["molecule"]: int(r["produits_autorises"]) for r in registre}
    introuvables = sorted(m for m in MOLECULES
                          if inscrits[m] == 0 and marche.get(m, 0) == 0)

    synthese = {
        "date_extraction": sources["date_extraction"],
        "pays_analyses": len(pays),
        "pays": pays,
        "pays_ecartes": [p for p in meta if not meta[p]["exploitable"]],
        "pays_sans_liste": sources["pays_sans_liste_trouvee"],
        "annee_mediane_listes": int(np.median([meta[p]["annee"] for p in pays])),
        "molecules_panel": len(MOLECULES),
        "inscriptions_par_molecule": inscrits,
        "marche_nigeria": marche,
        # Deux grandeurs distinctes, a ne pas confondre : la taille du registre interroge,
        # toutes classes therapeutiques confondues, et le nombre de produits retenus pour
        # les molecules du panel apres filtrage. Les effectifs de disponibilite portent sur
        # la seconde.
        "produits_dans_le_registre_toutes_classes": sources["registre_nigerian"]["produits_dans_la_base"],
        "produits_retenus_pour_le_panel": sum(marche.values()),
        "contraste_usages": contraste,
        "introuvables_partout": introuvables,
        "couverture": couv,
    }
    (RESULTATS / "synthese.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=1), encoding="utf-8")

    with (RESULTATS / "couverture_phenotypes.csv").open(
            "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(couv[0]))
        w.writeheader()
        w.writerows(couv)

    print(f"Pays analysés : {len(pays)}  (écartés : "
          f"{', '.join(synthese['pays_ecartes']) or 'aucun'})")
    print(f"Molécules du panel : {len(MOLECULES)}")
    print("\nIntrouvables dans TOUTES les listes et sur le marché nigérian :")
    for m in introuvables:
        print(f"   {m}")
    print("\nDisponibilité moyenne par usage :")
    for k, v in contraste.items():
        print(f"   {k:<46} {str(v).replace('.', ',')} %")
    print("\nFigures et synthèse écrites dans results/")


if __name__ == "__main__":
    main()
