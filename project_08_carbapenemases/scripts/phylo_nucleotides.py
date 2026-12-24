#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Phylogénie sur l'ADN : le signal manquant est-il un effet de la protéine ?

L'arbre protéique de NDM n'était soutenu nulle part. Une explication possible
tient à l'unité choisie : la protéine ignore les substitutions synonymes, qui
ne changent pas l'acide aminé mais portent du signal phylogénétique. Ce script
reprend l'analyse au niveau du nucléotide, sur un alignement guidé par les
codons, et compte les positions réellement informatives dans chaque cas.

Si l'arbre nucléotidique reste non soutenu, le résultat négatif ne tient pas
au choix de la protéine : il tient au gène lui-même.

Écrit  results/arbre_adn_*.newick,  results/soutien_adn_*.csv
et  results/phylogenie_adn.json.

    python3 -I scripts/phylo_nucleotides.py [--replicats 100]
"""
import argparse
import csv
import json
import random
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from Bio.Seq import Seq

import phylogenie as phy

RACINE = Path(__file__).resolve().parents[1]
DATA, RESULTATS = RACINE / "data", RACINE / "results"
MODELE_ADN = ["-nt", "-gtr", "-gamma"]
FAMILLES = {"NDM": "NDM", "OXA-48-like": "OXA_48_like"}


def arbre_adn(alignement, options=()):
    resultat = subprocess.run(
        [phy.fasttree(), *MODELE_ADN, *options, str(alignement)],
        capture_output=True, text=True, check=True)
    return resultat.stdout.strip()


def extraire_cds(sequence, proteine):
    """Séquence codante correspondant exactement à la protéine déposée.

    Les six cadres de lecture sont traduits et la protéine est recherchée
    telle quelle : la correspondance est exacte, jamais approchée.
    """
    cible = proteine.rstrip("*").strip().upper()
    if not cible:
        return ""
    sequence = sequence.upper()
    for brin in (sequence, str(Seq(sequence).reverse_complement())):
        for cadre in range(3):
            morceau = brin[cadre:]
            morceau = morceau[:len(morceau) // 3 * 3]
            if len(morceau) < len(cible) * 3:
                continue
            try:
                traduite = str(Seq(morceau).translate())
            except Exception:
                continue
            position = traduite.find(cible)
            if position >= 0:
                debut = cadre + position * 3
                return brin[debut:debut + len(cible) * 3]
    return ""


def nucleotypes(famille):
    """Séquences codantes distinctes de la famille, avec leur protéotype."""
    curees = {l["accession"]: l for l in csv.DictReader(
        (DATA / "sequences_curees.csv").open(encoding="utf-8"))
        if l["famille"] == famille and l["proteine_complete"] == "oui"}
    groupes = defaultdict(lambda: {"proteine": "", "accessions": []})
    echecs = 0
    with (DATA / "ncbi_brut.jsonl").open(encoding="utf-8") as fichier:
        for ligne in fichier:
            enregistrement = json.loads(ligne)
            accession = enregistrement["accession"]
            if accession not in curees or not enregistrement.get("traductions"):
                continue
            proteine = enregistrement["traductions"][0]
            cds = extraire_cds(enregistrement.get("sequence", ""), proteine)
            if not cds:
                echecs += 1
                continue
            groupe = groupes[cds]
            groupe["proteine"] = proteine.rstrip("*").strip().upper()
            groupe["accessions"].append(accession)
            groupe["proteotype"] = curees[accession]["proteotype"]
    return groupes, len(curees), echecs


def alignement_par_codons(groupes, dossier):
    """Aligne les protéines, puis y enfile les codons correspondants.

    Aligner l'ADN directement risque d'introduire des décalages qui n'ont
    aucun sens biologique. Guider l'alignement par la protéine garantit que
    les colonnes restent en phase avec les codons.
    """
    proteines = {}
    for groupe in groupes.values():
        proteines.setdefault(groupe["proteine"], f"P{len(proteines):04d}")
    entree = dossier / "proteines.fasta"
    sortie = dossier / "proteines_alignees.fasta"
    phy.ecrire_fasta(entree, [(etiquette, sequence)
                              for sequence, etiquette in proteines.items()])
    phy.aligner(entree, sortie)
    alignees = {etiquette: sequence
                for etiquette, sequence in phy.lire_fasta(sortie)}

    entrees, etiquettes = [], {}
    for cds, groupe in groupes.items():
        modele = alignees[proteines[groupe["proteine"]]].upper()
        codons, position, morceaux = [cds[i:i + 3] for i in
                                      range(0, len(cds), 3)], 0, []
        for caractere in modele:
            if caractere == "-":
                morceaux.append("---")
            else:
                morceaux.append(codons[position] if position < len(codons)
                                else "---")
                position += 1
        etiquette = f"{groupe['proteotype']}-n{len(entrees) + 1:03d}"
        etiquettes[etiquette] = groupe
        entrees.append((etiquette, "".join(morceaux)))
    return entrees, alignees, proteines, etiquettes


def positions_informatives(sequences):
    """Colonnes où au moins deux états sont portés par au moins deux séquences.

    C'est la définition classique d'une position informative au sens de la
    parcimonie : une colonne variable portée par une seule séquence ne permet
    de départager aucun arbre.
    """
    if not sequences:
        return 0, 0, 0
    variables = informatives = isolees = 0
    for index in range(len(sequences[0])):
        colonne = [s[index] for s in sequences if s[index] not in "-?NX"]
        comptes = Counter(colonne)
        if len(comptes) > 1:
            variables += 1
            if sum(1 for n in comptes.values() if n >= 2) >= 2:
                informatives += 1
            else:
                # Variation portee par une seule sequence : elle ne departage
                # aucun arbre, et c'est aussi le profil d'une erreur de
                # sequencage isolee.
                isolees += 1
    return variables, informatives, isolees


def soutien_adn(entrees, reference, replicats, germe=7):
    """Soutien des branches par rééchantillonnage des codons, non des bases.

    Les trois bases d'un codon ne sont pas indépendantes : les tirer
    séparément surestimerait le nombre d'observations.
    """
    etiquettes = [e for e, _ in entrees]
    sequences = [s for _, s in entrees]
    nombre_codons = len(sequences[0]) // 3
    hasard = random.Random(germe)
    comptes = Counter()
    attendues = phy.bipartitions(reference)
    with tempfile.TemporaryDirectory() as dossier:
        chemin = Path(dossier) / "replicat.fasta"
        for numero in range(replicats):
            tirage = [hasard.randrange(nombre_codons)
                      for _ in range(nombre_codons)]
            phy.ecrire_fasta(chemin, [
                (etiquette, "".join(sequence[i * 3:i * 3 + 3] for i in tirage))
                for etiquette, sequence in zip(etiquettes, sequences)])
            for bipartition in phy.bipartitions(
                    arbre_adn(chemin, ["-nosupport"])):
                comptes[bipartition] += 1
            if (numero + 1) % 20 == 0:
                print(f"    {numero + 1}/{replicats} réplicats")
    return {b: round(100 * comptes[b] / replicats, 1) for b in attendues}


def main():
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--replicats", type=int, default=100)
    arguments = analyseur.parse_args()

    bilan = {"modele": "GTR + gamma (FastTree 2), alignement guidé par codons",
             "replicats": arguments.replicats, "familles": {}}
    for famille, suffixe in FAMILLES.items():
        groupes, retenues, echecs = nucleotypes(famille)
        print(f"\n{famille} : {len(groupes)} séquences codantes distinctes "
              f"sur {retenues} enregistrements ({echecs} non extraites)")
        if len(groupes) < 4:
            print("  trop peu de séquences distinctes")
            continue
        with tempfile.TemporaryDirectory() as temporaire:
            dossier = Path(temporaire)
            entrees, prot_alignees, proteines, _ = alignement_par_codons(
                groupes, dossier)
            chemin = RESULTATS / f"alignement_adn_{suffixe}.fasta"
            phy.ecrire_fasta(chemin, entrees)
            colonnes = len(entrees[0][1])
            var_adn, inf_adn, isolees_adn = positions_informatives(
                [s for _, s in entrees])
            var_prot, inf_prot, _ = positions_informatives(
                list(prot_alignees.values()))
            print(f"  ADN : {colonnes} colonnes, {var_adn} variables, "
                  f"{inf_adn} informatives")
            print(f"  protéine : {len(next(iter(prot_alignees.values())))} "
                  f"colonnes, {var_prot} variables, {inf_prot} informatives")

            newick = arbre_adn(chemin)
            (RESULTATS / f"arbre_adn_{suffixe}.newick").write_text(
                newick + "\n", encoding="utf-8")
            print(f"  rééchantillonnage : {arguments.replicats} réplicats")
            scores = soutien_adn(entrees, newick, arguments.replicats)

        with (RESULTATS / f"soutien_adn_{suffixe}.csv").open(
                "w", encoding="utf-8") as fichier:
            fichier.write("taille_du_groupe,soutien_pct,membres\n")
            for bipartition, score in sorted(scores.items(),
                                             key=lambda kv: -kv[1]):
                fichier.write(f"{len(bipartition)},{score},"
                              f"\"{' '.join(sorted(bipartition))}\"\n")

        valeurs = list(scores.values())
        bilan["familles"][famille] = {
            "enregistrements_retenus": retenues,
            "sequences_codantes_non_extraites": echecs,
            "nucleotypes": len(groupes),
            "proteotypes_correspondants": len(proteines),
            "colonnes_adn": colonnes,
            "positions_variables_adn": var_adn,
            "positions_informatives_adn": inf_adn,
            "positions_portees_par_une_seule_sequence": isolees_adn,
            "part_portee_par_une_seule_sequence_pct": round(
                100 * isolees_adn / var_adn, 1) if var_adn else None,
            "positions_variables_proteine": var_prot,
            "positions_informatives_proteine": inf_prot,
            "branches_internes": len(valeurs),
            "branches_soutenues_70": sum(1 for v in valeurs if v >= 70),
            "branches_soutenues_90": sum(1 for v in valeurs if v >= 90),
            "soutien_median": round(sorted(valeurs)[len(valeurs) // 2], 1)
            if valeurs else None,
            "soutien_maximal": max(valeurs) if valeurs else None,
        }
        print(json.dumps(bilan["familles"][famille], ensure_ascii=False,
                         indent=2))

    (RESULTATS / "phylogenie_adn.json").write_text(
        json.dumps(bilan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nécrit results/phylogenie_adn.json")


if __name__ == "__main__":
    main()
