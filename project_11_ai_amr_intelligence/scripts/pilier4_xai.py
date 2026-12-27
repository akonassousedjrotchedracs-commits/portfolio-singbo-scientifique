#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pilier 4 — interpretabilite, calibration et robustesse.

Un modele qui separe bien n'est pas pour autant un modele dont on peut se
servir. Ce script repond a trois questions distinctes :

  1. Sur quoi le modele s'appuie-t-il ? Valeurs de Shapley et importance par
     permutation. Attendu biologique : les carbapenemases (blaKPC, blaNDM,
     blaVIM, blaOXA) doivent dominer. Si le modele s'appuyait ailleurs, le
     score serait a jeter quelle que soit sa valeur.

  2. Ses probabilites veulent-elles dire quelque chose ? Courbe de fiabilite
     et score de Brier. Un modele peut tres bien classer et annoncer n'importe
     quoi comme probabilite.

  3. Se trompe-t-il au hasard ? Les erreurs sont decrites par genotype, pour
     voir si elles correspondent aux mecanismes connus que le codage par
     presence de gene ne peut pas voir.

Tout est calcule sous le decoupage groupe par type MLST, le seul des deux
regimes du pilier 1 qui ne laisse pas de lignee a cheval.

Usage : python3 scripts/pilier4_xai.py [--cible meropenem]
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.calibration import calibration_curve
from sklearn.inspection import permutation_importance
from sklearn.metrics import brier_score_loss, confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pilier1_ml import GRAINE, charger  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
RESULTATS = RACINE / "results"
CARBAPENEMASES = ("blaKPC", "blaNDM", "blaVIM", "blaIMP", "blaOXA")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cible", default="meropenem")
    args = ap.parse_args()

    X, y, groupes, ids, noms = charger(args.cible)
    print(f"  {len(y)} genomes, {X.shape[1]} genes, {len(set(groupes))} types MLST")

    decoupe = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=GRAINE)
    plis = list(decoupe.split(X, y, groups=groupes))

    # predictions hors echantillon, pli par pli
    prob = np.zeros(len(y))
    for app, test in plis:
        m = XGBClassifier(n_estimators=400, max_depth=5, learning_rate=0.08,
                          subsample=0.9, colsample_bytree=0.9, reg_lambda=1.0,
                          eval_metric="logloss", n_jobs=4, random_state=GRAINE,
                          tree_method="hist")
        m.fit(X[app], y[app])
        prob[test] = m.predict_proba(X[test])[:, 1]
    pred = (prob >= 0.5).astype(int)

    rapport: dict = {
        "calcule_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "cible": args.cible, "regime": "groupe par type MLST",
        "n_genomes": int(len(y)),
    }

    # 1. importance
    #
    # Les contributions sont calculees HORS ECHANTILLON. Pour chaque pli, un
    # modele est ajuste sur le seul pli d'apprentissage, puis ses valeurs SHAP
    # sont evaluees sur le pli de test. Chaque genome est ainsi explique par un
    # modele qui ne l'a pas vu, et les cinq plis couvrent le jeu exactement une
    # fois. La version en echantillon, celle de la premiere redaction de ce
    # pilier, est conservee a cote pour montrer ce que la precaution change.
    print("  1/3 importance des variables, hors echantillon")
    import shap

    def modele_xgb():
        return XGBClassifier(n_estimators=400, max_depth=5, learning_rate=0.08,
                             subsample=0.9, colsample_bytree=0.9, reg_lambda=1.0,
                             eval_metric="logloss", n_jobs=4,
                             random_state=GRAINE, tree_method="hist")

    shap_hors = np.zeros_like(X, dtype=float)
    perms = []
    for k, (app, test) in enumerate(plis, start=1):
        m_pli = modele_xgb().fit(X[app], y[app])
        shap_hors[test] = shap.TreeExplainer(m_pli).shap_values(X[test])
        perm_k = permutation_importance(m_pli, X[test], y[test], n_repeats=15,
                                        random_state=GRAINE, scoring="roc_auc",
                                        n_jobs=2)
        perms.append(perm_k.importances_mean)
        print(f"     pli {k}/5 explique")

    moy = np.abs(shap_hors).mean(axis=0)
    ordre = np.argsort(moy)[::-1]
    rapport["shap_top20"] = [
        {"gene": noms[i], "shap_moyen_absolu": round(float(moy[i]), 5),
         "presence_pct": round(float(X[:, i].mean() * 100), 1)}
        for i in ordre[:20]]
    rapport["shap_methode"] = (
        "valeurs calculees sur les plis de test, par des modeles ajustes sur le "
        "seul pli d'apprentissage correspondant ; moyenne des valeurs absolues "
        "sur les 5 plis, qui couvrent chaque genome une fois")

    # importance par permutation, agregee sur les cinq plis
    P = np.vstack(perms)
    o2 = np.argsort(P.mean(axis=0))[::-1]
    rapport["permutation_top20"] = [
        {"gene": noms[i], "perte_roc_auc": round(float(P[:, i].mean()), 5),
         "ecart_type_entre_plis": round(float(P[:, i].std()), 5)}
        for i in o2[:20]]
    rapport["permutation_methode"] = (
        "moyenne sur les 5 plis de test ; l'ecart type rapporte est celui des "
        "moyennes entre plis, non celui des repetitions a l'interieur d'un pli")

    # comparaison : la meme mesure en echantillon, comme reference
    m_plein = modele_xgb().fit(X, y)
    moy_dedans = np.abs(shap.TreeExplainer(m_plein).shap_values(X)).mean(axis=0)
    ordre_dedans = np.argsort(moy_dedans)[::-1]
    rang_hors = {noms[i]: r + 1 for r, i in enumerate(ordre)}
    rapport["shap_en_echantillon_pour_comparaison"] = {
        "methode": ("modele ajuste sur tout le jeu puis explique sur ce meme "
                    "jeu ; conserve a titre de comparaison seulement"),
        "top10": [{"gene": noms[i],
                   "shap_moyen_absolu": round(float(moy_dedans[i]), 5),
                   "rang_hors_echantillon": rang_hors.get(noms[i])}
                  for i in ordre_dedans[:10]],
        "genes_communs_aux_deux_top10": len(
            {noms[i] for i in ordre_dedans[:10]} & {noms[i] for i in ordre[:10]}),
    }
    print(f"     genes communs aux deux classements de tete : "
          f"{rapport['shap_en_echantillon_pour_comparaison']['genes_communs_aux_deux_top10']}/10")

    rang = {noms[i]: int(r) + 1 for r, i in enumerate(ordre)}
    rapport["rang_des_carbapenemases"] = {
        c: rang.get(c) for c in CARBAPENEMASES if c in rang}
    print(f"     rangs SHAP des carbapenemases : {rapport['rang_des_carbapenemases']}")

    # 2. calibration
    print("  2/3 calibration")
    frac, moy_pred = calibration_curve(y, prob, n_bins=10, strategy="quantile")
    rapport["calibration"] = {
        "brier": round(float(brier_score_loss(y, prob)), 5),
        "brier_du_taux_de_base": round(float(brier_score_loss(
            y, np.full_like(prob, y.mean()))), 5),
        "courbe": [{"proba_moyenne_predite": round(float(a), 4),
                    "part_observee_de_resistants": round(float(b), 4)}
                   for a, b in zip(moy_pred, frac)],
    }
    print(f"     Brier {rapport['calibration']['brier']:.4f} "
          f"(taux de base {rapport['calibration']['brier_du_taux_de_base']:.4f})")

    # 3. erreurs
    print("  3/3 analyse des erreurs")
    mc = confusion_matrix(y, pred)
    rapport["matrice_de_confusion"] = {
        "vrais_sensibles": int(mc[0, 0]), "faux_resistants": int(mc[0, 1]),
        "faux_sensibles": int(mc[1, 0]), "vrais_resistants": int(mc[1, 1])}

    idx = {n: i for i, n in enumerate(noms)}
    def porte_carbapenemase(k: int) -> bool:
        return any(X[k, idx[c]] > 0 for c in CARBAPENEMASES if c in idx)

    groupes_err = {
        "faux_sensibles": [k for k in range(len(y)) if y[k] == 1 and pred[k] == 0],
        "faux_resistants": [k for k in range(len(y)) if y[k] == 0 and pred[k] == 1],
        "vrais_resistants": [k for k in range(len(y)) if y[k] == 1 and pred[k] == 1],
        "vrais_sensibles": [k for k in range(len(y)) if y[k] == 0 and pred[k] == 0],
    }
    rapport["erreurs_par_genotype"] = {}
    for nom, lot in groupes_err.items():
        if not lot:
            continue
        avec = sum(1 for k in lot if porte_carbapenemase(k))
        st = collections.Counter(groupes[k] for k in lot).most_common(3)
        rapport["erreurs_par_genotype"][nom] = {
            "n": len(lot),
            "portant_une_carbapenemase_annotee": avec,
            "part_pct": round(avec * 100 / len(lot), 1),
            "clones_les_plus_representes": [[s, n] for s, n in st]}
        print(f"     {nom:18s} n={len(lot):5d} · "
              f"{avec * 100 / len(lot):5.1f} % portent une carbapenemase annotee")

    (RESULTATS / f"pilier4_{args.cible}.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    print()
    print("  ── dix variables les plus influentes (Shapley)")
    for e in rapport["shap_top20"][:10]:
        print(f"     {e['gene']:16s} {e['shap_moyen_absolu']:.4f}  "
              f"present chez {e['presence_pct']:5.1f} % des genomes")
    print()
    print(f"  rapport : results/pilier4_{args.cible}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
