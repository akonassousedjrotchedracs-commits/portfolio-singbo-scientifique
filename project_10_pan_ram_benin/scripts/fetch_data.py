#!/usr/bin/env python3
"""Telechargement du document source du projet 10.

Source unique : le Plan d'Action National multisectoriel de lutte contre la
Resistance aux Antimicrobiens en Republique du Benin, PAN-RAM 2019-2024.
C'est un document ministeriel beninois, signe conjointement par le Ministere
de la Sante, le Ministere de l'Agriculture, de l'Elevage et de la Peche et le
Ministere du Cadre de Vie et du Developpement Durable. Il est depose dans la
bibliotheque publique des plans d'action nationaux, qui en est l'hebergeur et
non l'auteur.

Le script est idempotent : un fichier deja present et de taille non nulle
n'est pas retelecharge. Il ecrit data/sources.json, qui porte pour chaque
fichier l'URL, la taille en octets et l'empreinte SHA-256, de sorte que
l'integrite du materiau puisse etre verifiee independamment.

Usage :
    python3 -I scripts/fetch_data.py
"""

from __future__ import annotations

import hashlib
import json
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "data" / "source"
SOURCES = RACINE / "data" / "sources.json"

AGENT = "portfolio-pan-ram-benin/1.0 (usage academique)"
DELAI = 180

DOCUMENTS = {
    "pan-ram-benin-2019-2024.pdf": {
        "titre": (
            "Plan d'Action National multisectoriel de lutte contre la "
            "Resistance aux Antimicrobiens en Republique du Benin, "
            "PAN-RAM Benin 2019-2024"
        ),
        "auteurs": (
            "Republique du Benin : Ministere de la Sante ; Ministere de "
            "l'Agriculture, de l'Elevage et de la Peche ; Ministere du Cadre "
            "de Vie et du Developpement Durable"
        ),
        "url": (
            "https://cdn.who.int/media/docs/default-source/"
            "antimicrobial-resistance/amr-spc-npm/nap-library/"
            "pan-ram-benin_2019-2024.pdf?sfvrsn=f8d14041_3&download=true"
        ),
    },
}


def empreinte(chemin: Path) -> str:
    """Empreinte SHA-256 du fichier."""
    h = hashlib.sha256()
    with chemin.open("rb") as flux:
        for bloc in iter(lambda: flux.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def telecharge(url: str, cible: Path) -> bool:
    """Telecharge l'URL vers la cible. Retourne True si le fichier est la."""
    if cible.exists() and cible.stat().st_size > 0:
        print(f"  deja present : {cible.name}")
        return True
    requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(requete, timeout=DELAI) as reponse:
            donnees = reponse.read()
    except (urllib.error.URLError, TimeoutError) as err:
        print(f"  ECHEC {cible.name} : {err}", file=sys.stderr)
        return False
    if not donnees.startswith(b"%PDF"):
        print(f"  ECHEC {cible.name} : la reponse n'est pas un PDF",
              file=sys.stderr)
        return False
    cible.write_bytes(donnees)
    print(f"  telecharge : {cible.name} ({len(donnees)} octets)")
    return True


def main() -> int:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    releve = {
        "consulte_le": date.today().isoformat(),
        "documents": [],
    }
    manquants = 0
    print(f"Documents sources ({len(DOCUMENTS)}) :")
    for nom, fiche in DOCUMENTS.items():
        cible = DOSSIER / nom
        if not telecharge(fiche["url"], cible):
            manquants += 1
            continue
        releve["documents"].append({
            "fichier": f"data/source/{nom}",
            "titre": fiche["titre"],
            "auteurs": fiche["auteurs"],
            "url": fiche["url"],
            "octets": cible.stat().st_size,
            "sha256": empreinte(cible),
        })
    SOURCES.parent.mkdir(parents=True, exist_ok=True)
    SOURCES.write_text(
        json.dumps(releve, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\nReleve ecrit : {SOURCES.relative_to(RACINE)}")
    if manquants:
        print(f"{manquants} document(s) manquant(s).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
