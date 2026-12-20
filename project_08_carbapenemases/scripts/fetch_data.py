"""Télécharge depuis le NCBI les séquences codantes de deux familles de carbapénémases.

Usage : python scripts/fetch_data.py
Écrit data/ncbi_brut.jsonl (un enregistrement par ligne) et data/requetes.json.
Relancer ne retélécharge rien si data/ncbi_brut.jsonl existe déjà.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
AGENT = "portfolio-carbapenemases/1.0 (usage academique)"
DATA = Path(__file__).resolve().parents[1] / "data"

# Deux familles sans parenté structurale, qui confèrent la même résistance.
# Les bornes de longueur encadrent la séquence codante attendue.
REQUETES = {
    "NDM": "blaNDM[Gene Name] AND 780:850[SLEN]",
    "OXA-48-like": "blaOXA[Gene Name] AND 760:820[SLEN]",
}
LOT = 200

# Protéines de référence servant à définir chaque famille.
# NDM-1 : séquence RefSeq. OXA-48 : entrée de la publication d'origine (Poirel et al., 2004).
REFERENCES = {"NDM": "WP_004201164.1", "OXA-48-like": "AAP70012.1"}


def appel(url, essais=5):
    for i in range(essais):
        try:
            requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
            return urllib.request.urlopen(requete, timeout=180).read().decode("utf-8", "replace")
        except Exception as erreur:
            if i == essais - 1:
                raise
            print(f"    nouvel essai ({erreur})")
            time.sleep(5 * (i + 1))


def rechercher(terme):
    url = EUTILS + "esearch.fcgi?" + urllib.parse.urlencode(
        {"db": "nuccore", "retmode": "json", "retmax": 5000, "term": terme})
    resultat = json.loads(appel(url))["esearchresult"]
    return resultat["idlist"], int(resultat["count"])


def champ(motif, texte, defaut=""):
    trouve = re.search(motif, texte, re.S | re.M)
    return re.sub(r"\s+", " ", trouve.group(1)).strip() if trouve else defaut


def lire_genbank(bloc):
    """Extrait d'un enregistrement GenBank ses métadonnées et la traduction de ses CDS."""
    accession = champ(r"^VERSION\s+(\S+)", bloc)
    if not accession:
        return None
    sequence = ""
    origine = re.search(r"\nORIGIN(.*)$", bloc, re.S)
    if origine:
        sequence = re.sub(r"[^acgtnACGTN]", "", origine.group(1)).upper()
    return {
        "accession": accession,
        "organisme": champ(r'/organism="([^"]+)"', bloc),
        "lieu_brut": champ(r'/(?:geo_loc_name|country)="([^"]+)"', bloc),
        "date_brute": champ(r'/collection_date="([^"]+)"', bloc),
        "hote_brut": champ(r'/host="([^"]+)"', bloc),
        "source_brute": champ(r'/isolation_source="([^"]+)"', bloc),
        "titre": champ(r"^DEFINITION\s+(.*?)\nACCESSION", bloc),
        "genes": re.findall(r'/gene="([^"]+)"', bloc),
        "alleles": re.findall(r'/allele="([^"]+)"', bloc),
        "produits": re.findall(r'/product="([^"]+)"', bloc),
        "traductions": [re.sub(r"\s+", "", t) for t in re.findall(r'/translation="([^"]+)"', bloc)],
        "longueur": len(sequence),
        "sequence": sequence,
    }


def telecharger_references():
    """Récupère les protéines de référence qui définissent chaque famille."""
    cible = DATA / "references.fasta"
    if cible.exists():
        return
    morceaux = []
    for famille, accession in REFERENCES.items():
        url = EUTILS + "efetch.fcgi?" + urllib.parse.urlencode(
            {"db": "protein", "rettype": "fasta", "retmode": "text", "id": accession})
        sequence = "".join(appel(url).split("\n")[1:]).strip()
        morceaux.append(f">{famille}|{accession}\n{sequence}\n")
        print(f"référence {famille} : {accession}, {len(sequence)} acides aminés")
        time.sleep(1)
    cible.write_text("".join(morceaux), encoding="utf-8")


def main():
    DATA.mkdir(exist_ok=True)
    telecharger_references()
    sortie = DATA / "ncbi_brut.jsonl"
    if sortie.exists():
        print(f"{sortie.name} existe déjà ; supprimez-le pour retélécharger.")
        return
    journal = {"date_extraction": date.today().isoformat(), "base": "NCBI Nucleotide", "requetes": {}}
    total = 0
    with sortie.open("w", encoding="utf-8") as fichier:
        for famille, terme in REQUETES.items():
            identifiants, annonce = rechercher(terme)
            journal["requetes"][famille] = {
                "terme": terme,
                "resultats_annonces": annonce,
                "identifiants_recus": len(identifiants),
            }
            print(f"{famille} : {annonce} résultats annoncés, {len(identifiants)} identifiants reçus")
            time.sleep(1)
            for debut in range(0, len(identifiants), LOT):
                tranche = identifiants[debut:debut + LOT]
                url = EUTILS + "efetch.fcgi?" + urllib.parse.urlencode(
                    {"db": "nuccore", "rettype": "gb", "retmode": "text", "id": ",".join(tranche)})
                for bloc in appel(url).split("\n//\n"):
                    if not bloc.strip():
                        continue
                    enregistrement = lire_genbank(bloc)
                    if enregistrement:
                        enregistrement["famille_requete"] = famille
                        fichier.write(json.dumps(enregistrement, ensure_ascii=False) + "\n")
                        total += 1
                print(f"  {min(debut + LOT, len(identifiants))}/{len(identifiants)}")
                time.sleep(1)
    journal["enregistrements_ecrits"] = total
    (DATA / "requetes.json").write_text(
        json.dumps(journal, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{total} enregistrements écrits dans {sortie.name}")


if __name__ == "__main__":
    main()
