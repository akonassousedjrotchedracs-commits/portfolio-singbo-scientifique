import csv
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.add(attributes["id"])
        for key in ("href", "src"):
            if attributes.get(key):
                self.links.append(attributes[key])


class PortfolioAuditTests(unittest.TestCase):
    def test_project_01_fixture_is_ten_pairs_of_ten(self):
        path = ROOT / "project_01_antimicrobial_resistance/results/amr_observations_synthetic_100.csv"
        with path.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        pairs = {(row["organism"], row["antibiotic"]) for row in rows}
        self.assertEqual(len(rows), 100)
        self.assertEqual(len(pairs), 10)
        self.assertEqual({pair: sum((row["organism"], row["antibiotic"]) == pair for row in rows) for pair in pairs}, {pair: 10 for pair in pairs})
        self.assertTrue({row["result"] for row in rows} <= {"S", "I", "R"})

    def test_project_02_fasta_rejects_non_iupac_and_accepts_ambiguity(self):
        module = load_module("fasta_qc", ROOT / "project_02_bacterial_sequence/scripts/reproduce.py")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "sequence.fasta"
            path.write_text(">valid\nACGTNRY\n", encoding="ascii")
            self.assertEqual(module.read_fasta(path)[0][1], "ACGTNRY")
            path.write_text(">invalid\nACGTZ\n", encoding="ascii")
            with self.assertRaises(ValueError):
                module.read_fasta(path)
            path.write_text(">empty\n", encoding="ascii")
            with self.assertRaises(ValueError):
                module.read_fasta(path)
            path.write_text(">duplicate\nACGT\n>duplicate\nTGCA\n", encoding="ascii")
            with self.assertRaises(ValueError):
                module.read_fasta(path)

    def test_project_02_fastq_rejects_invalid_records(self):
        module = load_module("fastq_qc", ROOT / "project_02_bacterial_sequence/scripts/reproduce_fastq_qc.py")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "reads.fastq"
            path.write_text("@read1\nACGTN\n+\n!!!!!\n", encoding="ascii")
            self.assertEqual(len(module.parse(path)), 1)
            for content in (
                "@read1\nACGT\n+\n!!!\n",
                "@read1\nACGZ\n+\n!!!!\n",
                "@read1\nACGT\n+other\n!!!!\n",
                "@read1\n\n+\n\n",
                "@read1\nACGT\n+\n!!!\nextra\n",
            ):
                path.write_text(content, encoding="ascii")
                with self.assertRaises(ValueError):
                    module.parse(path)

    def test_project_03_pipeline_preserves_invalid_rows_in_audit(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "results"
            subprocess.run([
                sys.executable,
                str(ROOT / "project_03_sql_advanced/scripts/run_pipeline.py"),
                "--input", str(ROOT / "project_03_sql_advanced/data/TEST_FIXTURE_with_anomalies.csv"),
                "--output-dir", str(output),
            ], cwd=ROOT, check=True, capture_output=True, text=True)
            with (output / "data_quality_issues.csv").open(newline="", encoding="utf-8") as handle:
                issues = list(csv.DictReader(handle))
            manifest = json.loads((output / "provenance_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual([issue["issue"] for issue in issues].count("missing_required_value"), 1)
            self.assertEqual([issue["issue"] for issue in issues].count("invalid_result"), 1)
            self.assertEqual([issue["issue"] for issue in issues].count("duplicate_isolate_antibiotic"), 1)
            self.assertEqual(manifest["rows_received"], 5)
            self.assertEqual(manifest["rows_curated"], 2)

    def test_project_04_wilson_uses_counts_and_valid_denominator(self):
        module = load_module("wilson", ROOT / "project_04_advanced_biomedical_analysis/scripts/reproduce.py")
        lower, upper = module.wilson(16, 50)
        self.assertAlmostEqual(lower * 100, 20.7580441, places=5)
        self.assertAlmostEqual(upper * 100, 45.8105571, places=5)
        with (ROOT / "project_04_advanced_biomedical_analysis/data/DEMO_SYNTHETIC_wilson.csv").open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 300)
        self.assertEqual({row["result"] for row in rows}, {"S", "I", "R"})
        keys = [(row["isolate_id"], row["antibiotic"]) for row in rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_internal_html_links_and_images_resolve(self):
        failures = []
        for page in ROOT.rglob("*.html"):
            parser = LinkCollector()
            parser.feed(page.read_text(encoding="utf-8"))
            for link in parser.links:
                if link.startswith(("http:", "https:", "mailto:", "tel:", "data:", "javascript:")):
                    continue
                target, _, fragment = link.partition("#")
                destination = (page.parent / target).resolve() if target else page.resolve()
                if not destination.exists():
                    failures.append(f"{page.relative_to(ROOT)} -> {link}")
                elif fragment and destination.suffix.lower() == ".html":
                    target_parser = LinkCollector()
                    target_parser.feed(destination.read_text(encoding="utf-8"))
                    if fragment not in target_parser.ids:
                        failures.append(f"{page.relative_to(ROOT)} -> missing #{fragment} in {destination.relative_to(ROOT)}")
        for page in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                if link.startswith(("http:", "https:", "mailto:", "tel:", "#")):
                    continue
                destination = (page.parent / link.partition("#")[0]).resolve()
                if not destination.exists():
                    failures.append(f"{page.relative_to(ROOT)} -> {link}")
        self.assertEqual(failures, [])



# ---------------------------------------------------------------------------
# Contrôles de cohérence éditoriale du portfolio à huit projets.
#
# Ces tests portent sur les DOCUMENTS ACTUELS. Les archives (audits, plan,
# changelog, rapport) décrivent légitimement un état antérieur à neuf projets :
# elles sont exclues, et aucun test ne proscrit l'occurrence du chiffre neuf.
# ---------------------------------------------------------------------------

# numéro public -> (répertoire, catégorie)
PROJETS_OFFICIELS = [
    ("01", "project_07_genomique_evolutive", "recherche"),
    ("02", "project_08_carbapenemases", "recherche"),
    ("03", "project_05_memoire_soutenance_prostate", "recherche"),
    ("04", "project_06_sante_publique", "recherche"),
    ("05", "project_01_antimicrobial_resistance", "demonstration"),
    ("06", "project_02_bacterial_sequence", "demonstration"),
    ("07", "project_03_sql_advanced", "demonstration"),
    ("08", "project_04_advanced_biomedical_analysis", "demonstration"),
]

PREFIXES_ARCHIVES = ("AUDIT_", "PLAN_", "RAPPORT_", "CHANGELOG")
PROJET_RETIRE = "project_09_acces_antibiotiques"


def est_archive(chemin):
    return chemin.name.startswith(PREFIXES_ARCHIVES)


def pages_actuelles():
    """Pages HTML publiées et documents Markdown décrivant l'état actuel."""
    pages = [p for p in ROOT.glob("*.html") if not p.name.startswith("google")]
    pages += sorted(ROOT.glob("project_*/index.html"))
    pages += [p for p in ROOT.glob("*.md") if not est_archive(p)]
    pages += sorted(ROOT.glob("docs/*.md"))
    return pages


class HuitProjetsTests(unittest.TestCase):
    def test_01_les_huit_projets_officiels_existent(self):
        for numero, dossier, _ in PROJETS_OFFICIELS:
            page = ROOT / dossier / "index.html"
            self.assertTrue(page.is_file(), f"fiche absente pour le projet {numero} : {page}")
            self.assertTrue((ROOT / dossier / "README.md").is_file(), f"README absent : {dossier}")

    def test_02_numerotation_publique_continue_de_01_a_08(self):
        texte = (ROOT / "index.html").read_text(encoding="utf-8")
        section = texte[texte.index('id="projects"'):]
        numeros = re.findall(r"Projet (\d\d)", section)
        cartes = numeros[:8]
        self.assertEqual(cartes, [n for n, _, _ in PROJETS_OFFICIELS],
                         f"numérotation des cartes incorrecte : {cartes}")
        for numero, dossier, _ in PROJETS_OFFICIELS:
            fiche = (ROOT / dossier / "index.html").read_text(encoding="utf-8")
            self.assertIn(f"Projet {numero}", fiche,
                          f"{dossier} ne porte pas « Projet {numero} »")

    def test_03_repartition_quatre_recherches_et_quatre_demonstrations(self):
        cats = [c for _, _, c in PROJETS_OFFICIELS]
        self.assertEqual(cats.count("recherche"), 4)
        self.assertEqual(cats.count("demonstration"), 4)
        accueil = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("<strong>8</strong><span>fiches de projet", accueil,
                      "le pavé de chiffres de l'accueil n'annonce pas huit fiches")
        self.assertIn("4 travaux sur données réelles", accueil)
        self.assertIn("4 démonstrations techniques", accueil)

    def test_04_le_projet_retire_est_absent_des_documents_actuels(self):
        fautifs = []
        for page in pages_actuelles():
            if PROJET_RETIRE in page.read_text(encoding="utf-8"):
                fautifs.append(str(page.relative_to(ROOT)))
        self.assertEqual(fautifs, [], f"le projet retiré est encore cité dans : {fautifs}")

    def test_05_le_projet_antibiogrammes_est_conserve(self):
        dossier = ROOT / "project_01_antimicrobial_resistance"
        self.assertTrue((dossier / "index.html").is_file())
        fiche = (dossier / "index.html").read_text(encoding="utf-8")
        self.assertIn("Projet 05", fiche)
        self.assertTrue((dossier / "results/amr_observations_synthetic_100.csv").is_file())

    def test_06_liens_internes_des_pages_html_resolvent(self):
        casses = []
        for page in list(ROOT.glob("*.html")) + sorted(ROOT.glob("project_*/index.html")):
            collecteur = LinkCollector()
            collecteur.feed(page.read_text(encoding="utf-8"))
            for lien in collecteur.links:
                if lien.startswith(("http", "mailto:", "data:", "//", "#")):
                    continue
                cible = (page.parent / unquote(lien.split("#")[0])).resolve()
                if not cible.exists():
                    casses.append(f"{page.relative_to(ROOT)} -> {lien}")
        self.assertEqual(casses, [], f"liens cassés : {casses}")

    def test_07_liens_markdown_des_documents_actuels_resolvent(self):
        casses = []
        for doc in pages_actuelles():
            if doc.suffix != ".md":
                continue
            for cible in re.findall(r"\]\(([^)#:\s]+)(?:#[^)]*)?\)", doc.read_text(encoding="utf-8")):
                if cible.startswith(("http", "mailto:")):
                    continue
                if not (doc.parent / unquote(cible)).resolve().exists():
                    casses.append(f"{doc.relative_to(ROOT)} -> {cible}")
        self.assertEqual(casses, [], f"liens Markdown cassés : {casses}")

    def test_08_les_deux_readme_concordent(self):
        fr = (ROOT / "README.md").read_text(encoding="utf-8")
        en = (ROOT / "README_EN.md").read_text(encoding="utf-8")
        for numero, dossier, _ in PROJETS_OFFICIELS:
            self.assertRegex(fr, rf"\|\s*{numero}\s*\|[^|]*{re.escape(dossier)}",
                             f"README.md : ligne {numero} absente ou mal reliée")
            self.assertRegex(en, rf"\|\s*{numero}\s*\|[^|]*{re.escape(dossier)}",
                             f"README_EN.md : ligne {numero} absente ou mal reliée")
        self.assertIn("Les projets 05 à 08 utilisent uniquement des données synthétiques", fr)
        self.assertIn("Projects 05–08 use synthetic data only", en)

    def test_09_documents_methodologiques_synchronises(self):
        fr = (ROOT / "docs/METHODOLOGIE_ET_RESULTATS_FR.md").read_text(encoding="utf-8")
        en = (ROOT / "docs/METHODOLOGY_AND_RESULTS_EN.md").read_text(encoding="utf-8")
        for texte, nom in ((fr, "FR"), (en, "EN")):
            numeros = re.findall(r"^##+ .*?(\d\d)\b", texte, re.M)
            vus = [n for n in numeros if n in {p[0] for p in PROJETS_OFFICIELS}]
            self.assertEqual(sorted(set(vus)), [p[0] for p in PROJETS_OFFICIELS],
                             f"document méthodologique {nom} : projets couverts {sorted(set(vus))}")
            self.assertNotIn(PROJET_RETIRE, texte)

    def test_10_sitemap_coherent(self):
        arbre = ET.parse(ROOT / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = arbre.getroot().findall("s:url", ns)
        self.assertEqual(len(urls), 16, f"{len(urls)} URL au lieu de 16")
        chemins = []
        for url in urls:
            loc = url.find("s:loc", ns).text
            self.assertIsNotNone(url.find("s:lastmod", ns), f"lastmod absent pour {loc}")
            reste = urlparse(loc).path.split("portfolio-singbo-scientifique/", 1)[-1]
            fichier = reste if reste.endswith(".html") else (reste + "index.html" if reste else "index.html")
            self.assertTrue((ROOT / fichier).is_file(), f"cible absente du dépôt : {fichier}")
            chemins.append(fichier)
        for _, dossier, _ in PROJETS_OFFICIELS:
            self.assertIn(f"{dossier}/index.html", chemins, f"{dossier} absent du sitemap")
        self.assertNotIn(PROJET_RETIRE, " ".join(chemins))

    def test_11_generations_de_resultats_identifiees(self):
        index = ROOT / "project_08_carbapenemases/results/README.md"
        self.assertTrue(index.is_file(), "l'index de statut des résultats est absent")
        texte = index.read_text(encoding="utf-8")
        for titre in ("Résultats retenus", "Première génération"):
            self.assertIn(titre, texte)
        import fnmatch
        motifs = re.findall(r"`([^`]+)`", texte)
        non_classes = []
        for fichier in sorted((ROOT / "project_08_carbapenemases/results").glob("*")):
            if fichier.suffix not in (".csv", ".json") or fichier.name == "README.md":
                continue
            if not any(fnmatch.fnmatch(fichier.name, m.rsplit("/", 1)[-1]) for m in motifs):
                non_classes.append(fichier.name)
        self.assertEqual(non_classes, [], f"fichiers de résultats sans statut : {non_classes}")

    def test_12_images_locales_presentes(self):
        manquantes = []
        for page in list(ROOT.glob("*.html")) + sorted(ROOT.glob("project_*/index.html")):
            for src in re.findall(r'<img[^>]+src="([^"]+)"', page.read_text(encoding="utf-8")):
                if src.startswith(("http", "data:")):
                    continue
                if not (page.parent / unquote(src)).resolve().is_file():
                    manquantes.append(f"{page.relative_to(ROOT)} -> {src}")
        self.assertEqual(manquantes, [], f"images absentes : {manquantes}")

    def test_13_scripts_python_compilent(self):
        import py_compile
        fautifs = []
        for script in sorted(ROOT.glob("project_*/scripts/*.py")) + sorted(ROOT.glob("tools/*.py")):
            try:
                py_compile.compile(str(script), doraise=True, cfile=str(Path(tempfile.gettempdir()) / "pc.pyc"))
            except py_compile.PyCompileError as erreur:
                fautifs.append(f"{script.relative_to(ROOT)} : {erreur}")
        self.assertEqual(fautifs, [], f"scripts non compilables : {fautifs}")

    def test_14_fichiers_de_resultats_requis_presents(self):
        requis = [
            "project_08_carbapenemases/data/nomenclature.csv",
            "project_08_carbapenemases/results/robustesse_lots.json",
            "project_08_carbapenemases/results/synthese_approfondie.json",
            "project_05_memoire_soutenance_prostate/figure_marqueurs.png",
            "project_06_sante_publique/data/indicateurs_bm.csv",
            "project_06_sante_publique/results/synthese_indicateurs.csv",
            "project_01_antimicrobial_resistance/results/amr_observations_synthetic_100.csv",
            "project_02_bacterial_sequence/results/sequence_qc.csv",
            "project_03_sql_advanced/data/DEMO_SYNTHETIC_amr_sql.csv",
            "project_04_advanced_biomedical_analysis/results/amr_estimates_with_wilson_ci.csv",
        ]
        absents = [c for c in requis if not (ROOT / c).exists()]
        self.assertEqual(absents, [], f"fichiers de résultats requis absents : {absents}")

        # Le projet 01 est une collaboration en cours, sans donnée publiée. Aucun
        # fichier de résultats n'est donc attendu : on vérifie que la fiche le dit.
        fiche = (ROOT / "project_07_genomique_evolutive/index.html").read_text(encoding="utf-8")
        self.assertIn("Travaux non publiés", fiche,
                      "le projet 01 ne publie aucun résultat : sa fiche doit le déclarer")
        self.assertEqual(
            sorted(p.name for p in (ROOT / "project_07_genomique_evolutive").glob("**/*")
                   if p.suffix in (".csv", ".json")), [],
            "le projet 01 ne doit porter aucun fichier de données tant que les travaux ne sont pas publiés")

    def test_15_fichiers_json_et_csv_valides(self):
        import json as _json
        fautifs = []
        for fichier in sorted(ROOT.glob("project_*/**/*.json")) + sorted(ROOT.glob("*.json")):
            try:
                _json.loads(fichier.read_text(encoding="utf-8"))
            except Exception as erreur:
                fautifs.append(f"{fichier.relative_to(ROOT)} : {erreur}")
        for fichier in sorted(ROOT.glob("project_*/**/*.csv")):
            with fichier.open(newline="", encoding="utf-8-sig") as handle:
                lignes = list(csv.reader(handle))
            if not lignes:
                fautifs.append(f"{fichier.relative_to(ROOT)} : fichier vide")
                continue
            largeur = len(lignes[0])
            irregulieres = [i for i, l in enumerate(lignes[1:], 2) if l and len(l) != largeur]
            if irregulieres:
                fautifs.append(f"{fichier.relative_to(ROOT)} : lignes de largeur incorrecte {irregulieres[:4]}")
        self.assertEqual(fautifs, [], f"fichiers mal formés : {fautifs}")

    def test_16_resultats_calculables_sont_reproductibles(self):
        """Rejoue les pipelines vers un répertoire temporaire et compare les valeurs."""
        import subprocess
        pipelines = [
            ("project_01_antimicrobial_resistance", "scripts/reproduce.py"),
            ("project_03_sql_advanced", "scripts/run_pipeline.py"),
            ("project_04_advanced_biomedical_analysis", "scripts/reproduce.py"),
        ]
        ecarts = []
        for dossier, script in pipelines:
            with tempfile.TemporaryDirectory() as tmp:
                r = subprocess.run([sys.executable, "-I", str(ROOT / dossier / script),
                                    "--output-dir", tmp],
                                   capture_output=True, text=True, timeout=180)
                self.assertEqual(r.returncode, 0, f"{dossier}/{script} a échoué : {r.stderr[:300]}")
                for produit in sorted(Path(tmp).glob("*.csv")):
                    publie = ROOT / dossier / "results" / produit.name
                    if not publie.is_file():
                        continue
                    # comparaison en valeur : les fins de ligne ne sont pas significatives
                    a = produit.read_text(encoding="utf-8").replace("\r\n", "\n")
                    b = publie.read_text(encoding="utf-8").replace("\r\n", "\n")
                    if a != b:
                        ecarts.append(f"{dossier}/results/{produit.name}")
        self.assertEqual(ecarts, [], f"résultats non reproductibles : {ecarts}")

    def test_17_manifeste_de_provenance_decrit_l_entree_versionnee(self):
        import hashlib, json as _json
        manifeste = ROOT / "project_03_sql_advanced/results/provenance_manifest.json"
        self.assertTrue(manifeste.is_file())
        donnees = _json.loads(manifeste.read_text(encoding="utf-8"))
        entree = ROOT / "project_03_sql_advanced/data/DEMO_SYNTHETIC_amr_sql.csv"
        attendu = hashlib.sha256(entree.read_bytes()).hexdigest()
        self.assertEqual(donnees.get("input_sha256"), attendu,
                         "le hachage du manifeste ne décrit pas le fichier d'entrée versionné")

    def test_18_chaque_figure_publiee_a_une_provenance(self):
        inventaire = ROOT / "docs/INVENTAIRE_FIGURES.md"
        self.assertTrue(inventaire.is_file(), "l'inventaire des figures est absent")
        texte = inventaire.read_text(encoding="utf-8")
        absentes = []
        for page in list(ROOT.glob("*.html")) + sorted(ROOT.glob("project_*/index.html")):
            for src in re.findall(r'<img[^>]+src="([^"]+)"', page.read_text(encoding="utf-8")):
                if src.startswith(("http", "data:")):
                    continue
                nom = Path(src).name
                if nom.lower().endswith((".png", ".svg")) and nom not in texte:
                    absentes.append(nom)
        self.assertEqual(sorted(set(absentes)), [],
                         f"figures publiées absentes de l'inventaire : {sorted(set(absentes))}")

    def test_19_profils_francais_et_anglais_ont_les_memes_sections(self):
        def titres(fichier):
            s = (ROOT / fichier).read_text(encoding="utf-8")
            return re.findall(r"<h([1-3])[^>]*>", s)
        self.assertEqual(titres("profile.html"), titres("profile-en.html"),
                         "les deux profils n'ont pas la même structure de titres")
        for fichier in ("profile.html", "profile-en.html"):
            self.assertIn("profile-axes", (ROOT / fichier).read_text(encoding="utf-8"),
                          f"{fichier} ne présente pas les trois dimensions du profil")

    def test_20_le_workflow_execute_les_tests_avant_publication(self):
        workflow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        self.assertIn("unittest discover", workflow,
                      "le workflow n'exécute pas la suite de tests")
        self.assertRegex(workflow, r"build:\s*\n\s*needs:\s*verification",
                         "le job de construction ne dépend pas du job de vérification")
        self.assertRegex(workflow, r"deploy:\s*\n\s*needs:\s*build",
                         "le déploiement ne dépend pas de la construction")

    def _documents_courants(self):
        """Fichiers publiés, hors documents d'audit conservés pour la traçabilité."""
        fichiers = []
        for motif in ("*.html", "*.md", "project_*/**/*.html", "project_*/**/*.md", "docs/*.md"):
            for f in ROOT.glob(motif):
                if f.name.startswith(PREFIXES_ARCHIVES) or f.name == "ETAT_ACTUEL.md":
                    continue
                if PROJET_RETIRE in str(f):
                    continue
                fichiers.append(f)
        return sorted(set(fichiers))

    def test_21_le_projet_retire_n_est_plus_decrit_en_prose(self):
        """Le nom de répertoire ne suffit pas : le sujet retiré peut survivre en toutes lettres."""
        formules = [
            "disponibilité réglementaire",
            "antibiotiques de recours",
            "besoin thérapeutique",
            "accès aux antibiotiques",
            "regulatory availability",
            "last-resort antibiotic",
        ]
        fautifs = []
        for fichier in self._documents_courants():
            texte = fichier.read_text(encoding="utf-8").lower()
            for formule in formules:
                if formule in texte:
                    fautifs.append(f"{fichier.relative_to(ROOT)} : « {formule} »")
        self.assertEqual(fautifs, [],
                         f"le projet retiré est encore décrit : {fautifs}")

    def test_22_aucun_numero_de_projet_repete_dans_une_meme_phrase(self):
        """Une renumérotation peut laisser deux fiches portant le même numéro."""
        import collections
        fautifs = []
        for fichier in self._documents_courants():
            if fichier.suffix not in (".html", ".md"):
                continue
            texte = re.sub(r"<[^>]+>", " ", fichier.read_text(encoding="utf-8"))
            for phrase in re.finditer(r"[^.]{0,120}(?:projets? 0\d|project 0\d)[^.]{0,500}\.", texte):
                numeros = re.findall(r"(?:projet|project)s? (0\d)", phrase.group(0))
                repetes = [n for n, c in collections.Counter(numeros).items() if c > 1]
                if repetes:
                    fautifs.append(f"{fichier.relative_to(ROOT)} : {repetes}")
        self.assertEqual(fautifs, [], f"numéro de projet répété : {fautifs}")

    def test_23_terminologie_exacte_des_indicateurs_de_sante_publique(self):
        """L'indicateur versé est SH.DYN.MORT, mortalité des moins de 5 ans, pas la mortalité infantile."""
        donnees = ROOT / "project_06_sante_publique/data/indicateurs_bm.csv"
        with donnees.open(newline="", encoding="utf-8-sig") as handle:
            codes = {ligne["indicator_code"] for ligne in csv.DictReader(handle)}
        self.assertIn("SH.DYN.MORT", codes)
        self.assertNotIn("SH.DYN.IMRT", codes,
                         "la mortalité infantile n'est pas versée : ne pas la nommer")
        fautifs = []
        for fichier in self._documents_courants():
            if fichier.suffix not in (".html", ".md"):
                continue
            texte = fichier.read_text(encoding="utf-8")
            for occurrence in re.finditer(r"mortalité infantile|child mortality", texte, re.I):
                contexte = texte[max(0, occurrence.start() - 160):occurrence.end() + 60]
                # Le nom propre de l'IGME et le titre de son rapport sont légitimes.
                if "IGME" in contexte or "Inter-agency" in contexte or "Levels and Trends" in contexte:
                    continue
                fautifs.append(f"{fichier.relative_to(ROOT)} : {occurrence.group(0)}")
        self.assertEqual(fautifs, [],
                         f"l'indicateur est nommé « mortalité infantile » à tort : {fautifs}")

    def test_24_chaque_fiche_est_rangee_sous_la_bonne_rubrique(self):
        """Une démonstration sur données synthétiques ne doit jamais figurer
        sous la rubrique des travaux sur données réelles."""
        texte = (ROOT / "index.html").read_text(encoding="utf-8")
        depart = texte.index('id="projects"')
        # La section s'arrête au début de la suivante : au-delà, les légendes
        # de la galerie citent les projets sans les classer.
        suivante = texte.find('<section class="page"', depart + 1)
        section = texte[depart:suivante if suivante != -1 else len(texte)]
        debut_reel = section.index("<h2>Travaux de recherche")
        debut_synth = section.index("<h2>Démonstrations techniques")
        self.assertLess(debut_reel, debut_synth,
                        "les travaux sur données réelles doivent précéder les démonstrations")
        bloc_reel = section[debut_reel:debut_synth]
        bloc_synth = section[debut_synth:]
        for numero, dossier, categorie in PROJETS_OFFICIELS:
            # Le badge de la carte, non une mention en prose ou une légende.
            marque = f'class="project-index">Projet {numero}'
            attendu, autre = ((bloc_reel, bloc_synth) if categorie == "recherche"
                              else (bloc_synth, bloc_reel))
            self.assertIn(marque, attendu,
                          f"{marque} ({dossier}, {categorie}) manque dans sa rubrique")
            self.assertNotIn(marque, autre,
                             f"{marque} ({dossier}) figure dans la mauvaise rubrique")
        # Les deux intitulés doivent nommer la nature des données.
        self.assertIn("données réelles", section)
        self.assertIn("données synthétiques", section)

    def test_25_les_fiches_synthetiques_le_declarent(self):
        """Chaque démonstration doit dire, sur sa propre page, que ses données
        sont synthétiques et ne décrivent aucune activité hospitalière."""
        manquants = []
        for numero, dossier, categorie in PROJETS_OFFICIELS:
            if categorie != "demonstration":
                continue
            fiche = (ROOT / dossier / "index.html").read_text(encoding="utf-8").lower()
            if "synthétique" not in fiche and "synthetique" not in fiche:
                manquants.append(f"{dossier} ne déclare pas ses données comme synthétiques")
        self.assertEqual(manquants, [], f"{manquants}")

    def test_26_pas_de_retour_des_formulations_categoriques(self):
        """Garde-fou sur les tournures retirées après revue scientifique.

        Il ne s'agit pas d'interdire un vocabulaire, mais d'empêcher le retour
        de formulations précises qui présentaient une décision clinique comme
        déterminée, ou une interprétation comme établie.
        """
        RETIREES = [
            # Portée d'une identification enzymatique
            "commande le traitement",
            "conditionne donc l'antibiothérapie",
            "conditionne donc l’antibiothérapie",
            "conséquence thérapeutique directe",
            "Il faut recourir à l",
            "n’y répond pas et exige",
            "impose un traitement intraveineux",
            "impose des reprises chirurgicales",
            "conditionne donc le choix du traitement",
            # Interprétation présentée comme établie
            "établit que la méthode détecte",
            "est donc établie sur l’ensemble des données",
            "reflète la perte de puissance",
            # Généralisation au-delà de ce qui est montré
            "applicable à toute famille de gènes",
            # Lecture fautive du recouvrement d'intervalles
            "Des pourcentages différents peuvent avoir des intervalles qui se recouvrent",
            # Option therapeutique presentee comme la meilleure
            "la meilleure option disponible est",
            # Association présentée comme établie à partir d'un test de permutation
            "est établie pour NDM",
            "est établie et son intensité",
            "séparent entièrement les deux familles",
        ]
        fautifs = []
        for fichier in self._documents_courants():
            if fichier.suffix not in (".html", ".md"):
                continue
            texte = fichier.read_text(encoding="utf-8")
            for tournure in RETIREES:
                if tournure in texte:
                    fautifs.append(f"{fichier.relative_to(ROOT)} : « {tournure} »")
        self.assertEqual(fautifs, [],
                         f"formulation catégorique réintroduite : {fautifs}")

    def test_27_les_manifestes_affiches_sont_la_generation_courante(self):
        """Une page ne doit pas afficher une generation perimee d'un manifeste.

        Les fiches reproduisent le manifeste de provenance en clair. Quand un
        pipeline est rejoue, le fichier change ; si la copie affichee ne suit
        pas, la page presente une ancienne generation comme le resultat courant.
        """
        import html as _html

        ecarts = []
        for manifeste in ROOT.glob("project_*/results/*.json"):
            try:
                donnees = json.loads(manifeste.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            horodatage = donnees.get("run_utc") or donnees.get("generated_utc")
            if not horodatage:
                continue
            page = manifeste.parent.parent / "index.html"
            if not page.exists():
                continue
            texte = _html.unescape(page.read_text(encoding="utf-8"))
            if "run_utc" not in texte and "generated_utc" not in texte:
                continue
            if horodatage not in texte:
                ecarts.append(f"{page.relative_to(ROOT)} n'affiche pas {horodatage} "
                              f"de {manifeste.relative_to(ROOT)}")
        self.assertEqual(ecarts, [], "Manifeste affiche perime :\n" + "\n".join(ecarts))


if __name__ == "__main__":
    unittest.main()
