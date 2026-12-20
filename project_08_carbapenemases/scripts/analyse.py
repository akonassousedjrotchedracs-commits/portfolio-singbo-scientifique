"""Phylogénie et analyse statistique des deux familles de carbapénémases.

Usage : python scripts/analyse.py
Lit data/sequences_curees.csv et data/proteines_*.fasta.
Écrit les tableaux et figures dans results/.

Nécessite MAFFT (apt-get install mafft) pour l'alignement.
"""
import collections
import csv
import json
import math
import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from Bio import AlignIO, Phylo
from Bio.Phylo.TreeConstruction import DistanceMatrix, DistanceTreeConstructor
from scipy import stats

RACINE = Path(__file__).resolve().parents[1]
DATA, RESULTATS = RACINE / "data", RACINE / "results"

ENCRE, ESTOMPE, TRAIT = "#12303d", "#64757d", "#dde7ea"
COULEURS = {"NDM-1": "#c0392b", "NDM-5": "#087e8b", "NDM-7": "#e0a526",
            "OXA-48": "#c0392b", "OXA-181": "#087e8b", "OXA-232": "#2f8f5b"}
ORDRE_REGIONS = ["Afrique", "Amériques", "Méditerranée orientale", "Europe",
                 "Asie du Sud-Est", "Pacifique occidental"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": TRAIT,
    "axes.labelcolor": ENCRE, "xtick.color": ESTOMPE, "ytick.color": ESTOMPE,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 100,
})


def charger():
    with (DATA / "sequences_curees.csv").open(encoding="utf-8") as fichier:
        lignes = list(csv.DictReader(fichier))
    return [l for l in lignes if l["famille"] != "hors périmètre"]


