#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pilier 2, seconde moitie — les representations ESM-2 apportent-elles quelque chose ?

Le pilier 1 code un genome par la presence ou l'absence de noms de genes. Ce
codage perd une distinction qui compte : la colonne « blaOXA » reunit OXA-48,
qui hydrolyse les carbapenemes, et OXA-1, qui ne les hydrolyse pas. Dans le jeu
de donnees, les porteurs de blaOXA sont resistants au meropeneme a 84 %, contre
97 % pour blaKPC : c'est la signature de ce melange.

Quatre jeux de variables sont compares sur la meme tache, les memes genomes et
les memes plis :

  genes        presence ou absence des genes de resistance (pilier 1) ;
  esm2         moyenne des representations ESM-2 des beta-lactamases du genome ;
  genes+esm2   les deux concatenes ;
  esm2_oxa     les representations, restreintes aux genomes porteurs de blaOXA,
               pour regarder precisement la ou le nom de gene est ambigu.

Deux modeles sont entraines sur chaque jeu : une regression logistique et un
perceptron multicouche. Les deux regimes d'evaluation du pilier 1 sont repris.

Usage : python3 scripts/pilier2_modele.py [--cible meropenem]
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Import d'un module frere : « python3 -I » retire le repertoire du script
# de sys.path, il faut donc l'y remettre explicitement.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compat import regression_logistique  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pilier1_ml import GRAINE, charger  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data"
RESULTATS = RACINE / "results"


def representations_par_genome() -> tuple[dict[str, np.ndarray], dict[str, list[str]], dict[str, int]]:
    """Moyenne des representations ESM-2 des beta-lactamases de chaque genome."""
    paquet = np.load(RESULTATS / "embeddings_esm2.npz", allow_pickle=True)
    par_md5 = {m: v for m, v in zip(paquet["md5"], paquet["vecteurs"])}

    # La requete « produit contenant lactamase » ramene aussi toute la
    # superfamille structurale : PhnP, glyoxalases, proteines liant la
    # penicilline. Moyenner leurs representations avec celles des vraies
    # enzymes de resistance ajoute du bruit sans rapport avec la question.
    # On ne garde que les enzymes de resistance triees par
    # scripts/curate_betalactamases.py.
    tri = json.loads(
        (RESULTATS / "tri_betalactamases.json").read_text(encoding="utf-8"))
    enzymes = set(tri["md5_enzymes_de_resistance"])
    n_avant_tri = len(par_md5)
    par_md5 = {m: v for m, v in par_md5.items() if m in enzymes}
    n_apres_tri = len(par_md5)

    traits = json.loads(
        (DONNEES / "bvbrc_betalactamases.json").read_text(encoding="utf-8"))

    vecs: dict[str, list[np.ndarray]] = collections.defaultdict(list)
    produits: dict[str, list[str]] = collections.defaultdict(list)
    for t in traits:
        md5 = t.get("aa_sequence_md5")
        gid = str(t.get("genome_id"))
        if md5 in par_md5:
            vecs[gid].append(par_md5[md5])
            produits[gid].append(t.get("product", ""))
    # Le decompte du tri remonte avec les representations : le rapport doit
    # pouvoir etre confronte a results/tri_betalactamases.json.
    tri_effectifs = {"ramenees": n_avant_tri, "retenues_apres_tri": n_apres_tri}
    return ({g: np.mean(v, axis=0) for g, v in vecs.items() if v}, produits, tri_effectifs)


def evaluer(X, y, groupes, regime, modeles, graine=GRAINE) -> dict:
    if regime == "aleatoire":
        plis = StratifiedKFold(5, shuffle=True, random_state=graine).split(X, y)
    else:
        plis = StratifiedGroupKFold(5, shuffle=True, random_state=graine).split(
            X, y, groups=groupes)
    scores = collections.defaultdict(lambda: collections.defaultdict(list))
    for app, test in plis:
        for nom, fabrique in modeles.items():
            m = fabrique()
            m.fit(X[app], y[app])
            prob = m.predict_proba(X[test])[:, 1]
            pred = (prob >= 0.5).astype(int)
            scores[nom]["roc_auc"].append(roc_auc_score(y[test], prob))
            scores[nom]["pr_auc"].append(average_precision_score(y[test], prob))
            scores[nom]["f1_macro"].append(f1_score(y[test], pred, average="macro"))
    return {nom: {k: [round(float(np.mean(v)), 4), round(float(np.std(v)), 4)]
                  for k, v in d.items()} for nom, d in scores.items()}


