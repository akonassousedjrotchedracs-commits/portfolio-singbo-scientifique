#!/usr/bin/env python3
"""Panel de molécules et correspondance phénotype de résistance → traitement.

La correspondance ci-dessous n'est pas une opinion : chaque ligne renvoie à une
source de la littérature de traitement, identifiée par son PMID. C'est elle qui
définit le « besoin » auquel la disponibilité sera confrontée.

Repère de lecture du dictionnaire MOLECULES :
  clé      : nom français de la molécule, tel qu'affiché dans les résultats
  racine   : fragment recherché dans le texte, sans accent et en minuscules.
  exige    : pour une association, les composants qui doivent TOUS figurer.
             Sans cela, « sulbactam » attrape la céfopérazone-sulbactam et la
             ceftriaxone-sulbactam, qui ne sont pas de l'ampicilline-sulbactam.
             Les graphies française et anglaise se réduisent au même fragment
             une fois les accents retirés — « méropénème » devient
             « meropeneme », qui contient « meropenem ».
  marques  : noms commerciaux, utiles dans un registre d'autorisations où le
             produit peut être déposé sous sa marque.
"""
from __future__ import annotations

# --- Molécules -----------------------------------------------------------

MOLECULES: dict[str, dict] = {
    # Première ligne, large disponibilité attendue
    "amoxicilline":            {"racine": "amoxicillin",   "marques": []},
    "benzylpénicilline":       {"racine": "benzylpenicillin", "marques": ["penicillin g"]},
    "cloxacilline":            {"racine": "cloxacillin",    "marques": []},
    "gentamicine":             {"racine": "gentamicin",     "marques": []},
    "cotrimoxazole":           {"racine": "sulfamethoxazol", "marques": ["cotrimoxazol"], "exige": ["sulfamethoxazol|cotrimoxazol", "trimetoprim|cotrimoxazol"]},
    "métronidazole":           {"racine": "metronidazol",   "marques": []},
    "nitrofurantoïne":         {"racine": "nitrofurantoin", "marques": []},
    "doxycycline":             {"racine": "doxycyclin",     "marques": []},
    "clindamycine":            {"racine": "clindamycin",    "marques": []},

    # Large spectre : forte pression de sélection
    "ceftriaxone":             {"racine": "ceftriaxon",     "marques": []},
    "céfotaxime":              {"racine": "cefotaxim",      "marques": []},
    "ceftazidime":             {"racine": "ceftazidim",     "marques": []},
    "céfépime":                {"racine": "cefepim",        "marques": []},
    "ciprofloxacine":          {"racine": "ciprofloxacin",  "marques": []},
    "lévofloxacine":           {"racine": "levofloxacin",   "marques": []},
    "amoxicilline-clavulanate": {"racine": "clavulan",      "marques": [], "exige": ["clavulan", "amoxicillin"]},

    # Recours contre les entérobactéries productrices de BLSE
    "méropénème":              {"racine": "meropenem",      "marques": ["meronem"]},
    "imipénème":               {"racine": "imipenem",       "marques": ["tienam"]},
    "ertapénème":              {"racine": "ertapenem",      "marques": ["invanz"]},
    "pipéracilline-tazobactam": {"racine": "piperacillin",  "marques": ["tazocin", "zosyn"], "exige": ["piperacillin", "tazobactam"]},
    "amikacine":               {"racine": "amikacin",       "marques": []},
    "fosfomycine":             {"racine": "fosfomycin",     "marques": []},
    "témocilline":             {"racine": "temocillin",     "marques": ["negaban"]},

    # Recours contre les carbapénémases
    "ceftazidime-avibactam":   {"racine": "avibactam",      "marques": ["zavicefta", "avycaz"], "exige": ["avibactam", "ceftazidim"]},
    "aztréonam":               {"racine": "aztreonam",      "marques": ["azactam"]},
    "céfidérocol":             {"racine": "cefiderocol",    "marques": ["fetcroja", "fetroja"]},
    "ceftolozane-tazobactam":  {"racine": "ceftolozan",     "marques": ["zerbaxa"], "exige": ["ceftolozan", "tazobactam"]},
    "méropénème-vaborbactam":  {"racine": "vaborbactam",    "marques": ["vabomere"], "exige": ["vaborbactam", "meropenem"]},
    "imipénème-relébactam":    {"racine": "relebactam",     "marques": ["recarbrio"], "exige": ["relebactam", "imipenem"]},
    "colistine":               {"racine": "colistin",       "marques": ["colomycin", "colistimethat"]},
    "polymyxine B":            {"racine": "polymyxin b",    "marques": []},
    "tigécycline":             {"racine": "tigecyclin",     "marques": ["tygacil"]},
    "minocycline":             {"racine": "minocyclin",     "marques": []},
    "ampicilline-sulbactam":   {"racine": "sulbactam",      "marques": ["unasyn"], "exige": ["sulbactam", "ampicillin|sultamicilin"]},
    "plazomicine":             {"racine": "plazomicin",     "marques": ["zemdri"]},
    "éravacycline":            {"racine": "eravacyclin",    "marques": ["xerava"]},

    # Recours contre les Gram positif résistants
    "vancomycine":             {"racine": "vancomycin",     "marques": ["vancocin"]},
    "téicoplanine":            {"racine": "teicoplanin",    "marques": ["targocid"]},
    "linézolide":              {"racine": "linezolid",      "marques": ["zyvox", "zyvoxid"]},
    "daptomycine":             {"racine": "daptomycin",     "marques": ["cubicin"]},
}

