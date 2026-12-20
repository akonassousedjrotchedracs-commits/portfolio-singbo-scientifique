#!/usr/bin/env python3
"""Télécharge les sources du projet 09.

Deux sources, toutes deux publiques et citables :

1. Les listes nationales de médicaments essentiels (LNME) des pays d'Afrique de
   l'Ouest. Ce sont des documents ministériels nationaux — arrêtés, éditions
   datées — mis à disposition dans un dépôt international. Chaque fichier est
   l'acte officiel d'un pays, pas une estimation internationale.

2. Le registre nigérian des médicaments autorisés (NAFDAC Green Book), qui liste
   les produits ayant une autorisation de mise sur le marché au Nigeria.

Le script est idempotent : un fichier déjà présent n'est pas retéléchargé.
Il enregistre pour chaque source son URL, sa taille et son empreinte SHA-256,
afin que l'analyse soit rejouable à l'identique.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import TERMES_RECHERCHE

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
PDFS = DATA / "lnme"
AGENT = "portfolio-acces-antibiotiques/1.0 (usage academique)"

DEPOT = ("https://cdn.who.int/media/docs/default-source/essential-medicines/"
         "national-essential-medicines-lists-(neml)/afro_neml/")

# Pays d'Afrique de l'Ouest (CEDEAO + Mauritanie) et fichier de leur liste
# nationale. Les noms de fichier ont été établis par énumération du dépôt ;
# lorsqu'un pays dispose de plusieurs éditions, la plus récente est retenue.
LNME = {
    "Bénin":          "benin-2018.pdf",
    "Burkina Faso":   "burkina-faso-2023.pdf",
    "Cabo Verde":     "cabo-verde-2018.pdf",
    "Côte d'Ivoire":  "cote-d-ivoire_neml_2024_compressed.pdf",
    "Gambie":         "gambia_neml_2019.pdf",
    "Ghana":          "ghana_neml_2017.pdf",
    "Guinée":         "guinea-2021.pdf",
    "Guinée-Bissau":  "guinea-bissau-neml-2024.pdf",
    "Libéria":        "liberia_neml_2023.pdf",
    "Mali":           "mali_neml_2024_compressed.pdf",
    "Mauritanie":     "mauritania-2021.pdf",
    "Niger":          "niger-2018.pdf",
    "Nigeria":        "nigeria-2020.pdf",
    "Sénégal":        "senegal-2022.pdf",
    "Sierra Leone":   "sierra-leone-2021.pdf",
}
# Le Togo est membre de la CEDEAO mais aucune liste nationale n'a été trouvée
# dans le dépôt : son absence est un résultat, pas un oubli.
SANS_LISTE = ["Togo"]

NAFDAC = "https://greenbook.nafdac.gov.ng/"


def empreinte(chemin: Path) -> str:
    h = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def telecharge(url: str, cible: Path) -> bool:
    """Renvoie True si le fichier a été téléchargé, False s'il existait déjà."""
    if cible.exists() and cible.stat().st_size > 0:
        return False
    cible.parent.mkdir(parents=True, exist_ok=True)
    requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(requete, timeout=180) as reponse:
        cible.write_bytes(reponse.read())
    time.sleep(1.0)
    return True


def listes_nationales() -> list[dict]:
    fiches = []
    for pays, fichier in LNME.items():
        url = DEPOT + urllib.parse.quote(fichier)
        cible = PDFS / fichier
        neuf = telecharge(url, cible)
        annee = "".join(c for c in fichier if c.isdigit())[-4:]
        fiches.append({
            "pays": pays,
            "fichier": fichier,
            "annee_liste": int(annee),
            "url": url,
            "octets": cible.stat().st_size,
            "sha256": empreinte(cible),
        })
        print(f"  {'téléchargé' if neuf else 'déjà présent':<13} {pays:<15} "
              f"{annee}  {cible.stat().st_size/1024/1024:5.2f} Mo")
    return fiches


# --- Registre nigérian ---------------------------------------------------

def interroge_nafdac(terme: str, longueur: int = 500) -> dict:
    parametres = {
        "draw": 1, "start": 0, "length": longueur,
        "search[value]": terme, "search[regex]": "false",
        "order[0][column]": 0, "order[0][dir]": "asc",
        "columns[0][data]": "product_name", "columns[0][searchable]": "true",
    }
    url = NAFDAC + "?" + urllib.parse.urlencode(parametres)
    requete = urllib.request.Request(url, headers={
        "User-Agent": AGENT,
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(requete, timeout=120) as reponse:
        donnees = json.load(reponse)
    time.sleep(0.6)
    return donnees


def registre_nigerian(termes: list[str]) -> dict:
    """Un appel par terme recherché ; les réponses brutes sont conservées."""
    brut = {}
    for terme in termes:
        donnees = interroge_nafdac(terme)
        brut[terme] = {
            "total_base": donnees.get("recordsTotal"),
            "total_filtre": donnees.get("recordsFiltered"),
            "produits": donnees.get("data", []),
        }
        print(f"  {terme:<26} {len(donnees.get('data', [])):>4} produits")
    return brut


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    print("1. Listes nationales de médicaments essentiels")
    fiches = listes_nationales()

    print("\n2. Registre nigérian des autorisations de mise sur le marché")
    cible = DATA / "nafdac_brut.json"
    if cible.exists():
        print("  déjà présent, pas de nouvel appel")
        brut = json.loads(cible.read_text(encoding="utf-8"))
    else:
        brut = registre_nigerian(TERMES_RECHERCHE)
        cible.write_text(json.dumps(brut, ensure_ascii=False, indent=1),
                         encoding="utf-8")

    manifeste = {
        "date_extraction": date.today().isoformat(),
        "listes_nationales": fiches,
        "pays_sans_liste_trouvee": SANS_LISTE,
        "registre_nigerian": {
            "source": NAFDAC,
            "produits_dans_la_base": next(iter(brut.values()))["total_base"]
            if brut else None,
            "termes_recherches": sorted(brut),
        },
    }
    (DATA / "sources.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nManifeste écrit : {DATA / 'sources.json'}")


if __name__ == "__main__":
    main()