def comparaison_appariee(jeux: dict, y, groupes, modeles, graines=(0, 1, 2)) -> dict:
    """Compare les jeux de variables sur des plis strictement identiques.

    Une difference de moyennes entre deux colonnes d'un tableau ne dit pas si
    l'ecart tient : les deux mesures peuvent varier ensemble d'un pli a l'autre.
    Ici, les memes plis servent a tous les jeux de variables et a tous les
    modeles, ce qui permet de soustraire pli a pli et de regarder la
    distribution des differences plutot que celle des valeurs.

    Trois repetitions de 5 plis donnent 15 differences appariees. C'est peu : le
    test de Wilcoxon rapporte ci-dessous a une puissance faible et une valeur p
    au-dessus de 0,05 n'y signifie pas l'absence d'effet. La moyenne des
    differences et leur signe sont plus informatifs que le test lui-meme.
    """
    from scipy.stats import wilcoxon

    par_cle: dict[tuple[str, str], list[float]] = collections.defaultdict(list)
    for graine in graines:
        plis = list(StratifiedGroupKFold(5, shuffle=True, random_state=GRAINE + graine)
                    .split(next(iter(jeux.values())), y, groups=groupes))
        for app, test in plis:
            for nom_jeu, X in jeux.items():
                for nom_mod, fabrique in modeles.items():
                    m = fabrique()
                    m.fit(X[app], y[app])
                    prob = m.predict_proba(X[test])[:, 1]
                    par_cle[(nom_jeu, nom_mod)].append(
                        float(roc_auc_score(y[test], prob)))

    sortie: dict = {
        "methode": ("3 repetitions de 5 plis groupes par type MLST, plis "
                    "identiques pour tous les jeux de variables et tous les "
                    "modeles ; differences calculees pli a pli"),
        "n_plis_apparies": len(next(iter(par_cle.values()))),
        "reserve": ("15 plis apparies donnent une puissance faible ; une valeur "
                    "p elevee ne demontre pas l'absence de difference"),
        "aires_moyennes": {f"{j} · {m}": round(float(np.mean(v)), 4)
                           for (j, m), v in par_cle.items()},
        "differences": {},
    }
    noms_jeux = list(jeux)
    for nom_mod in modeles:
        for i, a1 in enumerate(noms_jeux):
            for a2 in noms_jeux[i + 1:]:
                v1 = np.array(par_cle[(a1, nom_mod)])
                v2 = np.array(par_cle[(a2, nom_mod)])
                d = v2 - v1
                if np.allclose(d, 0):
                    continue
                stat, pv = wilcoxon(d)
                sortie["differences"][f"{nom_mod} : {a2} moins {a1}"] = {
                    "difference_moyenne": round(float(d.mean()), 4),
                    "ecart_type_des_differences": round(float(d.std()), 4),
                    "plis_ou_le_second_fait_mieux": int((d > 0).sum()),
                    "sur": int(len(d)),
                    "wilcoxon_p": round(float(pv), 4),
                }
    return sortie


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cible", default="meropenem")
    args = ap.parse_args()

    Xg, y, groupes, ids, noms = charger(args.cible)
    rep, produits, tri_effectifs = representations_par_genome()
    print(f"  {len(rep)} genomes avec au moins une beta-lactamase representee")

    n_pilier1 = len(ids)
    garde = np.array([i for i, g in enumerate(ids) if g in rep])
    ecartes = [g for g in ids if g not in rep]
    Xg, y, groupes, ids = Xg[garde], y[garde], groupes[garde], ids[garde]
    Xe = np.vstack([rep[g] for g in ids])
    print(f"  jeu commun : {len(y)} genomes (R={int(y.sum())}, S={int((1 - y).sum())}), "
          f"{len(set(groupes))} types MLST")
    print(f"  genes {Xg.shape[1]} variables · ESM-2 {Xe.shape[1]} variables")

    modeles = {
        "Regression logistique": lambda: Pipeline([
            ("ech", StandardScaler()),
            ("clf", regression_logistique(max_iter=5000,
                                       random_state=GRAINE))]),
        "Perceptron multicouche": lambda: Pipeline([
            ("ech", StandardScaler()),
            ("clf", MLPClassifier(hidden_layer_sizes=(256, 64), alpha=1e-3,
                                  max_iter=600, early_stopping=True,
                                  random_state=GRAINE))]),
    }

    jeux = {
        "genes": Xg,
        "esm2": Xe,
        "genes+esm2": np.hstack([Xg, Xe]),
    }

    rapport: dict = {
        "calcule_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "cible": args.cible,
        "n_genomes": int(len(y)), "n_resistants": int(y.sum()),
        "n_types_mlst": len(set(groupes)),
        # Le pilier 1 travaille sur un genome de plus que ce pilier des lors
        # qu'aucune de ses beta-lactamases ne survit au tri de la section 4.3.
        # L'ecart est explicite ici pour qu'un lecteur qui compare les deux
        # tableaux n'ait pas a le deviner.
        "rapprochement_avec_le_pilier_1": {
            "n_genomes_pilier_1": int(n_pilier1),
            "n_genomes_ce_pilier": int(len(y)),
            "ecart": int(n_pilier1 - len(y)),
            "motif": ("genomes sans aucune enzyme de resistance retenue par le "
                      "tri des beta-lactamases, donc sans representation ESM-2 "
                      "a moyenner"),
            "genomes_ecartes": sorted(ecartes),
            "comparaisons_sur_jeu_identique": (
                "les trois jeux de variables (genes, esm2, genes+esm2) portent "
                "sur exactement les memes genomes et les memes plis"),
        },
        "dimensions": {k: int(v.shape[1]) for k, v in jeux.items()},
        "sequences_esm2": tri_effectifs,
        "resultats": {},
    }

    for nom_jeu, X in jeux.items():
        rapport["resultats"][nom_jeu] = {}
        for regime in ("aleatoire", "groupe_par_mlst"):
            r = evaluer(X, y, groupes, regime, modeles)
            rapport["resultats"][nom_jeu][regime] = r
            for nom_mod, d in r.items():
                print(f"  {nom_jeu:12s} {regime:16s} {nom_mod:24s} "
                      f"ROC AUC {d['roc_auc'][0]:.4f}")

    # la ou le nom de gene est ambigu : les porteurs de blaOXA
    if "blaOXA" in noms:
        col = noms.index("blaOXA")
        sel = Xg[:, col] > 0
        if sel.sum() >= 100 and len(set(y[sel])) > 1:
            print(f"\n  ── SOUS-ENSEMBLE blaOXA : {int(sel.sum())} genomes "
                  f"(R={int(y[sel].sum())}, S={int((1 - y[sel]).sum())})")
            sous = {}
            for nom_jeu, X in jeux.items():
                r = evaluer(X[sel], y[sel], groupes[sel], "groupe_par_mlst", modeles)
                sous[nom_jeu] = r
                for nom_mod, d in r.items():
                    print(f"     {nom_jeu:12s} {nom_mod:24s} "
                          f"ROC AUC {d['roc_auc'][0]:.4f}")
            rapport["sous_ensemble_blaOXA"] = {
                "n": int(sel.sum()), "n_resistants": int(y[sel].sum()),
                "n_sensibles": int((1 - y[sel]).sum()),
                "regime": "groupe_par_mlst", "resultats": sous}

            print("     comparaison appariee sur les memes plis")
            rapport["sous_ensemble_blaOXA"]["comparaison_appariee"] = (
                comparaison_appariee({k: v[sel] for k, v in jeux.items()},
                                     y[sel], groupes[sel], modeles))
            for cle, d in rapport["sous_ensemble_blaOXA"][
                    "comparaison_appariee"]["differences"].items():
                print(f"       {cle} : {d['difference_moyenne']:+.4f} "
                      f"({d['plis_ou_le_second_fait_mieux']}/{d['sur']} plis, "
                      f"p = {d['wilcoxon_p']:.4f})")

    print("\n  ── COMPARAISON APPARIEE SUR LE JEU COMPLET")
    rapport["comparaison_appariee_jeu_complet"] = comparaison_appariee(
        jeux, y, groupes, modeles)
    for cle, d in rapport["comparaison_appariee_jeu_complet"]["differences"].items():
        print(f"     {cle} : {d['difference_moyenne']:+.4f} "
              f"({d['plis_ou_le_second_fait_mieux']}/{d['sur']} plis, "
              f"p = {d['wilcoxon_p']:.4f})")

    # quelles variantes d'enzyme sont effectivement presentes
    noms_produits = collections.Counter()
    for gid in ids:
        for p in produits.get(gid, []):
            noms_produits[p] += 1
    rapport["produits_les_plus_frequents"] = [
        {"produit": p, "occurrences": n} for p, n in noms_produits.most_common(25)]

    (RESULTATS / f"pilier2_{args.cible}.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n  rapport : results/pilier2_{args.cible}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
