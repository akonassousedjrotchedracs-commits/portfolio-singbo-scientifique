#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pilier 1 — apprentissage automatique classique, et mesure de la fuite.

Tache : predire le phenotype meropeneme (resistant ou sensible) d'un genome de
Klebsiella pneumoniae a partir de la seule presence ou absence des genes de
resistance annotes par AMRFinderPlus.

Le point de ce script n'est pas d'obtenir le meilleur score. C'est de mesurer
l'ecart entre deux facons d'evaluer le meme modele sur les memes donnees :

  - decoupage aleatoire : les plis sont tires au hasard parmi les genomes ;
  - decoupage groupe    : aucun type MLST n'apparait a la fois en apprentissage
                          et en test.

Les genomes d'une meme lignee clonale partagent leur contenu en genes et leur
phenotype. Un decoupage aleatoire met donc des quasi-jumeaux des deux cotes, et
le modele n'a plus qu'a les reconnaitre. Le decoupage groupe l'en empeche.

Un troisieme regime isole le clone ST258, lignee productrice de KPC la plus
repandue dans le monde : apprentissage sur tout le reste, test sur ST258 seul.

Usage : python3 scripts/pilier1_ml.py [--cible meropenem] [--graines 5]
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
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
                             f1_score, roc_auc_score)
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

# Import d'un module frere : « python3 -I » retire le repertoire du script
# de sys.path, il faut donc l'y remettre explicitement.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compat import regression_logistique  # noqa: E402
from xgboost import XGBClassifier

RACINE = Path(__file__).resolve().parent.parent
RESULTATS = RACINE / "results"
GRAINE = 20261227


