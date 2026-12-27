#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pilier 2, premiere moitie — representations ESM-2 des beta-lactamases.

Chaque sequence proteique distincte est passee dans ESM-2 (650 M de
parametres, 33 couches). La representation retenue est la moyenne des etats
caches de la derniere couche sur les residus, hors jetons de debut et de fin :
un vecteur de 1280 nombres par proteine.

Seules les sequences distinctes sont calculees. Une proteine portee par mille
genomes n'est passee qu'une fois dans le modele.

Le resultat est ecrit dans results/embeddings_esm2.npz, avec la liste des
empreintes md5 dans le meme ordre que les lignes.

Usage : python3 scripts/pilier2_embeddings.py [--lot 4]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data"
RESULTATS = RACINE / "results"
LONGUEUR_MAX = 1022  # limite de contexte d'ESM-2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lot", type=int, default=4)
    args = ap.parse_args()

    seqs: dict[str, str] = json.loads(
        (DONNEES / "bvbrc_sequences_proteiques.json").read_text(encoding="utf-8"))
    seqs = {m: s for m, s in seqs.items() if s}
    md5s = sorted(seqs)
    print(f"  {len(md5s)} sequences proteiques distinctes")
    longueurs = [len(seqs[m]) for m in md5s]
    print(f"  longueurs : {min(longueurs)}-{max(longueurs)} aa, "
          f"mediane {int(np.median(longueurs))}")
    tronquees = sum(1 for n in longueurs if n > LONGUEUR_MAX)
    if tronquees:
        print(f"  {tronquees} sequences depassent {LONGUEUR_MAX} aa et seront tronquees")

    import esm
    print("  chargement d'ESM-2 650M")
    modele, alphabet = esm.pretrained.esm2_t33_650M_UR50D()
    modele.eval()
    torch.set_num_threads(4)
    convertir = alphabet.get_batch_converter()

    vecteurs = np.zeros((len(md5s), 1280), dtype=np.float32)
    debut = time.time()
    with torch.no_grad():
        for i in range(0, len(md5s), args.lot):
            lot = md5s[i:i + args.lot]
            donnees = [(m, seqs[m][:LONGUEUR_MAX]) for m in lot]
            _, _, jetons = convertir(donnees)
            sortie = modele(jetons, repr_layers=[33], return_contacts=False)
            cache = sortie["representations"][33]
            for j, m in enumerate(lot):
                n = len(seqs[m][:LONGUEUR_MAX])
                # on ecarte le jeton de debut (0) et le jeton de fin (n+1)
                vecteurs[i + j] = cache[j, 1:n + 1].mean(0).numpy()
            if (i // args.lot) % 25 == 0:
                fait = min(i + args.lot, len(md5s))
                ecoule = time.time() - debut
                reste = ecoule / max(1, fait) * (len(md5s) - fait)
                print(f"    {fait}/{len(md5s)} · {ecoule / 60:.1f} min ecoulees, "
                      f"~{reste / 60:.1f} min restantes", flush=True)

    RESULTATS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(RESULTATS / "embeddings_esm2.npz",
                        md5=np.array(md5s), vecteurs=vecteurs)
    manifeste = {
        "calcule_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "modele": "esm2_t33_650M_UR50D",
        "couche": 33,
        "agregation": "moyenne sur les residus, hors jetons de debut et de fin",
        "dimension": 1280,
        "sequences": len(md5s),
        "sequences_tronquees": tronquees,
        "longueur_max": LONGUEUR_MAX,
        "duree_minutes": round((time.time() - debut) / 60, 1),
    }
    (RESULTATS / "embeddings_manifeste.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n  {len(md5s)} vecteurs de dimension 1280 en "
          f"{manifeste['duree_minutes']} min")
    print("  results/embeddings_esm2.npz")
    return 0


if __name__ == "__main__":
    sys.exit(main())