# --- Phénotypes de résistance et molécules que le traitement exige -------

PHENOTYPES: list[dict] = [
    {
        "code": "BLSE",
        "nom": "Entérobactéries productrices de bêta-lactamase à spectre étendu",
        "contexte": ("Phénotype le plus fréquemment rapporté en Afrique de l'Ouest. "
                     "Les céphalosporines de troisième génération sont inactives ; "
                     "les carbapénèmes sont le traitement de référence des formes graves."),
        "requis": ["méropénème", "imipénème", "ertapénème"],
        "utiles": ["pipéracilline-tazobactam", "amikacine", "fosfomycine",
                   "nitrofurantoïne", "témocilline"],
        "sources": [27379038, 38495519],
    },
    {
        "code": "OXA-48",
        "nom": "Entérobactéries productrices d'une carbapénémase OXA-48",
        "contexte": ("Oxacillinase de classe D. La ceftazidime-avibactam est "
                     "l'option de référence, « lorsqu'elle est disponible et que "
                     "son prix le permet » ; la colistine vient en deuxième ligne."),
        "requis": ["ceftazidime-avibactam"],
        "utiles": ["colistine", "amikacine", "méropénème", "fosfomycine"],
        "sources": [36150216, 35856662],
    },
    {
        "code": "NDM",
        "nom": "Entérobactéries productrices d'une métallo-bêta-lactamase NDM",
        "contexte": ("L'avibactam n'inhibe pas les métallo-enzymes. Le traitement "
                     "est décrit dans la littérature comme un besoin non couvert : "
                     "il repose sur l'association ceftazidime-avibactam + aztréonam, "
                     "ou sur le céfidérocol."),
        "requis": ["ceftazidime-avibactam", "aztréonam", "céfidérocol"],
        "utiles": ["colistine", "amikacine", "tigécycline", "fosfomycine"],
        "sources": [36150216, 38183224],
    },
    {
        "code": "ABRC",
        "nom": "Acinetobacter baumannii résistant aux carbapénèmes",
        "contexte": ("Pathogène de réanimation à options très étroites ; la "
                     "colistine reste souvent le seul recours disponible."),
        "requis": ["colistine", "ampicilline-sulbactam"],
        "utiles": ["céfidérocol", "tigécycline", "minocycline", "polymyxine B"],
        "sources": [38183224],
    },
    {
        "code": "PADR",
        "nom": "Pseudomonas aeruginosa à résistance difficile à traiter",
        "contexte": ("Résistance simultanée aux carbapénèmes, aux céphalosporines "
                     "antipyocyaniques et aux fluoroquinolones."),
        "requis": ["ceftolozane-tazobactam", "ceftazidime-avibactam"],
        "utiles": ["imipénème-relébactam", "céfidérocol", "colistine", "amikacine"],
        "sources": [38183224],
    },
    {
        "code": "SARM",
        "nom": "Staphylococcus aureus résistant à la méticilline",
        "contexte": ("Fréquent en Afrique de l'Ouest, y compris en infection "
                     "communautaire et néonatale."),
        "requis": ["vancomycine"],
        "utiles": ["téicoplanine", "linézolide", "daptomycine", "clindamycine",
                   "cotrimoxazole", "doxycycline"],
        "sources": [29033034, 31522858],
    },
    {
        "code": "ERV",
        "nom": "Entérocoques résistants à la vancomycine",
        "contexte": "Options limitées aux oxazolidinones et aux lipopeptides.",
        "requis": ["linézolide", "daptomycine"],
        "utiles": ["tigécycline"],
        "sources": [38183224],
    },
]

# Molécules dont la très large diffusion entretient la pression de sélection.
PRESSION_SELECTION = ["ceftriaxone", "céfotaxime", "ceftazidime", "céfépime",
                      "ciprofloxacine", "lévofloxacine", "amoxicilline-clavulanate"]

# Molécules de première ligne dont l'absence serait, elle aussi, un problème.
PREMIERE_LIGNE = ["amoxicilline", "benzylpénicilline", "cloxacilline", "gentamicine",
                  "cotrimoxazole", "métronidazole", "nitrofurantoïne"]

# Termes envoyés au registre nigérian : racine + noms commerciaux.
TERMES_RECHERCHE = sorted({
    terme
    for fiche in MOLECULES.values()
    for terme in [fiche["racine"]] + fiche["marques"]
})

if __name__ == "__main__":
    print(f"{len(MOLECULES)} molécules, {len(PHENOTYPES)} phénotypes, "
          f"{len(TERMES_RECHERCHE)} termes de recherche")
    manquantes = {m for p in PHENOTYPES for m in p["requis"] + p["utiles"]} - set(MOLECULES)
    print("molécules citées sans fiche :", manquantes or "aucune")