def charger(cible: str):
    """Renvoie X (presence de genes), y (0 sensible, 1 resistant), groupes, noms."""
    genomes = {}
    with (RESULTATS / "jeu_genomes.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            genomes[r["genome_id"]] = r
    with (RESULTATS / "matrice_genes.csv").open(encoding="utf-8") as f:
        lecteur = csv.reader(f)
        entete = next(lecteur)
        noms = entete[1:]
        lignes = {r[0]: [int(v) for v in r[1:]] for r in lecteur}

    X, y, grp, ids = [], [], [], []
    for gid, vec in lignes.items():
        ph = genomes[gid].get(f"pheno_{cible}", "")
        if ph not in ("Resistant", "Susceptible"):
            continue
        st = genomes[gid]["mlst_st"]
        if not st:
            continue
        X.append(vec)
        y.append(1 if ph == "Resistant" else 0)
        grp.append(st)
        ids.append(gid)
    return (np.array(X, dtype=float), np.array(y), np.array(grp),
            np.array(ids), noms)


def modeles(graine: int) -> dict:
    return {
        "Hasard stratifie": DummyClassifier(strategy="stratified",
                                            random_state=graine),
        "Regression logistique": Pipeline([
            ("ech", StandardScaler()),
            ("clf", regression_logistique(max_iter=4000,
                                       random_state=graine))]),
        "Foret aleatoire": RandomForestClassifier(
            n_estimators=400, min_samples_leaf=2, n_jobs=-1,
            random_state=graine),
        "SVM noyau RBF": Pipeline([
            ("ech", StandardScaler()),
            ("clf", CalibratedClassifierCV(
                SVC(C=2.0, gamma="scale", random_state=graine),
                ensemble=False, cv=3))]),
        "XGBoost": XGBClassifier(
            n_estimators=400, max_depth=5, learning_rate=0.08,
            subsample=0.9, colsample_bytree=0.9, reg_lambda=1.0,
            eval_metric="logloss", n_jobs=4, random_state=graine,
            tree_method="hist"),
    }


def mesurer(yv, prob, pred) -> dict:
    return {
        "roc_auc": roc_auc_score(yv, prob) if len(set(yv)) > 1 else float("nan"),
        "pr_auc": average_precision_score(yv, prob) if len(set(yv)) > 1 else float("nan"),
        "f1_macro": f1_score(yv, pred, average="macro"),
        "exactitude_equilibree": balanced_accuracy_score(yv, pred),
    }


def valider(X, y, groupes, regime: str, graine: int) -> dict:
    """Validation croisee a 5 plis sous un regime de decoupage donne."""
    if regime == "aleatoire":
        decoupe = StratifiedKFold(n_splits=5, shuffle=True, random_state=graine)
        plis = decoupe.split(X, y)
    else:
        decoupe = StratifiedGroupKFold(n_splits=5, shuffle=True,
                                       random_state=graine)
        plis = decoupe.split(X, y, groups=groupes)

    scores = collections.defaultdict(lambda: collections.defaultdict(list))
    fuite = []
    for app, test in plis:
        # part des genomes de test dont le type MLST est aussi en apprentissage
        st_app = set(groupes[app])
        fuite.append(float(np.mean([g in st_app for g in groupes[test]])))
        for nom, mod in modeles(graine).items():
            m = mod
            m.fit(X[app], y[app])
            prob = m.predict_proba(X[test])[:, 1]
            pred = (prob >= 0.5).astype(int)
            for k, v in mesurer(y[test], prob, pred).items():
                scores[nom][k].append(v)
    return {
        "part_test_dont_le_ST_est_vu_en_apprentissage": round(
            float(np.mean(fuite)), 4),
        "modeles": {nom: {k: [round(float(np.mean(v)), 4),
                              round(float(np.std(v)), 4)]
                          for k, v in d.items()}
                    for nom, d in scores.items()},
    }


def hors_clone(X, y, groupes, clone: str, graine: int) -> dict | None:
    """Apprentissage sur tout sauf un clone, test sur ce clone seul."""
    test = groupes == clone
    app = ~test
    if test.sum() < 30 or len(set(y[test])) < 2:
        return None
    n_r = int(y[test].sum())
    n_s = int((1 - y[test]).sum())
    out = {"clone": clone, "n_test": int(test.sum()),
           "n_resistants_dans_le_clone": n_r,
           "n_sensibles_dans_le_clone": n_s,
           # Une aire sous la courbe ROC se calcule sur des paires (un
           # resistant, un sensible). Quand la classe minoritaire du clone
           # compte une poignee de cas, l'estimation est tres instable et ne
           # doit pas etre commentee comme une performance.
           "classe_minoritaire": min(n_r, n_s),
           "auc_interpretable": min(n_r, n_s) >= 20,
           "part_R_dans_le_clone": round(float(y[test].mean()), 4),
           "part_R_en_apprentissage": round(float(y[app].mean()), 4),
           "modeles": {}}
    for nom, mod in modeles(graine).items():
        mod.fit(X[app], y[app])
        prob = mod.predict_proba(X[test])[:, 1]
        pred = (prob >= 0.5).astype(int)
        out["modeles"][nom] = {k: round(float(v), 4)
                               for k, v in mesurer(y[test], prob, pred).items()}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cible", default="meropenem")
    ap.add_argument("--graines", type=int, default=5,
                    help="nombre de repetitions, pour la dispersion")
    args = ap.parse_args()

    X, y, groupes, ids, noms = charger(args.cible)
    print(f"  cible    : {args.cible}")
    print(f"  genomes  : {len(y)}  (R={int(y.sum())}, S={int((1 - y).sum())})")
    print(f"  genes    : {X.shape[1]}")
    print(f"  types ST : {len(set(groupes))}")
    gros = collections.Counter(groupes).most_common(5)
    print(f"  clones dominants : {gros}")
    print()

    rapport: dict = {
        "calcule_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "cible": args.cible,
        "n_genomes": int(len(y)), "n_resistants": int(y.sum()),
        "n_sensibles": int((1 - y).sum()), "n_genes": int(X.shape[1]),
        "n_types_mlst": len(set(groupes)),
        "graine_de_base": GRAINE, "repetitions": args.graines,
        "regimes": {},
    }

    for regime in ("aleatoire", "groupe_par_mlst"):
        par_graine = []
        for i in range(args.graines):
            par_graine.append(valider(X, y, groupes, regime, GRAINE + i))
        # moyenne sur les repetitions
        agg = {"part_test_dont_le_ST_est_vu_en_apprentissage": round(
            float(np.mean([g["part_test_dont_le_ST_est_vu_en_apprentissage"]
                           for g in par_graine])), 4), "modeles": {}}
        for nom in par_graine[0]["modeles"]:
            agg["modeles"][nom] = {}
            for k in par_graine[0]["modeles"][nom]:
                vals = [g["modeles"][nom][k][0] for g in par_graine]
                agg["modeles"][nom][k] = {
                    "moyenne": round(float(np.mean(vals)), 4),
                    "ecart_type_entre_repetitions": round(float(np.std(vals)), 4)}
        rapport["regimes"][regime] = agg

        print(f"  ── REGIME « {regime} »")
        print(f"     part des genomes de test dont le ST est deja vu en "
              f"apprentissage : {agg['part_test_dont_le_ST_est_vu_en_apprentissage']:.1%}")
        for nom, d in agg["modeles"].items():
            print(f"     {nom:24s} ROC AUC {d['roc_auc']['moyenne']:.4f}  "
                  f"PR AUC {d['pr_auc']['moyenne']:.4f}  "
                  f"F1 macro {d['f1_macro']['moyenne']:.4f}")
        print()

    # ecart entre les deux regimes
    rapport["ecart_entre_regimes"] = {}
    for nom in rapport["regimes"]["aleatoire"]["modeles"]:
        a = rapport["regimes"]["aleatoire"]["modeles"][nom]["roc_auc"]["moyenne"]
        g = rapport["regimes"]["groupe_par_mlst"]["modeles"][nom]["roc_auc"]["moyenne"]
        rapport["ecart_entre_regimes"][nom] = {
            "roc_auc_aleatoire": a, "roc_auc_groupe": g,
            "perte_absolue": round(a - g, 4)}

    # test hors clone sur les lignees les plus nombreuses
    rapport["hors_clone"] = []
    for st, n in collections.Counter(groupes).most_common(4):
        r = hors_clone(X, y, groupes, st, GRAINE)
        if r:
            rapport["hors_clone"].append(r)
            m = r["modeles"]["XGBoost"]
            note = "" if r["auc_interpretable"] else "  [classe minoritaire trop petite]"
            print(f"  ── HORS CLONE {st} (n={r['n_test']}, "
                  f"R={r['n_resistants_dans_le_clone']} "
                  f"S={r['n_sensibles_dans_le_clone']}) : "
                  f"XGBoost ROC AUC {m['roc_auc']:.4f}{note}")

    (RESULTATS / f"pilier1_{args.cible}.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    print()
    print(f"  rapport : results/pilier1_{args.cible}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
