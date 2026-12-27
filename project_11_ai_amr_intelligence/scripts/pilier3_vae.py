#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pilier 3 — autoencodeur variationnel sur les representations de proteines.

CE QUE CE SCRIPT NE FAIT PAS, ET NE DOIT PAS FAIRE

Il ne produit aucune sequence d'acides amines. Le modele travaille de bout en
bout dans l'espace des representations ESM-2 : il apprend la distribution de
vecteurs de 1280 nombres, et il en echantillonne de nouveaux. Aucun decodeur
vers des acides amines n'est entraine, et rien ici ne permet de fabriquer ou
d'ameliorer une beta-lactamase. L'objet d'etude est la methode generative
elle-meme et ses limites, pas la creation de determinants de resistance.

CE QU'IL FAIT

  1. entraine un autoencodeur variationnel a reconstruire les representations ;
  2. regarde si l'espace latent separe les enzymes qui hydrolysent les
     carbapenemes de celles qui ne les hydrolysent pas, alors que l'etiquette
     n'a jamais ete fournie au modele ;
  3. echantillonne de nouveaux points et compare leur distribution a la vraie :
     moyennes, variances, correlations, et surtout distance au plus proche
     voisin reel, qui dit si le modele recopie son jeu d'apprentissage ;
  4. mesure ce que valent ces points synthetiques : un classifieur entraine sur
     des donnees synthetiques est teste sur des donnees reelles.

Usage : python3 scripts/pilier3_vae.py [--latent 32] [--epoques 300]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data"
RESULTATS = RACINE / "results"
GRAINE = 20261227

# Familles qui hydrolysent les carbapenemes, reperees dans le texte du produit
# annote. L'etiquette ne sert qu'a inspecter l'espace latent apres coup ; elle
# n'entre jamais dans l'apprentissage.
MOTIF_CARBAPENEMASE = re.compile(
    r"\b(KPC|NDM|VIM|IMP|OXA-48|OXA-181|OXA-232|OXA-23|OXA-24|OXA-58|"
    r"carbapenem-hydrolyzing|carbapenemase)\b", re.I)


class VAE(nn.Module):
    def __init__(self, entree: int, latent: int, cache: int = 256):
        super().__init__()
        self.enc = nn.Sequential(
            nn.Linear(entree, 512), nn.ReLU(),
            nn.Linear(512, cache), nn.ReLU())
        self.mu = nn.Linear(cache, latent)
        self.logvar = nn.Linear(cache, latent)
        self.dec = nn.Sequential(
            nn.Linear(latent, cache), nn.ReLU(),
            nn.Linear(cache, 512), nn.ReLU(),
            nn.Linear(512, entree))

    def encoder(self, x):
        h = self.enc(x)
        return self.mu(h), self.logvar(h)

    def forward(self, x):
        mu, logvar = self.encoder(x)
        std = torch.exp(0.5 * logvar)
        z = mu + std * torch.randn_like(std)
        return self.dec(z), mu, logvar


