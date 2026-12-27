"""Pilier 5 : que sait le genotype de la provenance de l'isolat ?

Ce pilier ne cherche pas a construire un outil. Predire le pays d'origine d'une
souche a partir de ses genes de resistance n'a aucun usage : on connait le pays,
c'est le phenotype qu'on voudrait connaitre. La prediction des metadonnees sert
ici de revelateur. Si le genotype predit la provenance, c'est que la provenance
est inscrite dans le genotype, et alors un modele entraine a predire la
resistance peut lire la provenance a la place.

Trois regimes de decoupage sont compares, du plus permissif au plus severe :

  aleatoire            cinq plis tires au hasard ;
  groupe_par_mlst      aucun type MLST des deux cotes ;
  groupe_par_lot       aucun lot de soumission des deux cotes.

Le troisieme est nouveau. Il repond a une objection que le second ne couvre
pas : un lot de soumission reunit des genomes sequences, assembles et annotes
par la meme equipe, avec les memes protocoles. Deux genomes du meme lot se
ressemblent pour des raisons qui ne sont pas biologiques.

La derniere partie reprend la prediction de resistance du pilier 1 sous ce
troisieme regime. Elle peut contredire le chiffre publie ; c'est son objet.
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
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold

# Import d'un module frere : « python3 -I » retire le repertoire du script
# de sys.path, il faut donc l'y remettre explicitement.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compat import regression_logistique  # noqa: E402

try:
    from xgboost import XGBClassifier
except ImportError:  # pragma: no cover
    XGBClassifier = None

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data"
RESULTATS = RACINE / "results"
GRAINE = 20261227

# En deca de ce nombre de genomes, une classe ne permet pas d'estimer une
# performance par classe qui veuille dire quelque chose.
MIN_PAR_CLASSE = 40
MIN_PAR_CLASSE_ANNEE = 80
REGIMES = ("aleatoire", "groupe_par_mlst", "groupe_par_lot")


# --------------------------------------------------------------------------
# chargement
# --------------------------------------------------------------------------
def charger() -> tuple[np.ndarray, list[str], dict[str, dict]]:
    """Matrice de presence de genes, noms des genes, metadonnees par genome."""
    genomes = {}
    with (RESULTATS / "jeu_genomes.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            genomes[r["genome_id"]] = r

    # Le lot de soumission ne figure pas dans le jeu construit : il vient du
    # telechargement brut.
    brut = {x["genome_id"]: x for x in
            json.loads((DONNEES / "bvbrc_genomes.json").read_text(encoding="utf-8"))}
    for gid, meta in genomes.items():
        meta["lot"] = (brut.get(gid) or {}).get("bioproject_accession") or ""

    with (RESULTATS / "matrice_genes.csv").open(encoding="utf-8") as f:
        lecteur = csv.reader(f)
        noms = next(lecteur)[1:]
        lignes = {r[0]: [int(v) for v in r[1:]] for r in lecteur}

    ordre = [g for g in lignes if g in genomes]
    X = np.array([lignes[g] for g in ordre], dtype=float)
    meta = {g: genomes[g] for g in ordre}
    return X, noms, meta, ordre


def modeles(graine: int, multiclasse: bool) -> dict:
    """Trois modeles et un temoin. Le temoin doit rester au niveau du hasard."""
    m = {
        "Hasard stratifie": DummyClassifier(strategy="stratified", random_state=graine),
        "Regression logistique": regression_logistique(max_iter=4000),
        "Foret aleatoire": RandomForestClassifier(
            n_estimators=400, min_samples_leaf=2, random_state=graine, n_jobs=-1),
    }
    if XGBClassifier is not None and not multiclasse:
        m["XGBoost"] = XGBClassifier(
            n_estimators=400, max_depth=5, learning_rate=0.08, subsample=0.9,
            colsample_bytree=0.9, reg_lambda=1.0, tree_method="hist",
            random_state=graine, n_jobs=-1, eval_metric="logloss")
    return m


# --------------------------------------------------------------------------
# validation
# --------------------------------------------------------------------------
def plis_du_regime(X, y, mlst, lots, regime: str, graine: int):
    if regime == "aleatoire":
        return StratifiedKFold(n_splits=5, shuffle=True,
                               random_state=graine).split(X, y), None
    groupes = mlst if regime == "groupe_par_mlst" else lots
    decoupe = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=graine)
    return decoupe.split(X, y, groups=groupes), groupes


def valider(X, y, mlst, lots, regime: str, graine: int, multiclasse: bool) -> dict:
    plis, groupes = plis_du_regime(X, y, mlst, lots, regime, graine)
    scores = collections.defaultdict(lambda: collections.defaultdict(list))
    recouvrement_groupe, recouvrement_classe, plis_degeneres = [], [], 0

    for app, test in plis:
        if groupes is not None:
            vus = set(groupes[app])
            recouvrement_groupe.append(float(np.mean([g in vus for g in groupes[test]])))
        # Part des genomes de test dont la CLASSE est representee en
        # apprentissage. Sous groupement par lot, un pays absent du jeu
        # d'apprentissage ne peut pas etre predit : la mesure le dit.
        classes_vues = set(y[app])
        recouvrement_classe.append(float(np.mean([c in classes_vues for c in y[test]])))
        if len(classes_vues) < 2:
            plis_degeneres += 1
            continue

        for nom, mod in modeles(graine, multiclasse).items():
            mod.fit(X[app], y[app])
            pred = mod.predict(X[test])
            scores[nom]["exactitude_equilibree"].append(
                balanced_accuracy_score(y[test], pred))
            scores[nom]["f1_macro"].append(
                f1_score(y[test], pred, average="macro", zero_division=0))
            if not multiclasse:
                prob = mod.predict_proba(X[test])[:, 1]
                if len(set(y[test])) == 2:
                    scores[nom]["roc_auc"].append(roc_auc_score(y[test], prob))

    sortie = {
        "part_test_dont_la_classe_est_vue_en_apprentissage":
            round(float(np.mean(recouvrement_classe)), 4) if recouvrement_classe else None,
        "plis_ecartes_faute_de_deux_classes": plis_degeneres,
        "modeles": {nom: {k: round(float(np.mean(v)), 4) for k, v in d.items()}
                    for nom, d in scores.items()},
    }
    if recouvrement_groupe:
        sortie["part_test_dont_le_groupe_est_vu_en_apprentissage"] = round(
            float(np.mean(recouvrement_groupe)), 4)
    return sortie


def moyenner(rapports: list[dict]) -> dict:
    """Moyenne de plusieurs graines, en gardant l'ecart entre repetitions."""
    base = dict(rapports[0])
    base["modeles"] = {}
    for nom in rapports[0]["modeles"]:
        base["modeles"][nom] = {}
        for mesure in rapports[0]["modeles"][nom]:
            vals = [r["modeles"][nom][mesure] for r in rapports
                    if mesure in r["modeles"].get(nom, {})]
            base["modeles"][nom][mesure] = {
                "moyenne": round(float(np.mean(vals)), 4),
                "ecart_type_entre_repetitions": round(float(np.std(vals)), 4)}
    return base


