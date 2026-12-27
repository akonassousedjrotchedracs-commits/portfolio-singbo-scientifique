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
# Contrôles de cohérence éditoriale du portfolio à neuf projets.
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
    ("05", "project_11_ai_amr_intelligence", "recherche"),
    ("06", "project_01_antimicrobial_resistance", "demonstration"),
    ("07", "project_02_bacterial_sequence", "demonstration"),
    ("08", "project_03_sql_advanced", "demonstration"),
    ("09", "project_04_advanced_biomedical_analysis", "demonstration"),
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


class NeufProjetsTests(unittest.TestCase):
    def test_01_les_neuf_projets_officiels_existent(self):
        for numero, dossier, _ in PROJETS_OFFICIELS:
            page = ROOT / dossier / "index.html"
            self.assertTrue(page.is_file(), f"fiche absente pour le projet {numero} : {page}")
            self.assertTrue((ROOT / dossier / "README.md").is_file(), f"README absent : {dossier}")

    def test_02_numerotation_publique_continue_de_01_a_09(self):
        texte = (ROOT / "index.html").read_text(encoding="utf-8")
        section = texte[texte.index('id="projects"'):]
        numeros = re.findall(r"Projet (\d\d)", section)
        cartes = numeros[:9]
        self.assertEqual(cartes, [n for n, _, _ in PROJETS_OFFICIELS],
                         f"numérotation des cartes incorrecte : {cartes}")
        for numero, dossier, _ in PROJETS_OFFICIELS:
            fiche = (ROOT / dossier / "index.html").read_text(encoding="utf-8")
            self.assertIn(f"Projet {numero}", fiche,
                          f"{dossier} ne porte pas « Projet {numero} »")

    def test_03_repartition_cinq_recherches_et_quatre_demonstrations(self):
        cats = [c for _, _, c in PROJETS_OFFICIELS]
        self.assertEqual(cats.count("recherche"), 5)
        self.assertEqual(cats.count("demonstration"), 4)
        accueil = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("<strong>9</strong><span>fiches de projet", accueil,
                      "le pavé de chiffres de l'accueil n'annonce pas neuf fiches")
        self.assertIn("5 travaux sur données réelles", accueil)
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
        self.assertIn("Projet 06", fiche)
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
        self.assertIn("Les projets 06 à 09 utilisent uniquement des données synthétiques", fr)
        self.assertIn("Projects 06–09 use synthetic data only", en)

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
        self.assertEqual(len(urls), 17, f"{len(urls)} URL au lieu de 17")
        chemins = []
        for url in urls:
            loc = url.find("s:loc", ns).text
            self.assertIsNotNone(url.find("s:lastmod", ns), f"lastmod absent pour {loc}")
            # Chemin relatif a la racine du site, quel que soit l'endroit ou
            # le site est publie (racine du domaine ou sous-dossier).
            reste = urlparse(loc).path.lstrip("/")
            fichier = reste if reste.endswith(".html") else (reste + "index.html" if reste else "index.html")
            self.assertTrue((ROOT / fichier).is_file(), f"cible absente du dépôt : {fichier}")
            chemins.append(fichier)
        for _, dossier, _ in PROJETS_OFFICIELS:
            self.assertIn(f"{dossier}/index.html", chemins, f"{dossier} absent du sitemap")
        self.assertNotIn(PROJET_RETIRE, " ".join(chemins))

    def test_10b_robots_txt_designe_le_sitemap_reellement_servi(self):
        """L'adresse annoncee dans robots.txt doit etre celle du sitemap.

        robots.txt n'est lu par les robots qu'a la racine du domaine. Sur
        github.io, cette racine appartient a un depot « utilisateur » distinct,
        que ce projet ne controle pas : le fichier publie ici reste donc inerte
        tant que le site n'est pas servi sur un domaine propre. Il est conserve
        parce qu'il deviendrait actif a ce moment-la, et le test garantit qu'il
        ne pointera pas alors vers une adresse morte.
        """
        chemin = ROOT / "robots.txt"
        self.assertTrue(chemin.is_file(), "robots.txt absent")
        texte = chemin.read_text(encoding="utf-8")

        self.assertNotIn("Disallow: /", texte,
                         "robots.txt interdit l'exploration du site")

        annoncees = re.findall(r"(?mi)^\s*Sitemap:\s*(\S+)", texte)
        self.assertEqual(len(annoncees), 1,
                         f"{len(annoncees)} ligne(s) Sitemap au lieu d'une")
        annoncee = annoncees[0]

        # L'adresse annoncee doit correspondre au prefixe que portent les URL
        # du sitemap lui-meme : si la base change, les deux doivent changer
        # ensemble, sinon le test echoue.
        arbre = ET.parse(ROOT / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        # La premiere entree du sitemap est l'accueil : son adresse est la
        # base du site, sans supposer d'ou il est servi.
        base = arbre.getroot().find("s:url/s:loc", ns).text
        self.assertTrue(base.endswith("/"),
                        f"la premiere entree du sitemap devrait etre "
                        f"l'accueil, or elle vaut {base}")
        self.assertEqual(annoncee, base + "sitemap.xml",
                         f"robots.txt annonce {annoncee}, or les URL du "
                         f"sitemap sont sous {base}")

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


class ProjetCarbapenemesPredictionTests(unittest.TestCase):
    """Projet 05 : la fiche doit citer les chiffres que produisent les scripts.

    Ces tests comparent le texte publie aux rapports JSON. Si un pilier est
    rejoue et qu'un resultat bouge, la fiche cesse de concorder et le test
    echoue, plutot que de laisser un ancien chiffre passer pour le courant.
    """

    DOSSIER = ROOT / "project_11_ai_amr_intelligence"

    def fiche(self):
        return self.DOSSIER.joinpath("index.html").read_text(encoding="utf-8")

    def rapport(self, nom):
        chemin = self.DOSSIER / "results" / nom
        self.assertTrue(chemin.is_file(), f"rapport absent : {nom}")
        return json.loads(chemin.read_text(encoding="utf-8"))

    @staticmethod
    def fr(valeur, decimales=4):
        return f"{valeur:.{decimales}f}".replace(".", ",")

    def test_30_les_aires_sous_la_courbe_publiees_viennent_des_rapports(self):
        """Chaque valeur doit figurer dans la ligne du tableau qui la porte.

        Verifier sa presence quelque part dans la page ne suffirait pas : le
        resume cite les memes nombres, si bien qu'une faute de frappe dans une
        cellule passerait inapercue.
        """
        fiche = self.fiche()
        tableau = fiche[fiche.index("Aire sous la courbe ROC, moyenne de cinq répétitions"):]
        tableau = tableau[:tableau.index("</table>")]
        lignes = {}
        for ligne in re.findall(r"<tr>(.*?)</tr>", tableau, re.S):
            cellules = re.findall(r"<td>(.*?)</td>", ligne, re.S)
            if cellules:
                lignes[re.sub(r"<[^>]+>", "", cellules[0]).strip()] = cellules

        r = self.rapport("pilier1_meropenem.json")
        correspondance = {"Hasard stratifié (témoin)": "Hasard stratifie",
                          "Régression logistique": "Regression logistique",
                          "SVM à noyau radial": "SVM noyau RBF",
                          "Forêt aléatoire": "Foret aleatoire",
                          "Gradient boosté": "XGBoost"}
        ecarts = []
        for libelle, modele in correspondance.items():
            self.assertIn(libelle, lignes, f"ligne absente du tableau : {libelle}")
            cellules = lignes[libelle]
            for colonne, regime in ((1, "aleatoire"), (2, "groupe_par_mlst")):
                attendu = self.fr(r["regimes"][regime]["modeles"][modele]["roc_auc"]["moyenne"])
                obtenu = re.sub(r"<[^>]+>", "", cellules[colonne]).strip()
                if obtenu != attendu:
                    ecarts.append(f"{libelle} / {regime} : la fiche dit {obtenu}, "
                                  f"le rapport dit {attendu}")
        self.assertEqual(ecarts, [], "tableau 5.1 non concordant :\n" + "\n".join(ecarts))

        # Les deux autres antibiotiques ne sont cites qu'en prose.
        manquants = []
        for cle in ("ertapenem", "imipenem"):
            autre = self.rapport(f"pilier1_{cle}.json")
            for regime in ("aleatoire", "groupe_par_mlst"):
                attendu = self.fr(autre["regimes"][regime]["modeles"]["XGBoost"]["roc_auc"]["moyenne"])
                if attendu not in fiche:
                    manquants.append(f"{cle}/{regime} : {attendu}")
        self.assertEqual(manquants, [], "valeurs absentes de la fiche : " + ", ".join(manquants))

    def test_31_le_recouvrement_de_lignees_est_publie_pour_les_deux_regimes(self):
        r = self.rapport("pilier1_meropenem.json")
        fiche = self.fiche()
        champ = "part_test_dont_le_ST_est_vu_en_apprentissage"
        alea = r["regimes"]["aleatoire"][champ]
        groupe = r["regimes"]["groupe_par_mlst"][champ]
        self.assertEqual(groupe, 0.0, "le decoupage groupe laisse passer des lignees")
        self.assertIn(f"{alea:.1%}".replace(".", ",").replace("%", " %"), fiche,
                      "la fiche ne publie pas le recouvrement du decoupage aleatoire")
        self.assertIn("0,0 %", fiche,
                      "la fiche ne publie pas le recouvrement nul du decoupage groupe")

    def test_32_les_clones_a_classe_minoritaire_trop_petite_sont_ecartes(self):
        """ST258 a deux isolats sensibles au meropeneme : une aire sous la
        courbe calculee sur deux cas ne se commente pas, et la fiche ne doit
        pas la presenter comme un resultat."""
        r = self.rapport("pilier1_meropenem.json")
        petits = [h["clone"] for h in r["hors_clone"] if not h["auc_interpretable"]]
        self.assertIn("ST258", petits, "ST258 devrait etre signale non interpretable")
        tableau = self.fiche()
        tableau = tableau[tableau.index("Apprentissage sur toutes les lignées sauf une"):]
        tableau = tableau[:tableau.index("</table>")]
        for clone in petits:
            self.assertNotIn(f"<td>{clone}</td>", tableau,
                             f"{clone} figure au tableau alors qu'il n'est pas interpretable")

    def test_33_le_biais_d_exclusion_est_chiffre_dans_la_fiche(self):
        c = json.loads((self.DOSSIER / "results" / "construction.json").read_text(encoding="utf-8"))
        fiche = self.fiche()
        for bloc in ("retenus", "ecartes_sans_gene_ndaro"):
            part = c["biais_d_exclusion"][bloc]["part_R_pct"]
            self.assertIn(f"{part:.1f}".replace(".", ",") + " %", fiche,
                          f"la part de resistants du bloc {bloc} n'est pas publiee")

    def test_34_le_volet_generatif_reste_borne(self):
        """Le modele ne produit pas de sequence d'acides aminees, et le dit."""
        fiche = self.fiche()
        for phrase in ("Aucun décodeur vers une séquence d’acides aminés",
                       "Aucune optimisation dirigée n’est effectuée",
                       "Aucune séquence d’acides aminés n’est produite"):
            self.assertIn(phrase, fiche, f"la fiche ne porte plus : {phrase}")
        source = (self.DOSSIER / "scripts" / "pilier3_vae.py").read_text(encoding="utf-8")
        self.assertIn("aucune sequence d'acides amines", source.lower(),
                      "l'avertissement de tete a disparu de pilier3_vae.py")

    def test_35_le_tri_des_betalactamases_alimente_les_piliers_2_et_3(self):
        """Les deux piliers doivent avoir tourne sur les seules enzymes de
        resistance.

        La requete initiale ramenait toute la superfamille structurale, dont
        des hydrolases sans rapport avec les antibiotiques. On ne controle pas
        qu'un nom de cle figure dans le code, ce qu'un filtre desactive
        laisserait passer, mais que l'effectif inscrit dans chaque rapport
        egale le nombre d'enzymes triees.

        Portee du controle : il juge les rapports publies, pas le code. Retirer
        le filtre sans rejouer un pilier laisse donc le test passer, puisque
        les rapports restent ceux du jeu trie ; il echoue des que le pilier est
        rejoue, ce qui est le moment ou le chiffre publie cesserait d'etre vrai.
        """
        tri = self.rapport("tri_betalactamases.json")
        retenues = len(tri["md5_enzymes_de_resistance"])
        self.assertGreater(retenues, 0, "aucune enzyme de resistance retenue")
        self.assertIn(str(retenues), self.fiche(),
                      "la fiche ne publie pas le nombre d'enzymes de resistance retenues")

        vae = self.rapport("pilier3_vae.json")
        self.assertEqual(vae["n_representations"], retenues,
                         "le pilier 3 n'a pas tourne sur le jeu trie")

        p2 = self.rapport("pilier2_meropenem.json")
        self.assertIn("sequences_esm2", p2,
                      "le pilier 2 ne publie pas l'effectif retenu apres tri")
        self.assertEqual(p2["sequences_esm2"]["retenues_apres_tri"], retenues,
                         "le pilier 2 n'a pas tourne sur le jeu trie")
        self.assertGreater(p2["sequences_esm2"]["ramenees"], retenues,
                           "le tri n'a rien ecarte : la requete etait-elle bien trop large ?")

    def _tableau(self, fiche, amorce):
        """Renvoie {libelle de la premiere cellule: [cellules]} du tableau vise."""
        i = fiche.index(amorce)
        tableau = fiche[i:fiche.index("</table>", i)]
        lignes = {}
        for ligne in re.findall(r"<tr>(.*?)</tr>", tableau, re.S):
            cellules = re.findall(r"<td[^>]*>(.*?)</td>", ligne, re.S)
            if cellules:
                lignes[re.sub(r"<[^>]+>", "", cellules[0]).strip()] = cellules
        return lignes

    def test_37_le_tableau_des_trois_regimes_concorde_cellule_par_cellule(self):
        """Les trois colonnes du tableau 5.1 bis viennent du pilier 5.

        Le controle porte sur chaque cellule et non sur la presence du nombre
        dans la page : plusieurs de ces valeurs figurent aussi dans le resume,
        si bien qu'une colonne intervertie passerait autrement inapercue.
        """
        lignes = self._tableau(self.fiche(),
                               "Aire sous la courbe ROC sous trois régimes de découpage")
        r = self.rapport("pilier5_metadonnees.json")["resistance_sous_les_trois_regimes"]
        correspondance = {"Hasard stratifié (témoin)": "Hasard stratifie",
                          "Régression logistique": "Regression logistique",
                          "Forêt aléatoire": "Foret aleatoire",
                          "Gradient boosté": "XGBoost"}
        ecarts = []
        for libelle, modele in correspondance.items():
            self.assertIn(libelle, lignes, f"ligne absente : {libelle}")
            for colonne, regime in ((1, "aleatoire"), (2, "groupe_par_mlst"),
                                    (3, "groupe_par_lot")):
                attendu = self.fr(
                    r["regimes"][regime]["modeles"][modele]["roc_auc"]["moyenne"])
                obtenu = re.sub(r"<[^>]+>", "", lignes[libelle][colonne]).strip()
                if obtenu != attendu:
                    ecarts.append(f"{libelle} / {regime} : fiche {obtenu}, "
                                  f"rapport {attendu}")
        self.assertEqual(ecarts, [], "tableau des trois régimes :\n" + "\n".join(ecarts))

    def test_38_le_groupement_par_lot_retire_plus_que_le_groupement_clonal(self):
        """Le resultat central du pilier 5 doit rester vrai dans les rapports.

        Si un rejeu inversait l'ordre des deux pertes, la fiche affirmerait le
        contraire de ses propres donnees. Le test echoue alors, au lieu de
        laisser passer l'affirmation.
        """
        r = self.rapport("pilier5_metadonnees.json")["resistance_sous_les_trois_regimes"]
        aires = {reg: r["regimes"][reg]["modeles"]["XGBoost"]["roc_auc"]["moyenne"]
                 for reg in ("aleatoire", "groupe_par_mlst", "groupe_par_lot")}
        perte_clone = aires["aleatoire"] - aires["groupe_par_mlst"]
        perte_lot = aires["aleatoire"] - aires["groupe_par_lot"]
        self.assertGreater(
            perte_lot, perte_clone,
            f"la fiche affirme que le groupement par lot retire davantage, "
            f"or lot={perte_lot:.4f} et clone={perte_clone:.4f}")
        facteur = perte_lot / perte_clone
        self.assertIn(f"{facteur:.1f}".replace(".", ","), self.fiche(),
                      f"le facteur annonce dans la fiche ne vaut plus {facteur:.1f}")

    def test_39_la_prediction_du_pays_est_publiee_avec_son_temoin(self):
        """Une exactitude equilibree ne se lit pas sans son temoin au hasard.

        Avec six classes desequilibrees, 0,73 ne veut rien dire seul. Le test
        exige que la valeur ET celle du temoin figurent dans le tableau.
        """
        lignes = self._tableau(self.fiche(),
                               "Prédiction du pays depuis la seule présence de gènes")
        c = self.rapport("pilier5_metadonnees.json")["cibles"]["pays"]
        ecarts = []
        for libelle, modele in (("Hasard stratifié (témoin)", "Hasard stratifie"),
                                ("Régression logistique", "Regression logistique"),
                                ("Forêt aléatoire", "Foret aleatoire")):
            self.assertIn(libelle, lignes, f"ligne absente : {libelle}")
            for colonne, regime in ((1, "aleatoire"), (2, "groupe_par_mlst"),
                                    (3, "groupe_par_lot")):
                attendu = self.fr(c["regimes"][regime]["modeles"][modele]
                                  ["exactitude_equilibree"]["moyenne"])
                obtenu = re.sub(r"<[^>]+>", "", lignes[libelle][colonne]).strip()
                if obtenu != attendu:
                    ecarts.append(f"{libelle} / {regime} : fiche {obtenu}, "
                                  f"rapport {attendu}")
        self.assertEqual(ecarts, [], "tableau du pays :\n" + "\n".join(ecarts))
        self.assertGreater(
            c["regimes"]["groupe_par_mlst"]["modeles"]["Regression logistique"]
            ["exactitude_equilibree"]["moyenne"],
            3 * c["regimes"]["groupe_par_mlst"]["modeles"]["Hasard stratifie"]
            ["exactitude_equilibree"]["moyenne"],
            "la fiche conclut que la geographie est lisible sous groupement "
            "clonal ; le rapport ne le montre plus")

    def test_40_l_hote_est_declare_impossible_et_aucun_modele_ne_le_predit(self):
        """Une cible sans variation ne doit jamais etre presentee comme predite.

        Le jeu ne contient qu'une valeur d'hote. Le rapport doit le dire, la
        fiche doit le dire, et aucun resultat de prediction d'hote ne doit
        exister.
        """
        h = self.rapport("pilier5_metadonnees.json")["cibles"]["hote"]
        self.assertTrue(h.get("impossible"),
                        "l'hote n'est plus declare impossible dans le rapport")
        self.assertNotIn("regimes", h,
                         "un resultat de prediction d'hote a ete publie alors "
                         "que la cible n'a qu'une seule classe")
        fiche = self.fiche()
        self.assertIn("Homo sapiens", fiche)
        self.assertIn("aucun modèle n’a été entraîné", fiche,
                      "la fiche ne dit plus qu'aucun modele d'hote n'a ete entraine")

    def test_41_la_comparaison_esm2_est_appariee_et_son_signe_est_publie(self):
        """L'apport d'ESM-2 change de signe selon l'architecture.

        C'est une correction d'une affirmation anterieure, qui disait l'apport
        nul partout. Le test verifie que les deux signes sont bien ceux des
        rapports, pour qu'un rejeu ne laisse pas la phrase derriere lui.
        """
        c = self.rapport("pilier2_meropenem.json")["comparaison_appariee_jeu_complet"]
        lr = c["differences"]["Regression logistique : genes+esm2 moins genes"]
        mlp = c["differences"]["Perceptron multicouche : genes+esm2 moins genes"]
        self.assertLess(lr["difference_moyenne"], 0,
                        "la fiche annonce une perte pour la regression logistique")
        self.assertGreater(mlp["difference_moyenne"], 0,
                           "la fiche annonce un gain pour le perceptron")
        fiche = self.fiche()
        for d in (lr, mlp):
            valeur = self.fr(abs(d["difference_moyenne"]))
            self.assertIn(valeur, fiche,
                          f"différence appariée {valeur} absente de la fiche")
        self.assertGreaterEqual(c["n_plis_apparies"], 15,
                                "moins de plis apparies qu'annonce dans la fiche")

    def test_42_les_valeurs_de_shapley_sont_calculees_hors_echantillon(self):
        """Les contributions publiees ne doivent pas venir du jeu d'apprentissage.

        Le controle porte sur le rapport, pas sur le code : il compare le
        tableau de la fiche aux valeurs hors echantillon, si bien que revenir a
        un calcul en echantillon fait diverger les deux des le rejeu.
        """
        r = self.rapport("pilier4_meropenem.json")
        self.assertIn("plis de test", r.get("shap_methode", ""),
                      "le rapport ne declare plus un calcul sur les plis de test")
        comparaison = r.get("shap_en_echantillon_pour_comparaison")
        self.assertIsNotNone(
            comparaison, "la comparaison avec le calcul en echantillon a disparu")
        # Controle discriminant : si le code revenait a un calcul en
        # echantillon, shap_top20 vaudrait exactement les valeurs conservees
        # pour comparaison. Les deux doivent donc differer.
        publie = {d["gene"]: d["shap_moyen_absolu"] for d in r["shap_top20"][:10]}
        dedans = {d["gene"]: d["shap_moyen_absolu"] for d in comparaison["top10"]}
        communs = set(publie) & set(dedans)
        self.assertTrue(
            any(publie[g] != dedans[g] for g in communs),
            "les valeurs publiees sont identiques a celles calculees en "
            "echantillon : le calcul hors echantillon a disparu")
        lignes = self._tableau(self.fiche(),
                               "Dix variables les plus influentes")
        ecarts = []
        for rang, attendu in enumerate(r["shap_top20"][:10], start=1):
            cellules = lignes.get(str(rang))
            self.assertIsNotNone(cellules, f"rang {rang} absent du tableau")
            gene = re.sub(r"<[^>]+>", "", cellules[1]).strip()
            valeur = re.sub(r"<[^>]+>", "", cellules[2]).strip()
            if gene != attendu["gene"] or valeur != self.fr(attendu["shap_moyen_absolu"]):
                ecarts.append(f"rang {rang} : fiche {gene} {valeur}, "
                              f"rapport {attendu['gene']} "
                              f"{self.fr(attendu['shap_moyen_absolu'])}")
        self.assertEqual(ecarts, [], "tableau SHAP :\n" + "\n".join(ecarts))

    def test_43_le_vae_publie_ses_deux_protocoles_de_sonde(self):
        """Le protocole permissif ne doit pas etre publie seul.

        Il surestime, et l'ecart est mesure. Le test exige que les deux chiffres
        existent et que la fiche cite le strict.
        """
        r = self.rapport("pilier3_vae.json")
        e = r.get("ecart_entre_protocoles_de_la_sonde")
        self.assertIsNotNone(e, "l'ecart entre protocoles n'est plus publie")
        self.assertGreater(e["permissif"], e["strict"],
                           "le protocole permissif ne surestime plus ; la fiche "
                           "affirme pourtant qu'il surestime")
        self.assertIn(self.fr(e["strict"]), self.fiche(),
                      "la valeur du protocole strict est absente de la fiche")

    def test_44_la_regression_logistique_passe_par_le_module_de_compatibilite(self):
        """Aucun script ne doit fixer « C » ou « alpha » en dur.

        scikit-learn 1.10 a deprecie « C » au profit d'« alpha », avec retrait
        en 1.14 : ecrire l'un casse avant 1.10, l'autre cassera apres. Le test
        echoue si un script contourne scripts/compat.py.
        """
        dossier = self.DOSSIER / "scripts"
        fautifs = []
        for chemin in sorted(dossier.glob("*.py")):
            if chemin.name == "compat.py":
                continue
            texte = chemin.read_text(encoding="utf-8")
            for appel in re.findall(r"LogisticRegression\(([^)]*)\)", texte, re.S):
                if re.search(r"\b(C|alpha)\s*=", appel):
                    fautifs.append(f"{chemin.name} : LogisticRegression({appel.strip()[:60]})")
        self.assertEqual(fautifs, [],
                         "régularisation fixée en dur au lieu de compat.py :\n"
                         + "\n".join(fautifs))

    def test_36_les_empreintes_des_fichiers_sources_sont_publiees(self):
        def empreintes(noeud, chemin=""):
            """Les deux manifestes n'ont pas la meme forme : l'un liste des
            fichiers, l'autre porte des cles sha256_*. On releve les deux."""
            trouvees = []
            if isinstance(noeud, dict):
                for cle, valeur in noeud.items():
                    if cle == "sha256" or cle.startswith("sha256_"):
                        trouvees.append((f"{chemin}{cle}", valeur))
                    else:
                        trouvees += empreintes(valeur, f"{chemin}{cle}.")
            elif isinstance(noeud, list):
                for i, element in enumerate(noeud):
                    trouvees += empreintes(element, f"{chemin}{i}.")
            return trouvees

        for manifeste in ("sources.json", "sources_proteines.json"):
            chemin = self.DOSSIER / "data" / manifeste
            self.assertTrue(chemin.is_file(), f"manifeste absent : {manifeste}")
            relevees = empreintes(json.loads(chemin.read_text(encoding="utf-8")))
            self.assertTrue(relevees, f"aucune empreinte dans {manifeste}")
            for ou, empreinte in relevees:
                self.assertIsInstance(empreinte, str, f"{manifeste} : {ou} n'est pas une chaine")
                self.assertRegex(empreinte, r"^[0-9a-f]{64}$",
                                 f"{manifeste} : empreinte invalide en {ou}")


if __name__ == "__main__":
    unittest.main()