def entrainer_vae(Xapp: np.ndarray, latent: int, beta: float, epoques: int,
                  graine: int, Xval: np.ndarray | None = None):
    """Entraine un VAE sur Xapp seul. Renvoie le modele et l'historique.

    Xapp doit deja etre normalise avec des statistiques calculees sur Xapp
    uniquement : cette fonction ne normalise rien, pour que l'appelant reste
    responsable de ne pas faire fuir les statistiques du jeu de validation.
    """
    torch.manual_seed(graine)
    modele = VAE(Xapp.shape[1], latent)
    opt = torch.optim.Adam(modele.parameters(), lr=1e-3)
    Ta = torch.tensor(Xapp)
    Tv = torch.tensor(Xval) if Xval is not None else None
    historique = []
    for ep in range(epoques):
        modele.train()
        idx = torch.randperm(len(Ta))
        perte_tot = 0.0
        for i in range(0, len(Ta), 64):
            lot = Ta[idx[i:i + 64]]
            rec, mu, logvar = modele(lot)
            p_rec = nn.functional.mse_loss(rec, lot, reduction="mean")
            p_kl = -0.5 * torch.mean(1 + logvar - mu.pow(2) - logvar.exp())
            perte = p_rec + beta * p_kl
            opt.zero_grad()
            perte.backward()
            opt.step()
            perte_tot += float(perte) * len(lot)
        if Tv is not None and (ep + 1) % 50 == 0:
            modele.eval()
            with torch.no_grad():
                rec, _, _ = modele(Tv)
                v_rec = float(nn.functional.mse_loss(rec, Tv))
            historique.append({"epoque": ep + 1,
                               "perte_apprentissage": round(perte_tot / len(Ta), 5),
                               "erreur_reconstruction_validation": round(v_rec, 5)})
            print(f"    epoque {ep + 1:4d} · apprentissage {perte_tot / len(Ta):.4f} "
                  f"· reconstruction validation {v_rec:.4f}")
    modele.eval()
    return modele, historique


