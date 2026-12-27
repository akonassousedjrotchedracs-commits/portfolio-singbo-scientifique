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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cible", default="meropenem")
    args = ap.parse_args()

    Xg, y, groupes, ids, noms = charger(args.cible)
    rep, produits, tri_effectifs = representations_par_genome()
    print(f"  {len(rep)} genomes avec au moins une beta-lactamase representee")

    garde = np.array([i for i, g in enumerate(ids) if g in rep])
    Xg, y, groupes, ids = Xg[garde], y[garde], groupes[garde], ids[garde]
    Xe = np.vstack([rep[g] for g in ids])
    print(f"  jeu commun : {len(y)} genomes (R={int(y.sum())}, S={int((1 - y).sum())}), "
          f"{len(set(groupes))} types MLST")
    print(f"  genes {Xg.shape[1]} variables · ESM-2 {Xe.shape[1]} variables")

    modeles = {
        "Regression logistique": lambda: Pipeline([
            ("ech", StandardScaler()),
            ("clf", LogisticRegression(max_iter=5000, alpha=1.0,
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
