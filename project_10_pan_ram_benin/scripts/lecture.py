#!/usr/bin/env python3
"""Lecture geometrique des tableaux du PAN-RAM Benin 2019-2024.

Les deux tableaux depouilles sont des tableaux Word exportes en PDF : leurs
bordures et leurs fonds de cellule sont dessines comme des rectangles, et non
comme des traits. Le moteur de tableaux generique de pdfplumber s'y trompe,
car le nombre de colonnes qu'il detecte varie d'une page a l'autre selon les
fusions de cellules.

La lecture retenue est donc entierement explicite :

  - les colonnes sont fixees une fois pour toutes par le gabarit du tableau,
    releve sur les bordures et exprime en points PostScript (gabarit.py) ;
  - les lignes sont deduites des rectangles de la page : un separateur de
    ligne est une abscisse ou des rectangles se succedent sur plus de 600
    points de large, soit les trois quarts de la largeur du tableau.

Ce choix rend la lecture reproductible et verifiable : toute cellule peut
etre retrouvee sur la page du PDF a partir de ses coordonnees.
"""

from __future__ import annotations

import re
from collections import defaultdict

# Un separateur de ligne se reconnait a ce que des rectangles se succedent,
# a la meme hauteur, sur presque toute la largeur du tableau. Les fonds de
# cellule dessines ligne de texte par ligne de texte couvrent, eux, une
# largeur sensiblement plus faible : sur le tableau operationnel, 773 points
# pour un vrai separateur contre au plus 717 pour un fond de cellule. Le
# seuil est passe en parametre parce que les deux tableaux du plan n'ont pas
# la meme largeur.
TOLERANCE_REGROUPEMENT = 2.0  # points, regroupement des rectangles colineaires
TOLERANCE_FUSION = 5.0        # points, fusion de deux separateurs voisins
BAS_DU_TABLEAU = 508.0        # points : au-dela commence le pied de page


def propre(cellule: str | None) -> str:
    """Normalise une cellule : espaces reduits, retours a la ligne effaces."""
    return re.sub(r"\s+", " ", (cellule or "").replace("\n", " ")).strip()


def _couverture(segments: list[tuple[float, float]]) -> float:
    """Largeur totale couverte par des segments, chevauchements deduits."""
    total, fin = 0.0, None
    for debut, bout in sorted(segments):
        if fin is None or debut > fin:
            total += bout - debut
            fin = bout
        elif bout > fin:
            total += bout - fin
            fin = bout
    return total


def separateurs_de_lignes(page, couverture_min: float) -> list[float]:
    """Hauteurs des separateurs de lignes du tableau, en points.

    Les hauteurs situees sous BAS_DU_TABLEAU sont ecartees : c'est la zone du
    pied de page, dont le filet horizontal couvre presque la meme largeur
    qu'un separateur de ligne.
    """
    par_hauteur: dict[float, list[tuple[float, float]]] = defaultdict(list)
    for rect in page.rects:
        cle = round(rect["top"] / TOLERANCE_REGROUPEMENT) * TOLERANCE_REGROUPEMENT
        par_hauteur[cle].append((rect["x0"], rect["x1"]))
        cle_bas = round(rect["bottom"] / TOLERANCE_REGROUPEMENT) * TOLERANCE_REGROUPEMENT
        par_hauteur[cle_bas].append((rect["x0"], rect["x1"]))
    retenues = sorted(h for h, s in par_hauteur.items()
                      if h <= BAS_DU_TABLEAU and _couverture(s) >= couverture_min)
    fusionnees: list[float] = []
    for hauteur in retenues:
        if fusionnees and hauteur - fusionnees[-1] <= TOLERANCE_FUSION:
            continue
        fusionnees.append(hauteur)
    if not fusionnees:
        return []
    # La derniere ligne d'une page est fermee par la bordure inferieure du
    # tableau, qui ne couvre pas toujours toute la largeur quand le tableau
    # se poursuit sur la page suivante. Sans ce rattrapage, la derniere
    # activite de chaque page serait perdue.
    bas = [r["bottom"] for r in page.rects if r["bottom"] <= BAS_DU_TABLEAU]
    if bas and max(bas) - fusionnees[-1] > TOLERANCE_FUSION:
        fusionnees.append(max(bas))
    haut = [r["top"] for r in page.rects if r["top"] <= BAS_DU_TABLEAU]
    if haut and fusionnees[0] - min(haut) > TOLERANCE_FUSION:
        fusionnees.insert(0, min(haut))
    return fusionnees


def lignes_de_page(page, grille, couverture_min: float) -> list[dict[str, str]]:
    """Lignes de la page lues sur la grille donnee.

    La grille est une liste (nom, borne gauche, borne droite) en points.
    Retourne une liste de dictionnaires dont les cles sont les noms de
    colonne du gabarit.
    """
    horizontales = separateurs_de_lignes(page, couverture_min)
    if len(horizontales) < 2:
        return []
    verticales = [borne for _, borne, _ in grille] + [grille[-1][2]]
    noms = [nom for nom, _, _ in grille]
    tableau = page.extract_table({
        "vertical_strategy": "explicit",
        "explicit_vertical_lines": verticales,
        "horizontal_strategy": "explicit",
        "explicit_horizontal_lines": horizontales,
    })
    if not tableau:
        return []
    return [dict(zip(noms, [propre(c) for c in ligne])) for ligne in tableau]