def enregistrer(figure, nom):
    figure.savefig(RESULTATS / nom, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print("écrit", nom)


def v_de_cramer(tableau):
    """Taille d'effet d'une association, entre 0 (aucune) et 1 (totale)."""
    khi2 = stats.chi2_contingency(tableau)[0]
    n = tableau.sum()
    return math.sqrt(khi2 / (n * (min(tableau.shape) - 1)))


def tableau_variante_region(lignes, famille, variantes):
    """Table de contingence variantes x régions, limitée aux régions renseignées."""
    regions = [r for r in ORDRE_REGIONS
               if any(l["region_oms"] == r and l["variante"] in variantes
                      for l in lignes if l["famille"] == famille)]
    compte = collections.Counter(
        (l["region_oms"], l["variante"]) for l in lignes
        if l["famille"] == famille and l["variante"] in variantes)
    tableau = np.array([[compte[(r, v)] for v in variantes] for r in regions])
    return regions, tableau


def p_permutation(tableau, tirages=10000, graine=2027):
    """Probabilité critique obtenue en rebattant les étiquettes de région.

    Le khi-deux suppose des effectifs attendus suffisants, ce que de petits
    échantillons ne garantissent pas. Rebattre les étiquettes au hasard donne
    une référence valable quels que soient les effectifs.
    """
    observe = stats.chi2_contingency(tableau)[0]
    lignes_plates = np.repeat(np.arange(tableau.shape[0]), tableau.sum(axis=1))
    colonnes_plates = np.repeat(np.arange(tableau.shape[1]), tableau.sum(axis=0))
    generateur = np.random.default_rng(graine)
    au_moins_aussi_extreme = 0
    for _ in range(tirages):
        melange = generateur.permutation(colonnes_plates)
        simule = np.zeros_like(tableau)
        np.add.at(simule, (lignes_plates, melange), 1)
        try:
            if stats.chi2_contingency(simule)[0] >= observe - 1e-9:
                au_moins_aussi_extreme += 1
        except ValueError:
            au_moins_aussi_extreme += 1
    return (au_moins_aussi_extreme + 1) / (tirages + 1)


def test_association(lignes, famille, variantes, effectif_min=10, tirages=10000):
    """Teste l'indépendance entre variante et région de l'OMS.

    Les régions trop peu représentées sont réunies sous « autres régions »
    plutôt qu'écartées : les écarter reviendrait à choisir les données après
    les avoir vues, et le regroupement conserve toutes les séquences.
    """
    regions, tableau = tableau_variante_region(lignes, famille, variantes)
    grandes = [i for i, r in enumerate(regions) if tableau[i].sum() >= effectif_min]
    petites = [i for i in range(len(regions)) if i not in grandes]
    noms = [regions[i] for i in grandes]
    reduit = tableau[grandes]
    if petites:
        reste = tableau[petites].sum(axis=0, keepdims=True)
        if reste.sum():
            reduit = np.vstack([reduit, reste])
            noms = noms + ["autres régions"]
    resultat = {
        "famille": famille, "variantes": " vs ".join(variantes),
        "regions_testees": "; ".join(noms),
        "regions_regroupees": "; ".join(regions[i] for i in petites) or "aucune",
        "sequences": int(reduit.sum()),
    }
    if min(reduit.shape) < 2:
        resultat.update({"khi2": "", "ddl": "", "p": "", "p_permutation": "",
                         "v_cramer": "", "effectifs_attendus_sous_5": ""})
        return resultat, noms, reduit
    khi2, p, ddl, attendus = stats.chi2_contingency(reduit)
    resultat.update({
        "khi2": round(khi2, 2), "ddl": int(ddl), "p": p,
        "p_permutation": p_permutation(reduit, tirages),
        "v_cramer": round(v_de_cramer(reduit), 3),
        "effectifs_attendus_sous_5": int((attendus < 5).sum()),
    })
    return resultat, noms, reduit


def deduplication(lignes):
    """Garde un enregistrement par combinaison protéotype x pays x année.

    Un même laboratoire dépose souvent des dizaines de séquences identiques issues
    d'une seule étude : sans ce regroupement, chaque dépôt pèse autant qu'une
    observation indépendante et gonfle artificiellement la significativité.
    """
    vus, sortie = set(), []
    for ligne in lignes:
        cle = (ligne["proteotype"], ligne["pays"], ligne["annee"])
        if cle not in vus:
            vus.add(cle)
            sortie.append(ligne)
    return sortie


def figure_geographie(lignes):
    familles = ["NDM", "OXA-48-like"]
    compte = collections.Counter((l["region_oms"], l["famille"]) for l in lignes)
    regions = ORDRE_REGIONS + ["non renseigné"]
    figure, axe = plt.subplots(figsize=(9.5, 4.4))
    y = np.arange(len(regions))
    gauche = np.zeros(len(regions))
    for famille, couleur in zip(familles, ["#0b4f5c", "#39b5c0"]):
        valeurs = np.array([compte[(r, famille)] for r in regions])
        axe.barh(y, valeurs, left=gauche, color=couleur, label=famille, height=.7)
        gauche += valeurs
    for i, total in enumerate(gauche):
        axe.text(total + 6, i, f"{int(total)}", va="center", fontsize=9, color=ESTOMPE)
    axe.set_xlim(0, gauche.max() * 1.12)
    axe.set_yticks(y, regions)
    axe.invert_yaxis()
    axe.set_xlabel("Séquences publiques déposées")
    axe.xaxis.grid(True, color=TRAIT)
    axe.set_axisbelow(True)
    axe.legend(frameon=False, loc="lower right")
    part = 100 * sum(1 for l in lignes if l["region_oms"] == "Afrique") / len(lignes)
    axe.set_title("Où sont séquencées les carbapénémases publiées", loc="left",
                  color=ENCRE, fontweight="bold")
    part_texte = f"{part:.1f}".replace(".", ",")
    figure.suptitle(f"L’Afrique représente {part_texte} % des {len(lignes)} séquences, "
                    "alors qu’elle porte une part majeure du fardeau de la résistance",
                    x=0.01, ha="left", color=ESTOMPE, fontsize=9.5, y=1.02)
    enregistrer(figure, "fig_repartition_geographique.png")


def figure_variantes(lignes, tests):
    figure, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    for axe, (famille, variantes) in zip(axes, [("NDM", ["NDM-1", "NDM-5"]),
                                                ("OXA-48-like", ["OXA-48", "OXA-181", "OXA-232"])]):
        regions, tableau = tableau_variante_region(lignes, famille, variantes)
        totaux = tableau.sum(axis=1)
        garde = totaux > 0
        regions = [r for r, g in zip(regions, garde) if g]
        tableau, totaux = tableau[garde], totaux[garde]
        y = np.arange(len(regions))
        gauche = np.zeros(len(regions))
        for index, variante in enumerate(variantes):
            parts = 100 * tableau[:, index] / totaux
            axe.barh(y, parts, left=gauche, height=.68,
                     color=COULEURS.get(variante, "#90a4ae"), label=variante)
            for i, (valeur, base) in enumerate(zip(parts, gauche)):
                if valeur >= 10:
                    axe.text(base + valeur / 2, i, f"{valeur:.0f} %", ha="center", va="center",
                             color="white", fontsize=8.5, fontweight="bold")
            gauche += parts
        axe.set_yticks(y, [f"{r}\n(n={t})" for r, t in zip(regions, totaux)], fontsize=8.5)
        axe.invert_yaxis()
        axe.set_xlim(0, 100)
        axe.set_xlabel("Part des séquences de la famille (%)")
        test = next(t for t in tests if t["famille"] == famille)
        axe.set_title(f"{famille} · p = {test['p']:.2g}, V de Cramér = {test['v_cramer']}",
                      loc="left", color=ENCRE, fontweight="bold", fontsize=11)
        axe.legend(frameon=False, ncol=len(variantes), fontsize=8.5,
                   loc="lower center", bbox_to_anchor=(.5, 1.12))
    figure.suptitle("La variante dominante change d’une région à l’autre", x=0.01, ha="left",
                    color=ESTOMPE, fontsize=9.5, y=1.08)
    figure.tight_layout()
    enregistrer(figure, "fig_variantes_par_region.png")


def figure_qualite(lignes):
    champs = [("pays", lambda l: l["pays"] != "non renseigné"),
              ("année de collecte", lambda l: l["annee"] != ""),
              ("origine (hôte déclaré)", lambda l: l["base_categorie_hote"] == "hôte déclaré"),
              ("origine (hôte ou prélèvement)", lambda l: l["categorie_hote"]
               not in ("non renseigné", "autre ou imprécis"))]
    figure, axe = plt.subplots(figsize=(9, 3.4))
    familles = ["NDM", "OXA-48-like"]
    largeur = .36
    x = np.arange(len(champs))
    for index, (famille, couleur) in enumerate(zip(familles, ["#0b4f5c", "#39b5c0"])):
        sous = [l for l in lignes if l["famille"] == famille]
        parts = [100 * sum(1 for l in sous if test(l)) / len(sous) for _, test in champs]
        barres = axe.bar(x + (index - .5) * largeur, parts, largeur, color=couleur,
                         label=f"{famille} (n={len(sous)})")
        axe.bar_label(barres, fmt="%.0f %%", fontsize=8.5, color=ESTOMPE, padding=2)
    axe.set_xticks(x, [nom for nom, _ in champs], fontsize=9)
    axe.set_ylim(0, 108)
    axe.set_ylabel("Enregistrements renseignés (%)")
    axe.yaxis.grid(True, color=TRAIT)
    axe.set_axisbelow(True)
    axe.legend(frameon=False, fontsize=9)
    axe.set_title("Ce que les dépôts publics documentent vraiment", loc="left",
                  color=ENCRE, fontweight="bold")
    enregistrer(figure, "fig_qualite_metadonnees.png")


def matrice_distances(noms, grille, colonnes=None):
    """Distance p : proportion de positions où deux protéines diffèrent.

    Le calcul est vectorisé sur toutes les paires à la fois ; les positions
    où les deux séquences portent un trou d'alignement sont ignorées.
    """
    sous = grille if colonnes is None else grille[:, colonnes]
    differe = sous[:, None, :] != sous[None, :, :]
    comparable = ~((sous[:, None, :] == ord("-")) & (sous[None, :, :] == ord("-")))
    distances = (differe & comparable).sum(axis=2) / np.maximum(comparable.sum(axis=2), 1)
    triangle = [[float(distances[i, j]) for j in range(i + 1)] for i in range(len(noms))]
    return DistanceMatrix(names=list(noms), matrix=triangle)


def arbre(famille, lignes, reechantillons=100, occurrences_min=2):
    """Aligne les protéines récurrentes et reconstruit un arbre de proximité.

    Les protéines vues une seule fois sont écartées de la figure : elles sont
    souvent propres à un dépôt isolé, et leur nombre rendrait l'arbre illisible.
    L'alignement complet reste disponible dans results/.
    """
    if not shutil.which("mafft"):
        print("MAFFT absent : arbre non reconstruit pour", famille)
        return None
    court = famille.replace("-", "_")
    effectifs_tous = collections.Counter(
        l["proteotype"] for l in lignes
        if l["famille"] == famille and l["proteine_complete"] == "oui")
    gardes = {p for p, n in effectifs_tous.items() if n >= occurrences_min}
    entree = DATA / f"proteines_{court}.fasta"
    retenues, identifiant = [], None
    for ligne in entree.read_text(encoding="utf-8").splitlines():
        if ligne.startswith(">"):
            identifiant = ligne[1:].split("|")[0]
            if identifiant in gardes:
                retenues.append(ligne)
        elif identifiant in gardes:
            retenues.append(ligne)
    filtre = RESULTATS / f"proteines_recurrentes_{court}.fasta"
    filtre.write_text("\n".join(retenues) + "\n", encoding="utf-8")

    alignement_chemin = RESULTATS / f"alignement_{court}.fasta"
    subprocess.run(f"mafft --auto --quiet '{filtre}' > '{alignement_chemin}'",
                   shell=True, check=True)
    alignement = AlignIO.read(alignement_chemin, "fasta")
    noms = [enregistrement.id for enregistrement in alignement]
    grille = np.array([[ord(c) for c in str(e.seq).upper()] for e in alignement], dtype=np.int16)
    colonnes = grille.shape[1]

    constructeur = DistanceTreeConstructor()
    arbre_principal = constructeur.nj(matrice_distances(noms, grille))
    arbre_principal.root_at_midpoint()

    # Soutien des branches par rééchantillonnage des colonnes de l'alignement.
    generateur = np.random.default_rng(2027)
    partitions = collections.Counter()
    for _ in range(reechantillons):
        tirage = generateur.integers(0, colonnes, colonnes)
        replique = constructeur.nj(matrice_distances(noms, grille, tirage))
        for clade in replique.get_nonterminals():
            feuilles = frozenset(f.name for f in clade.get_terminals())
            if 1 < len(feuilles) < len(noms):
                partitions[feuilles] += 1
    for clade in arbre_principal.get_nonterminals():
        feuilles = frozenset(f.name for f in clade.get_terminals())
        clade.confidence = round(100 * partitions[feuilles] / reechantillons)
    Phylo.write(arbre_principal, RESULTATS / f"arbre_{court}.newick", "newick")

    noms_affiches = {}
    for enregistrement in alignement:
        identifiant, variante = enregistrement.id.split("|")
        variante = variante.replace("_", " ")
        noms_affiches[enregistrement.id] = (
            f"{variante} · {effectifs_tous[identifiant]} séq.", variante)
    figure, axe = plt.subplots(figsize=(9.5, max(4.2, .34 * len(alignement))))

    def etiquette(clade):
        return noms_affiches.get(clade.name, ("", ""))[0] if clade.is_terminal() else ""

    couleur_par_texte = {texte: COULEURS.get(variante, ENCRE)
                         for texte, variante in noms_affiches.values()}
    def soutien(clade):
        valeur = clade.confidence
        return f"{valeur}" if valeur is not None and valeur >= 50 else None

    Phylo.draw(arbre_principal, axes=axe, do_show=False, label_func=etiquette,
               show_confidence=False, branch_labels=soutien,
               label_colors=lambda t: couleur_par_texte.get(t, ESTOMPE))
    axe.set_xlabel("Distance : proportion de positions différentes")
    axe.set_ylabel("")
    axe.set_yticks([])
    for cote in ("top", "right", "left"):
        axe.spines[cote].set_visible(False)
    couvertes = sum(effectifs_tous[p] for p in gardes)
    total = sum(effectifs_tous.values())
    axe.set_title(f"{famille} : {len(alignement)} protéines vues au moins "
                  f"{occurrences_min} fois, soit {100 * couvertes / total:.0f} % des séquences",
                  loc="left", color=ENCRE, fontweight="bold")
    figure.suptitle(f"Arbre de proximité, soutien des branches sur {reechantillons} "
                    f"rééchantillonnages · {len(effectifs_tous) - len(gardes)} protéines "
                    "vues une seule fois écartées de la figure",
                    x=0.01, ha="left", color=ESTOMPE, fontsize=9, y=1.0)
    enregistrer(figure, f"fig_arbre_{court}.png")
    soutenues = sum(1 for c in arbre_principal.get_nonterminals() if (c.confidence or 0) >= 70)
    return {"famille": famille, "proteines_affichees": len(alignement),
            "proteines_totales": len(effectifs_tous),
            "part_sequences_couvertes_pct": round(100 * couvertes / total, 1),
            "colonnes": colonnes, "branches_internes": len(arbre_principal.get_nonterminals()),
            "branches_soutenues_70": soutenues}


def main():
    RESULTATS.mkdir(exist_ok=True)
    lignes = charger()
    print(f"{len(lignes)} séquences dans les deux familles")

    tests, detail = [], {}
    for famille, variantes in [("NDM", ["NDM-1", "NDM-5"]),
                               ("OXA-48-like", ["OXA-48", "OXA-181", "OXA-232"])]:
        resultat, noms, tableau = test_association(lignes, famille, variantes)
        tests.append(resultat)
        detail[famille] = (noms, tableau)
        print(f"{famille} : khi2 = {resultat['khi2']}, ddl = {resultat['ddl']}, "
              f"p = {resultat['p']:.3g}, V = {resultat['v_cramer']}")

    # Analyse de sensibilité sur données dégroupées.
    reduites = deduplication(lignes)
    print(f"\nAprès regroupement des dépôts redondants : {len(reduites)} observations "
          f"(contre {len(lignes)})")
    tests_sensibilite = []
    for famille, variantes in [("NDM", ["NDM-1", "NDM-5"]),
                               ("OXA-48-like", ["OXA-48", "OXA-181", "OXA-232"])]:
        try:
            resultat, _, _ = test_association(reduites, famille, variantes, effectif_min=5)
            resultat["jeu"] = "dégroupé"
            tests_sensibilite.append(resultat)
            print(f"  {famille} : p = {resultat['p']:.3g}, V = {resultat['v_cramer']} "
                  f"sur {resultat['sequences']} observations")
        except ValueError as erreur:
            print(f"  {famille} : test impossible ({erreur})")

    with (RESULTATS / "tests_association.csv").open("w", newline="", encoding="utf-8") as fichier:
        champs = ["jeu", "famille", "variantes", "regions_testees", "regions_regroupees",
                  "sequences", "khi2", "ddl", "p", "p_permutation", "v_cramer",
                  "effectifs_attendus_sous_5"]
        ecrivain = csv.DictWriter(fichier, fieldnames=champs, extrasaction="ignore")
        ecrivain.writeheader()
        for resultat in tests:
            ecrivain.writerow({**resultat, "jeu": "complet"})
        ecrivain.writerows(tests_sensibilite)

    figure_geographie(lignes)
    figure_variantes(lignes, tests)
    figure_qualite(lignes)

    arbres = [a for a in (arbre("NDM", lignes), arbre("OXA-48-like", lignes)) if a]

    synthese = {
        "sequences_retenues": len(lignes),
        "observations_degroupees": len(reduites),
        "par_famille": dict(collections.Counter(l["famille"] for l in lignes)),
        "par_region": dict(collections.Counter(l["region_oms"] for l in lignes)),
        "part_afrique_pct": round(
            100 * sum(1 for l in lignes if l["region_oms"] == "Afrique") / len(lignes), 2),
        "proteines_incompletes": {
            famille: {
                "sequences": sum(1 for l in lignes
                                 if l["famille"] == famille and l["proteine_complete"] == "non"),
                "part_pct": round(100 * sum(1 for l in lignes if l["famille"] == famille
                                            and l["proteine_complete"] == "non")
                                  / max(sum(1 for l in lignes if l["famille"] == famille), 1), 1),
            } for famille in sorted({l["famille"] for l in lignes})},
        "pays_distincts": len({l["pays"] for l in lignes if l["pays"] != "non renseigné"}),
        "tests": tests, "tests_degroupes": tests_sensibilite, "arbres": arbres,
    }
    (RESULTATS / "synthese.json").write_text(
        json.dumps(synthese, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nsynthese.json écrit")


if __name__ == "__main__":
    main()