# --------------------------------------------------------------------------
# description de la structure du jeu
# --------------------------------------------------------------------------
def decrire_structure(meta: dict, ordre: list[str]) -> dict:
    lignes = [meta[g] for g in ordre]
    pays_par_lot = collections.defaultdict(collections.Counter)
    st_par_lot = collections.defaultdict(set)
    for l in lignes:
        if l["pays"].strip():
            pays_par_lot[l["lot"]][l["pays"]] += 1
        if l["mlst_st"]:
            st_par_lot[l["mlst_st"]].add(l["lot"])

    # Trois lots n'ont aucun pays renseigne : les compter comme « un seul
    # pays » serait faux. On distingue donc le nombre total de lots de ceux
    # qui portent au moins un pays connu.
    tous_les_lots = {l["lot"] for l in lignes}
    monopays = sum(1 for c in pays_par_lot.values() if len(c) == 1)
    st_multi = sum(1 for b in st_par_lot.values() if len(b) > 1)

    r_par_pays = {}
    for l in lignes:
        if l["pays"].strip() and l["pheno_meropenem"] in ("Resistant", "Susceptible"):
            d = r_par_pays.setdefault(l["pays"], {"n": 0, "R": 0})
            d["n"] += 1
            d["R"] += l["pheno_meropenem"] == "Resistant"
    pays_assez = {p: {**d, "part_R_pct": round(100 * d["R"] / d["n"], 1)}
                  for p, d in r_par_pays.items() if d["n"] >= 40}

    r_par_lot = {}
    for l in lignes:
        if l["pheno_meropenem"] in ("Resistant", "Susceptible"):
            d = r_par_lot.setdefault(l["lot"], {"n": 0, "R": 0})
            d["n"] += 1
            d["R"] += l["pheno_meropenem"] == "Resistant"
    gros = {b: {**d, "part_R_pct": round(100 * d["R"] / d["n"], 1)}
            for b, d in r_par_lot.items() if d["n"] >= 40}

    hotes = collections.Counter(l["hote"] for l in lignes if l["hote"].strip())
    return {
        "lots_de_soumission": len(tous_les_lots),
        "lots_portant_au_moins_un_pays_connu": len(pays_par_lot),
        "lots_a_pays_connu_ne_contenant_qu_un_seul_pays": monopays,
        "resistance_meropenem_par_pays": dict(sorted(
            pays_assez.items(), key=lambda kv: -kv[1]["n"])),
        "types_mlst": len(st_par_lot),
        "types_mlst_presents_dans_plus_d_un_lot": st_multi,
        "part_des_mlst_confines_a_un_lot": round(1 - st_multi / len(st_par_lot), 4),
        "resistance_meropenem_par_lot": dict(sorted(
            gros.items(), key=lambda kv: -kv[1]["n"])),
        "hote": {"valeurs_distinctes": len(hotes), "effectifs": dict(hotes)},
    }


