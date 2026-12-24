#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arbres de maximum de vraisemblance sous modele LG, avec reechantillonnage.

Le jeu principal construisait un arbre par distances simples entre proteines.
Ce script le remplace par une estimation de maximum de vraisemblance sous le
modele de substitution LG avec heterogeneite des vitesses entre sites, et
mesure le soutien de chaque branche par reechantillonnage des colonnes de
l'alignement.

Ecrit  results/arbre_ml_*.newick,  results/soutien_branches_*.csv
et  results/phylogenie.json.

    python3 -I scripts/phylogenie.py [--replicats 100]
"""
import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
RESULTATS = RACINE / "results"
FAMILLES = {"NDM": "NDM", "OXA-48-like": "OXA_48_like"}
MODELE = ["-lg", "-gamma"]


def fasttree():
    for nom in ("FastTree", "fasttree"):
        chemin = shutil.which(nom)
        if chemin:
            return chemin
    sys.exit("FastTree est introuvable (apt-get install fasttree)")


def mafft():
    chemin = shutil.which("mafft")
    if not chemin:
        sys.exit("MAFFT est introuvable")
    return chemin


def lire_fasta(chemin):
    entrees, etiquette, morceaux = [], None, []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if ligne.startswith(">"):
            if etiquette is not None:
                entrees.append((etiquette, "".join(morceaux)))
            etiquette, morceaux = ligne[1:].split()[0], []
        else:
            morceaux.append(ligne.strip())
    if etiquette is not None:
        entrees.append((etiquette, "".join(morceaux)))
    return entrees


def ecrire_fasta(chemin, entrees):
    chemin.write_text("".join(f">{e}\n{s}\n" for e, s in entrees),
                      encoding="utf-8")


def aligner(entree, sortie):
    """Aligne les proteines avec MAFFT, en mode precis."""
    with sortie.open("w", encoding="utf-8") as fichier:
        subprocess.run([mafft(), "--maxiterate", "1000", "--localpair",
                        "--quiet", "--thread", "2", str(entree)],
                       stdout=fichier, check=True)


def arbre(alignement, options=()):
    """Arbre de maximum de vraisemblance, rendu au format Newick."""
    resultat = subprocess.run(
        [fasttree(), *MODELE, *options, str(alignement)],
        capture_output=True, text=True, check=True)
    return resultat.stdout.strip()


def feuilles(newick):
    return set(re.findall(r"[(,]([^(),:]+):", newick))


def bipartitions(newick):
    """Ensemble des bipartitions non triviales d'un arbre Newick.

    Chaque bipartition est representee par le cote qui ne contient pas la
    premiere feuille dans l'ordre alphabetique, ce qui la rend comparable
    d'un arbre a l'autre quelle que soit la racine.
    """
    toutes = sorted(feuilles(newick))
    if len(toutes) < 4:
        return set()
    connues = set(toutes)
    ancre = toutes[0]
    trouvees = set()
    pile = []
    jeton = ""
    for caractere in newick:
        if caractere == "(":
            pile.append([])
            jeton = ""
        elif caractere in ",)":
            # FastTree ecrit le soutien du noeud juste avant les deux-points
            # d'une parenthese fermante : ce n'est pas une feuille.
            nom = jeton.split(":")[0].strip()
            if nom in connues and pile:
                pile[-1].append(nom)
            jeton = ""
            if caractere == ")":
                groupe = pile.pop()
                if pile:
                    pile[-1].extend(groupe)
                ensemble = frozenset(groupe)
                if 1 < len(ensemble) < len(toutes) - 1:
                    if ancre in ensemble:
                        ensemble = frozenset(set(toutes) - ensemble)
                    trouvees.add(ensemble)
        elif caractere == ";":
            break
        else:
            jeton += caractere
    return trouvees


def soutien(alignement, reference, replicats, germe=1):
    """Soutien de chaque bipartition par reechantillonnage des colonnes."""
    entrees = lire_fasta(alignement)
    etiquettes = [e for e, _ in entrees]
    sequences = [s for _, s in entrees]
    colonnes = len(sequences[0])
    hasard = random.Random(germe)
    comptes = Counter()
    attendues = bipartitions(reference)
    with tempfile.TemporaryDirectory() as dossier:
        chemin = Path(dossier) / "replicat.fasta"
        for numero in range(replicats):
            tirage = [hasard.randrange(colonnes) for _ in range(colonnes)]
            ecrire_fasta(chemin, [
                (etiquette, "".join(sequence[i] for i in tirage))
                for etiquette, sequence in zip(etiquettes, sequences)])
            for bipartition in bipartitions(arbre(chemin, ["-nosupport"])):
                comptes[bipartition] += 1
            if (numero + 1) % 20 == 0:
                print(f"    {numero + 1}/{replicats} replicats")
    return {b: round(100 * comptes[b] / replicats, 1) for b in attendues}


def main():
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--replicats", type=int, default=100)
    arguments = analyseur.parse_args()

    recapitulatif = {"modele": "LG + gamma (FastTree 2)",
                     "replicats": arguments.replicats, "familles": {}}
    for famille, suffixe in FAMILLES.items():
        source = DATA / f"proteines_{suffixe}.fasta"
        if not source.exists():
            continue
        entrees = lire_fasta(source)
        print(f"\n{famille} : {len(entrees)} proteines distinctes")
        alignement = RESULTATS / f"alignement_ml_{suffixe}.fasta"
        aligner(source, alignement)
        colonnes = len(lire_fasta(alignement)[0][1])
        print(f"  alignement : {colonnes} colonnes")

        newick = arbre(alignement)
        (RESULTATS / f"arbre_ml_{suffixe}.newick").write_text(
            newick + "\n", encoding="utf-8")

        print(f"  reechantillonnage : {arguments.replicats} replicats")
        scores = soutien(alignement, newick, arguments.replicats)
        with (RESULTATS / f"soutien_branches_{suffixe}.csv").open(
                "w", encoding="utf-8") as fichier:
            fichier.write("taille_du_groupe,soutien_pct,membres\n")
            for bipartition, score in sorted(scores.items(),
                                             key=lambda kv: -kv[1]):
                fichier.write(f"{len(bipartition)},{score},"
                              f"\"{' '.join(sorted(bipartition))}\"\n")

        valeurs = list(scores.values())
        recapitulatif["familles"][famille] = {
            "proteines": len(entrees),
            "colonnes_alignees": colonnes,
            "branches_internes": len(valeurs),
            "branches_soutenues_70": sum(1 for v in valeurs if v >= 70),
            "branches_soutenues_90": sum(1 for v in valeurs if v >= 90),
            "soutien_median": round(sorted(valeurs)[len(valeurs) // 2], 1)
            if valeurs else None,
            "soutien_maximal": max(valeurs) if valeurs else None,
        }
        print(f"  {recapitulatif['familles'][famille]['branches_soutenues_70']}"
              f" branches sur {len(valeurs)} atteignent 70 %")

    (RESULTATS / "phylogenie.json").write_text(
        json.dumps(recapitulatif, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print("\n" + json.dumps(recapitulatif, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
