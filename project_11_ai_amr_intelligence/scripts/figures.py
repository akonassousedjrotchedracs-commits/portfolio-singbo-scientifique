"""Figures de la fiche : ce que retire chaque niveau d'exigence a l'evaluation.

Produit une seule figure, celle qui porte le resultat central du projet : la
performance mesuree sous trois protocoles de plus en plus severes, pour les
trois carbapenemes dont l'effectif le permet.

Les valeurs sont lues dans les rapports JSON produits par pilier1_ml.py. Rien
n'est saisi a la main ici.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RACINE = Path(__file__).resolve().parent.parent
RESULTATS = RACINE / "results"

ENCRE = "#153b52"
TURQUOISE = "#087e8b"
TURQUOISE_PALE = "#39b5c0"
GRIS = "#59686e"
TRAME = "#d7e1e4"
ALERTE = "#c0392b"

ANTIBIOTIQUES = (("ertapenem", "Ertapénème"),
                 ("meropenem", "Méropénème"),
                 ("imipenem", "Imipénème"))
MODELE = "XGBoost"


def pire_clone(rapport: dict) -> tuple[float, str] | tuple[None, None]:
    """Le clone interpretable ou la prediction est la plus faible.

    Les clones dont la classe minoritaire compte moins de vingt isolats sont
    ecartes en amont par pilier1_ml.py, qui pose auc_interpretable a False.
    Une aire sous la courbe calculee sur deux ou cinq cas ne se commente pas.
    """
    retenus = [h for h in rapport["hors_clone"] if h["auc_interpretable"]]
    if not retenus:
        return None, None
    pire = min(retenus, key=lambda h: h["modeles"][MODELE]["roc_auc"])
    return pire["modeles"][MODELE]["roc_auc"], pire["clone"]


def figure_regimes(ax=None) -> None:
    """Trois protocoles sur la meme cible : resistance au meropeneme.

    La figure du pilier 1 comparait deux decoupages. Celle-ci en ajoute un
    troisieme, le groupement par lot de soumission, et montre qu'il retire
    bien davantage que le groupement par lignee clonale.
    """
    chemin = RESULTATS / "pilier5_metadonnees.json"
    if not chemin.exists():
        print("  absent, figure des regimes ignoree : pilier5_metadonnees.json")
        return
    r = json.loads(chemin.read_text(encoding="utf-8"))

    regimes = [("aleatoire", "Aléatoire"),
               ("groupe_par_mlst", "Groupé par\nlignée clonale"),
               ("groupe_par_lot", "Groupé par\nlot de soumission")]
    modeles = [("Regression logistique", "Régression logistique", TURQUOISE_PALE),
               ("Foret aleatoire", "Forêt aléatoire", TURQUOISE),
               ("XGBoost", "Gradient boosté", ENCRE)]

    x = np.arange(len(regimes))
    largeur = 0.26
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=TRAME, linewidth=0.9)

    for k, (cle, libelle, couleur) in enumerate(modeles):
        vals = [r["resistance_sous_les_trois_regimes"]["regimes"][reg]["modeles"]
                [cle]["roc_auc"]["moyenne"] for reg, _ in regimes]
        barres = ax.bar(x + (k - 1) * largeur, vals, largeur, color=couleur, label=libelle)
        for barre, v in zip(barres, vals):
            ax.text(barre.get_x() + barre.get_width() / 2, v + 0.012, f"{v:.3f}",
                    ha="center", va="bottom", fontsize=8, color=ENCRE)

    temoin = r["resistance_sous_les_trois_regimes"]["regimes"]["aleatoire"]["modeles"][
        "Hasard stratifie"]["roc_auc"]["moyenne"]
    ax.axhline(temoin, color=GRIS, linestyle="--", linewidth=1.1)
    ax.text(-0.46, temoin + 0.035, "témoin au hasard", fontsize=8, color=GRIS,
            ha="left", va="bottom")

    ax.set_xticks(x)
    ax.set_xticklabels([t for _, t in regimes], fontsize=9, color=ENCRE)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Aire sous la courbe ROC", fontsize=9.5, color=ENCRE)
    ax.set_title("Grouper par lot de soumission retire plus que grouper par clone",
                 fontsize=11.5, color=ENCRE, pad=12)
    ax.tick_params(colors=GRIS, labelsize=9)
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(TRAME)
    ax.legend(fontsize=8.5, frameon=False, labelcolor=ENCRE, ncol=3,
              loc="upper center", bbox_to_anchor=(0.5, -0.13),
              columnspacing=1.4, handlelength=1.5)

    sortie = RESULTATS / "fig_regimes_de_groupement.png"
    fig.savefig(sortie, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  ecrit : {sortie.relative_to(RACINE)}")


def main() -> None:
    noms, alea, groupe, clone, etiquettes = [], [], [], [], []
    for cle, libelle in ANTIBIOTIQUES:
        chemin = RESULTATS / f"pilier1_{cle}.json"
        if not chemin.exists():
            print(f"  absent, ignore : {chemin.name}")
            continue
        r = json.loads(chemin.read_text(encoding="utf-8"))
        # Separateur de milliers par espace insecable, comme dans les fiches.
        effectif = f"{r['n_genomes']:,}".replace(",", "\u00a0")
        noms.append(f"{libelle}\n(n = {effectif})")
        alea.append(r["regimes"]["aleatoire"]["modeles"][MODELE]["roc_auc"]["moyenne"])
        groupe.append(r["regimes"]["groupe_par_mlst"]["modeles"][MODELE]["roc_auc"]["moyenne"])
        v, c = pire_clone(r)
        clone.append(v if v is not None else np.nan)
        etiquettes.append(c or "")

    if not noms:
        raise SystemExit("aucun rapport de pilier 1 n'a ete trouve")

    x = np.arange(len(noms))
    largeur = 0.26
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=TRAME, linewidth=0.9)

    b1 = ax.bar(x - largeur, alea, largeur, color=TURQUOISE_PALE,
                label="Découpage aléatoire")
    b2 = ax.bar(x, groupe, largeur, color=TURQUOISE,
                label="Découpage groupé par lignée clonale")
    b3 = ax.bar(x + largeur, clone, largeur, color=ALERTE,
                label="Apprentissage hors d’une lignée, test sur elle seule")

    for barres, valeurs in ((b1, alea), (b2, groupe), (b3, clone)):
        for barre, v in zip(barres, valeurs):
            if np.isnan(v):
                continue
            ax.text(barre.get_x() + barre.get_width() / 2, v + 0.012, f"{v:.3f}",
                    ha="center", va="bottom", fontsize=8, color=ENCRE)

    for xi, c, v in zip(x, etiquettes, clone):
        if c and not np.isnan(v):
            ax.text(xi + largeur, v / 2, c, ha="center", va="center",
                    fontsize=7.5, color="white", fontweight="bold")

    ax.axhline(0.5, color=GRIS, linestyle="--", linewidth=1.1)
    ax.text(-0.44, 0.515, "hasard", fontsize=8, color=GRIS, ha="left")

    ax.set_xticks(x)
    ax.set_xticklabels(noms, fontsize=9, color=ENCRE)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Aire sous la courbe ROC", fontsize=9.5, color=ENCRE)
    ax.set_title("La performance dépend du protocole d’évaluation, pas du modèle",
                 fontsize=11.5, color=ENCRE, pad=12)
    ax.tick_params(colors=GRIS, labelsize=9)
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(TRAME)
    # La legende passe sous l'axe : au-dessus des barres elle recouvrait le
    # nom du clone porte par la troisieme serie.
    ax.legend(fontsize=8.5, frameon=False, labelcolor=ENCRE, ncol=3,
              loc="upper center", bbox_to_anchor=(0.5, -0.14),
              columnspacing=1.4, handlelength=1.5)

    sortie = RESULTATS / "fig_protocoles_evaluation.png"
    fig.savefig(sortie, dpi=160, bbox_inches="tight", facecolor="white")
    print(f"  ecrit : {sortie.relative_to(RACINE)}")
    for n, a, g, c, e in zip(noms, alea, groupe, clone, etiquettes):
        libelle = n.split("\n")[0]
        print(f"    {libelle:12s} aleatoire {a:.4f} · groupe {g:.4f} · "
              f"hors clone {c:.4f} ({e})")


if __name__ == "__main__":
    main()
    figure_regimes()