# --------------------------------------------------------------------------
def preparer_cible(meta, ordre, champ, minimum):
    """Garde les classes assez nombreuses, renvoie indices et etiquettes."""
    valeurs = [meta[g][champ].strip() for g in ordre]
    comptes = collections.Counter(v for v in valeurs if v)
    gardees = {v for v, n in comptes.items() if n >= minimum}
    idx = [i for i, v in enumerate(valeurs) if v in gardees]
    etiquettes = sorted(gardees)
    code = {v: i for i, v in enumerate(etiquettes)}
    y = np.array([code[valeurs[i]] for i in idx])
    return np.array(idx), y, etiquettes, comptes


def analyser_cible(nom_cible, X, meta, ordre, champ, minimum, repetitions=3):
    idx, y, etiquettes, comptes = preparer_cible(meta, ordre, champ, minimum)
    if len(etiquettes) < 2:
        return {"impossible": True, "motif": f"{len(etiquettes)} classe(s) retenue(s)",
                "effectifs_observes": dict(comptes)}

    Xc = X[idx]
    mlst = np.array([meta[ordre[i]]["mlst_st"] for i in idx])
    lots = np.array([meta[ordre[i]]["lot"] for i in idx])
    print(f"\n  ══ {nom_cible} : {len(y)} genomes, {len(etiquettes)} classes")
    for i, e in enumerate(etiquettes):
        print(f"       {e:18s} n={int((y == i).sum()):4d}")

    rapport = {
        "champ": champ,
        "n_genomes": int(len(y)),
        "classes": {e: int((y == i).sum()) for i, e in enumerate(etiquettes)},
        "classes_ecartees_sous_le_seuil": {v: n for v, n in comptes.items()
                                           if v not in etiquettes},
        "seuil_par_classe": minimum,
        "regimes": {},
    }
    for regime in REGIMES:
        par_graine = [valider(Xc, y, mlst, lots, regime, GRAINE + i, True)
                      for i in range(repetitions)]
        agg = moyenner(par_graine)
        rapport["regimes"][regime] = agg
        couv = agg["part_test_dont_la_classe_est_vue_en_apprentissage"]
        grp = agg.get("part_test_dont_le_groupe_est_vu_en_apprentissage")
        print(f"     ── {regime}  (classe vue en apprentissage : {couv:.1%}"
              + (f" · groupe vu : {grp:.1%})" if grp is not None else ")"))
        for m, d in agg["modeles"].items():
            print(f"          {m:24s} exactitude equilibree {d['exactitude_equilibree']['moyenne']:.4f}"
                  f"  ·  F1 macro {d['f1_macro']['moyenne']:.4f}")
    return rapport


def intervalle_par_reechantillonnage(y, prob, groupes, tirages=2000,
                                     graine=GRAINE) -> dict:
    """Intervalle de confiance a 95 % de l'aire sous la courbe ROC.

    Le reechantillonnage porte sur les GROUPES, non sur les genomes. Deux
    genomes du meme clone ne sont pas des observations independantes : tirer des
    genomes un a un traiterait 191 isolats de ST2096 comme 191 informations
    distinctes et donnerait un intervalle trop etroit. En tirant des clones
    entiers avec remise, l'intervalle reflete l'incertitude sur la composition
    en lignees du jeu, qui est la source de variation dominante ici.
    """
    rng = np.random.default_rng(graine)
    index_par_groupe: dict[str, list[int]] = collections.defaultdict(list)
    for i, g in enumerate(groupes):
        index_par_groupe[g].append(i)
    cles = list(index_par_groupe)

    aires = []
    for _ in range(tirages):
        choix = rng.choice(len(cles), size=len(cles), replace=True)
        idx = [i for c in choix for i in index_par_groupe[cles[c]]]
        yy = y[idx]
        if len(set(yy)) < 2:
            continue
        aires.append(roc_auc_score(yy, prob[idx]))
    if len(aires) < tirages // 2:
        return {"echec": "trop de tirages degeneres"}
    bas, haut = np.percentile(aires, [2.5, 97.5])
    return {"roc_auc": round(float(roc_auc_score(y, prob)), 4),
            "ic95_bas": round(float(bas), 4),
            "ic95_haut": round(float(haut), 4),
            "tirages_retenus": len(aires),
            "unite_de_reechantillonnage": "groupe du regime, non genome"}