def sonde_protocole_strict(X: np.ndarray, etiquettes: np.ndarray, latent: int,
                           beta: float, epoques: int, graine: int) -> dict:
    """Sonde lineaire sous un protocole ou rien du pli de test n'est vu.

    Le protocole permissif, celui de la premiere version de ce pilier, calcule
    la normalisation sur tout le jeu puis entraine le VAE sur 85 % des points,
    avant d'evaluer une sonde en validation croisee sur l'espace latent de tous
    les points. L'etiquette ne fuit pas, mais les points de test ont participe a
    la construction de l'espace, et leurs statistiques a la normalisation.

    Ici, pour chaque pli : la normalisation est estimee sur le pli
    d'apprentissage seul, un VAE neuf y est entraine, le pli de test est ensuite
    projete dans l'espace obtenu, et la sonde n'apprend que sur l'apprentissage.
    Aucune information du pli de test n'intervient avant sa projection.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold

    decoupe = StratifiedKFold(n_splits=5, shuffle=True, random_state=graine)
    aires_latent, aires_brut = [], []
    for k, (app, test) in enumerate(decoupe.split(X, etiquettes), start=1):
        moy, ec = X[app].mean(0), X[app].std(0) + 1e-6
        Xa, Xt = (X[app] - moy) / ec, (X[test] - moy) / ec
        modele, _ = entrainer_vae(Xa, latent, beta, epoques, graine + k)
        with torch.no_grad():
            Za, _ = modele.encoder(torch.tensor(Xa))
            Zt, _ = modele.encoder(torch.tensor(Xt))
        sonde = LogisticRegression(max_iter=3000).fit(Za.numpy(), etiquettes[app])
        aires_latent.append(float(roc_auc_score(
            etiquettes[test], sonde.predict_proba(Zt.numpy())[:, 1])))
        brut = LogisticRegression(max_iter=3000).fit(Xa, etiquettes[app])
        aires_brut.append(float(roc_auc_score(
            etiquettes[test], brut.predict_proba(Xt)[:, 1])))
        print(f"    pli {k} · latent {aires_latent[-1]:.4f} "
              f"· brut {aires_brut[-1]:.4f}")
    return {
        "methode": ("normalisation, VAE et sonde entierement a l'interieur de "
                    "la validation croisee : pour chaque pli, les statistiques "
                    "de normalisation et le VAE sont estimes sur le seul pli "
                    "d'apprentissage, puis le pli de test est projete"),
        "roc_auc_depuis_l_espace_latent": {
            "moyenne": round(float(np.mean(aires_latent)), 4),
            "ecart_type_entre_plis": round(float(np.std(aires_latent)), 4),
            "par_pli": [round(v, 4) for v in aires_latent]},
        "roc_auc_depuis_les_representations_brutes": {
            "moyenne": round(float(np.mean(aires_brut)), 4),
            "ecart_type_entre_plis": round(float(np.std(aires_brut)), 4),
            "par_pli": [round(v, 4) for v in aires_brut]},
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--latent", type=int, default=32)
    ap.add_argument("--epoques", type=int, default=300)
    ap.add_argument("--beta", type=float, default=0.5)
    args = ap.parse_args()

    torch.manual_seed(GRAINE)
    np.random.seed(GRAINE)

    paquet = np.load(RESULTATS / "embeddings_esm2.npz", allow_pickle=True)
    tous_md5 = list(paquet["md5"])
    toutes = paquet["vecteurs"].astype(np.float32)

    # Seules les enzymes de resistance entrent dans le modele. Les homologues
    # de repliement de la superfamille metallo-beta-lactamase sont des
    # proteines d'autres fonctions ; les melanger reviendrait a apprendre la
    # distribution d'un ensemble heteroclite.
    tri = json.loads(
        (RESULTATS / "tri_betalactamases.json").read_text(encoding="utf-8"))
    enzymes = set(tri["md5_enzymes_de_resistance"])
    garde = [i for i, m in enumerate(tous_md5) if m in enzymes]
    md5s = [tous_md5[i] for i in garde]
    X = toutes[garde]
    print(f"  {len(tous_md5)} representations ramenees, "
          f"{X.shape[0]} retenues comme enzymes de resistance "
          f"(dimension {X.shape[1]})")

    # etiquette d'inspection, jamais donnee au modele
    traits = json.loads(
        (DONNEES / "bvbrc_betalactamases.json").read_text(encoding="utf-8"))
    produit_par_md5: dict[str, str] = {}
    for t in traits:
        m = t.get("aa_sequence_md5")
        p = t.get("product") or ""
        if m and (m not in produit_par_md5 or MOTIF_CARBAPENEMASE.search(p)):
            produit_par_md5[m] = p
    est_carba = np.array([
        bool(MOTIF_CARBAPENEMASE.search(produit_par_md5.get(m, "")))
        for m in md5s])
    print(f"  dont {int(est_carba.sum())} annotees comme hydrolysant les "
          f"carbapenemes, {int((~est_carba).sum())} non")

    # PROTOCOLE PERMISSIF. La normalisation est ici calculee sur tout le jeu,
    # avant la separation : les statistiques du jeu de validation entrent donc
    # dans la mise a l'echelle. C'est conserve tel quel pour que le chiffre
    # publie reste comparable, et double par sonde_protocole_strict(), qui
    # refait la mesure sans cette approximation. L'ecart entre les deux est
    # rapporte dans le JSON.
    moy, ec = X.mean(0), X.std(0) + 1e-6
    Xn = (X - moy) / ec
    rng = np.random.default_rng(GRAINE)
    perm = rng.permutation(len(Xn))
    coupe = int(0.85 * len(Xn))
    app, val = perm[:coupe], perm[coupe:]
    Ta = torch.tensor(Xn[app])
    Tv = torch.tensor(Xn[val])

    modele = VAE(X.shape[1], args.latent)
    opt = torch.optim.Adam(modele.parameters(), lr=1e-3)
    torch.set_num_threads(4)

    print(f"  entrainement : latent {args.latent}, beta {args.beta}, "
          f"{args.epoques} epoques")
    historique = []
    for ep in range(args.epoques):
        modele.train()
        idx = torch.randperm(len(Ta))
        perte_tot = 0.0
        for i in range(0, len(Ta), 64):
            lot = Ta[idx[i:i + 64]]
            rec, mu, logvar = modele(lot)
            p_rec = nn.functional.mse_loss(rec, lot, reduction="mean")
            p_kl = -0.5 * torch.mean(1 + logvar - mu.pow(2) - logvar.exp())
            perte = p_rec + args.beta * p_kl
            opt.zero_grad()
            perte.backward()
            opt.step()
            perte_tot += float(perte) * len(lot)
        if (ep + 1) % 50 == 0:
            modele.eval()
            with torch.no_grad():
                rec, mu, logvar = modele(Tv)
                v_rec = float(nn.functional.mse_loss(rec, Tv))
            historique.append({"epoque": ep + 1,
                               "perte_apprentissage": round(perte_tot / len(Ta), 5),
                               "erreur_reconstruction_validation": round(v_rec, 5)})
            print(f"    epoque {ep + 1:4d} · apprentissage {perte_tot / len(Ta):.4f} "
                  f"· reconstruction validation {v_rec:.4f}")

    modele.eval()
    rapport: dict = {
        "calcule_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "avertissement": ("Aucune sequence d'acides amines n'est produite. Le "
                          "modele echantillonne dans l'espace des representations "
                          "ESM-2 uniquement."),
        "n_representations": int(X.shape[0]), "dimension": int(X.shape[1]),
        "dimension_latente": args.latent, "beta": args.beta,
        "epoques": args.epoques, "graine": GRAINE,
        "historique": historique,
    }

    # 2. l'espace latent separe-t-il les carbapenemases, sans l'avoir appris ?
    with torch.no_grad():
        mu_tout, _ = modele.encoder(torch.tensor(Xn))
    Z = mu_tout.numpy()
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import cross_val_predict
    if est_carba.sum() >= 20 and (~est_carba).sum() >= 20:
        sonde = LogisticRegression(max_iter=3000)
        prob = cross_val_predict(sonde, Z, est_carba.astype(int), cv=5,
                                 method="predict_proba")[:, 1]
        auc_latent = float(roc_auc_score(est_carba.astype(int), prob))
        prob_brut = cross_val_predict(LogisticRegression(max_iter=3000), Xn,
                                      est_carba.astype(int), cv=5,
                                      method="predict_proba")[:, 1]
        auc_brut = float(roc_auc_score(est_carba.astype(int), prob_brut))
        rapport["separation_des_carbapenemases"] = {
            "protocole": "permissif",
            "reserve": ("le VAE a vu 85 % des points evalues et la "
                        "normalisation a ete calculee sur tous : voir "
                        "separation_des_carbapenemases_protocole_strict"),
            "methode": ("sonde lineaire en validation croisee a 5 plis ; "
                        "l'etiquette n'a jamais servi a l'entrainement du VAE"),
            "roc_auc_depuis_l_espace_latent": round(auc_latent, 4),
            "roc_auc_depuis_les_representations_brutes": round(auc_brut, 4),
            "n_carbapenemases": int(est_carba.sum()),
            "n_autres": int((~est_carba).sum())}
        print(f"  sonde lineaire : latent {auc_latent:.4f} · "
              f"representations brutes {auc_brut:.4f}")

        print("  protocole strict : VAE et normalisation refaits par pli")
        # Le protocole strict entraine cinq VAE de plus et consomme donc du
        # hasard. Sans cette precaution, les mesures qui suivent (distances et
        # sonde sur points synthetiques) changeraient du seul fait d'avoir
        # ajoute une mesure a cote, et ne seraient plus comparables aux
        # chiffres deja publies. L'etat des generateurs est donc restaure.
        etat_torch = torch.get_rng_state()
        etat_numpy = np.random.get_state()
        strict = sonde_protocole_strict(X, est_carba.astype(int), args.latent,
                                        args.beta, args.epoques, GRAINE)
        torch.set_rng_state(etat_torch)
        np.random.set_state(etat_numpy)
        strict["protocole"] = "strict"
        rapport["separation_des_carbapenemases_protocole_strict"] = strict
        ecart = (auc_latent
                 - strict["roc_auc_depuis_l_espace_latent"]["moyenne"])
        rapport["ecart_entre_protocoles_de_la_sonde"] = {
            "permissif": round(auc_latent, 4),
            "strict": strict["roc_auc_depuis_l_espace_latent"]["moyenne"],
            "surestimation_du_protocole_permissif": round(ecart, 4)}
        print(f"  sonde stricte : latent "
              f"{strict['roc_auc_depuis_l_espace_latent']['moyenne']:.4f} "
              f"· surestimation du protocole permissif {ecart:+.4f}")

    # 3. distribution des points synthetiques
    with torch.no_grad():
        z = torch.randn(len(Xn), args.latent)
        synth = modele.dec(z).numpy()
    reels = Xn
    rapport["comparaison_des_distributions"] = {
        "moyenne_ecart_absolu_par_dimension": round(
            float(np.abs(synth.mean(0) - reels.mean(0)).mean()), 5),
        "ecart_type_moyen_reel": round(float(reels.std(0).mean()), 5),
        "ecart_type_moyen_synthetique": round(float(synth.std(0).mean()), 5),
        "correlation_des_moyennes": round(
            float(np.corrcoef(synth.mean(0), reels.mean(0))[0, 1]), 5),
    }

    # memorisation : chaque point synthetique est-il une copie d'un point reel ?
    from sklearn.neighbors import NearestNeighbors
    nn_reel = NearestNeighbors(n_neighbors=2).fit(reels)
    d_synth, _ = nn_reel.kneighbors(synth, n_neighbors=1)
    d_reel, _ = nn_reel.kneighbors(reels, n_neighbors=2)
    d_reel = d_reel[:, 1]  # voisin le plus proche autre que soi-meme
    rapport["memorisation"] = {
        "distance_mediane_synthetique_au_plus_proche_reel": round(
            float(np.median(d_synth)), 4),
        "distance_mediane_entre_deux_reels_voisins": round(
            float(np.median(d_reel)), 4),
        "lecture": ("si la premiere valeur est nettement inferieure a la "
                    "seconde, le modele recopie son jeu d'apprentissage"),
    }
    print(f"  distance au plus proche reel : synthetique "
          f"{np.median(d_synth):.3f} · entre reels {np.median(d_reel):.3f}")

    # 4. a quoi servent ces points ? apprentissage sur synthetique, test sur reel
    if est_carba.sum() >= 20 and (~est_carba).sum() >= 20:
        with torch.no_grad():
            mu_app, _ = modele.encoder(torch.tensor(Xn[app]))
        sonde = LogisticRegression(max_iter=3000).fit(
            mu_app.numpy(), est_carba[app].astype(int))
        with torch.no_grad():
            z2 = torch.randn(4000, args.latent)
            synth2 = modele.dec(z2).numpy()
            mu_s, _ = modele.encoder(torch.tensor(synth2))
        etiq_synth = (sonde.predict_proba(mu_s.numpy())[:, 1] >= 0.5).astype(int)
        if len(set(etiq_synth)) > 1:
            modele_synth = LogisticRegression(max_iter=3000).fit(synth2, etiq_synth)
            auc_tr = float(roc_auc_score(
                est_carba[val].astype(int),
                modele_synth.predict_proba(Xn[val])[:, 1]))
            modele_reel = LogisticRegression(max_iter=3000).fit(
                Xn[app], est_carba[app].astype(int))
            auc_rr = float(roc_auc_score(
                est_carba[val].astype(int),
                modele_reel.predict_proba(Xn[val])[:, 1]))
            rapport["apprentissage_sur_synthetique"] = {
                "protocole": ("les points synthetiques sont etiquetes par une "
                              "sonde apprise sur le reel, puis un classifieur "
                              "est appris sur eux seuls et teste sur le reel"),
                "roc_auc_appris_sur_synthetique": round(auc_tr, 4),
                "roc_auc_appris_sur_reel": round(auc_rr, 4),
                "n_points_synthetiques": int(len(synth2))}
            print(f"  appris sur synthetique {auc_tr:.4f} · "
                  f"appris sur reel {auc_rr:.4f}")

    (RESULTATS / "pilier3_vae.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n  rapport : results/pilier3_vae.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