def resistance_sous_groupement_par_lot(X, meta, ordre, cible, repetitions=5):
    """Reprise du pilier 1 sous le regime le plus severe."""
    idx = [i for i, g in enumerate(ordre)
           if meta[g][f"pheno_{cible}"] in ("Resistant", "Susceptible")
           and meta[g]["mlst_st"]]
    idx = np.array(idx)
    y = np.array([1 if meta[ordre[i]][f"pheno_{cible}"] == "Resistant" else 0
                  for i in idx])
    Xc = X[idx]
    mlst = np.array([meta[ordre[i]]["mlst_st"] for i in idx])
    lots = np.array([meta[ordre[i]]["lot"] for i in idx])
    print(f"\n  ══ Resistance ({cible}) sous les trois regimes : "
          f"{len(y)} genomes, {int(y.sum())} resistants, {len(set(lots))} lots")

    rapport = {"cible": cible, "n_genomes": int(len(y)),
               "n_resistants": int(y.sum()), "n_lots": len(set(lots)),
               "regimes": {}}
    for regime in REGIMES:
        agg = moyenner([valider(Xc, y, mlst, lots, regime, GRAINE + i, False)
                        for i in range(repetitions)])
        # predictions hors echantillon sur une seule partition, pour l'IC
        plis, groupes = plis_du_regime(Xc, y, mlst, lots, regime, GRAINE)
        prob = np.zeros(len(y))
        for app, test in plis:
            m = modeles(GRAINE, False).get("XGBoost") or \
                modeles(GRAINE, False)["Foret aleatoire"]
            m.fit(Xc[app], y[app])
            prob[test] = m.predict_proba(Xc[test])[:, 1]
        unite = groupes if groupes is not None else np.arange(len(y)).astype(str)
        agg["intervalle_de_confiance"] = intervalle_par_reechantillonnage(
            y, prob, unite)
        rapport["regimes"][regime] = agg
        grp = agg.get("part_test_dont_le_groupe_est_vu_en_apprentissage")
        ic = agg["intervalle_de_confiance"]
        print(f"     ── {regime}" + (f"  (groupe vu : {grp:.1%})" if grp is not None else "")
              + (f"  ·  IC95 [{ic['ic95_bas']:.4f} ; {ic['ic95_haut']:.4f}]"
                 if "ic95_bas" in ic else ""))
        for m, d in agg["modeles"].items():
            if "roc_auc" in d:
                print(f"          {m:24s} ROC AUC {d['roc_auc']['moyenne']:.4f} "
                      f"(+-{d['roc_auc']['ecart_type_entre_repetitions']:.4f})")
    return rapport


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cible", default="meropenem")
    args = ap.parse_args()

    X, noms, meta, ordre = charger()
    print(f"  {X.shape[0]} genomes, {X.shape[1]} genes")

    structure = decrire_structure(meta, ordre)
    print(f"  {structure['lots_de_soumission']} lots de soumission ; parmi les "
          f"{structure['lots_portant_au_moins_un_pays_connu']} qui portent un pays connu, "
          f"{structure['lots_a_pays_connu_ne_contenant_qu_un_seul_pays']} n'en contiennent qu'un")
    print(f"  {structure['part_des_mlst_confines_a_un_lot']:.1%} des types MLST "
          f"n'existent que dans un seul lot")
    h = structure["hote"]
    print(f"  hote : {h['valeurs_distinctes']} valeur(s) distincte(s) -> "
          f"{'cible impossible' if h['valeurs_distinctes'] < 2 else 'cible possible'}")

    rapport = {
        "calcule_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "graine": GRAINE,
        "structure_du_jeu": structure,
        "cibles": {},
    }
    rapport["cibles"]["pays"] = analyser_cible(
        "PAYS", X, meta, ordre, "pays", MIN_PAR_CLASSE)
    rapport["cibles"]["annee"] = analyser_cible(
        "ANNEE", X, meta, ordre, "annee", MIN_PAR_CLASSE_ANNEE)
    rapport["cibles"]["hote"] = analyser_cible(
        "HOTE", X, meta, ordre, "hote", MIN_PAR_CLASSE)
    rapport["resistance_sous_les_trois_regimes"] = resistance_sous_groupement_par_lot(
        X, meta, ordre, args.cible)

    sortie = RESULTATS / "pilier5_metadonnees.json"
    sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=2),
                      encoding="utf-8")
    print(f"\n  rapport : {sortie.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
