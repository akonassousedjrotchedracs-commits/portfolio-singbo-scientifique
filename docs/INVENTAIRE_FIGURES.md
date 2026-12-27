# Inventaire des figures et de leur provenance

Ce document recense chaque figure versionnée du dépôt, le projet auquel elle se
rattache, le script qui la produit et la page qui l'affiche. Il est établi par
lecture du dépôt, non à la main.

Aucune figure n'est produite sans source documentée. Les figures que la colonne
« Affichée dans » laisse vide existent dans le dépôt sans être publiées : ce sont
des variantes de format ou des états antérieurs, produites par le même script que
la figure publiée et conservées pour la traçabilité.

Dernière vérification : 27 décembre 2026.

| Projet | Fichier | Produite par | Affichée dans |
|---|---|---|---|
| 05 | `project_11_ai_amr_intelligence/results/fig_protocoles_evaluation.png` | `scripts/figures.py` | `index.html`, `project_11_ai_amr_intelligence/index.html` |
| 05 | `project_11_ai_amr_intelligence/results/fig_regimes_de_groupement.png` | `scripts/figures.py` | `project_11_ai_amr_intelligence/index.html` |
| 05 | `project_01_antimicrobial_resistance/.../fig_sir_profiles.png` | `tools/make_figures.py` | `index.html`, `index.html`, `project_01_antimicrobial_resistance/index.html` |
| 05 | `project_01_antimicrobial_resistance/.../resistance_proportions.png` | `reproduce.py`, génération du 14 octobre 2026 ; le script n'écrit plus qu'en SVG | — non publiée, état antérieur |
| 05 | `project_01_antimicrobial_resistance/.../resistance_proportions.svg` | `scripts/reproduce.py` | — non publiée |
| 06 | `project_02_bacterial_sequence/.../fastq_quality_by_cycle.svg` | `scripts/reproduce_fastq_qc.py` | — non publiée |
| 06 | `project_02_bacterial_sequence/.../fig_fastq_quality_profile.png` | `tools/make_figures.py` | `index.html`, `index.html`, `project_02_bacterial_sequence/index.html` |
| 06 | `project_02_bacterial_sequence/.../fig_gc_content.png` | `tools/make_figures.py` | `project_02_bacterial_sequence/index.html` |
| 06 | `project_02_bacterial_sequence/.../sequence_qc_overview.svg` | `scripts/reproduce.py` | — non publiée |
| 07 | `project_03_sql_advanced/.../entity_relationship.svg` | `— schéma de structure, dessiné à la main, sans données` | `project_03_sql_advanced/index.html` |
| 07 | `project_03_sql_advanced/.../fig_sql_sir_profiles.png` | `tools/make_figures.py` | `index.html`, `index.html`, `project_03_sql_advanced/index.html` |
| 07 | `project_03_sql_advanced/.../sql_amr_summary.svg` | `scripts/run_pipeline.py` | — non publiée |
| 08 | `project_04_advanced_biomedical_analysis/.../amr_wilson_intervals.png` | `reproduce.py`, génération du 14 octobre 2026 ; le script n'écrit plus qu'en SVG | — non publiée, état antérieur |
| 08 | `project_04_advanced_biomedical_analysis/.../amr_wilson_intervals.svg` | `scripts/reproduce.py` | — non publiée |
| 08 | `project_04_advanced_biomedical_analysis/.../fig_wilson_forest.png` | `tools/make_figures.py` | `index.html`, `index.html`, `project_04_advanced_biomedical_analysis/index.html` |
| 03 | `project_05_memoire_soutenance_prostate/.../figure_marqueurs.png` | `tools/make_figures.py` | `index.html`, `index.html`, `index.html`, `project_05_memoire_soutenance_prostate/index.html` |
| 04 | `project_06_sante_publique/.../fig_rapport_region.png` | `scripts/analyse.py` | `project_06_sante_publique/index.html` |
| 04 | `project_06_sante_publique/.../fig_tendances_benin_region.png` | `scripts/analyse.py` | `index.html`, `project_06_sante_publique/index.html` |
| 04 | `project_06_sante_publique/.../fig_vaccination_benin.png` | `scripts/analyse.py` | `index.html`, `project_06_sante_publique/index.html` |
| 02 | `project_08_carbapenemases/.../fig_arbre_NDM.png` | `scripts/analyse.py` | — non publiée |
| 02 | `project_08_carbapenemases/.../fig_arbre_OXA_48_like.png` | `scripts/analyse.py` | `index.html` |
| 02 | `project_08_carbapenemases/.../fig_arbre_ml_NDM.png` | `scripts/arbre_ml.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_arbre_ml_OXA_48_like.png` | `scripts/arbre_ml.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_biais_depot.png` | `scripts/approfondir.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_contexte_genetique.png` | `scripts/approfondir.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_environnement.png` | `scripts/environnement.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_grappes.png` | `scripts/robustesse.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_qualite_metadonnees.png` | `scripts/analyse.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_repartition_geographique.png` | `scripts/analyse.py` | `index.html`, `index.html`, `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_robustesse.png` | `scripts/approfondir.py` | `project_08_carbapenemases/index.html` |
| 02 | `project_08_carbapenemases/.../fig_variantes_par_region.png` | `scripts/analyse.py` | `project_08_carbapenemases/index.html` |

## Dossier PAN RAM Bénin

Ce dossier n'est pas un projet du portfolio et aucune de ses figures n'est publiée.

| Fichier | Produite par |
|---|---|
| `fig_architecture_budget.png` | `scripts/analyse.py` |
| `fig_coherence_interne.png` | `scripts/analyse.py` |
| `fig_evaluabilite_indicateurs.png` | `scripts/analyse.py` |
| `fig_financement_calendrier.png` | `scripts/analyse.py` |

## Photographies

Les photographies de paillasse portées par les fiches ne sont pas des figures de
données : elles illustrent les gestes techniques et leur crédit, auteur et licence,
figure dans leur légende. Elles ne sont pas produites par un script.

## Contrôles appliqués

- Chaque figure de données a un script producteur identifié, à la seule exception
  de `entity_relationship.svg`, schéma de structure dont la légende publiée indique
  explicitement qu'il ne porte aucune donnée.
- Deux fichiers PNG, `resistance_proportions.png` et `amr_wilson_intervals.png`,
  datent du 14 octobre 2026 : leurs scripts n'écrivent plus qu'en SVG depuis. Ils ne
  sont pas publiés et ne sont plus régénérables en l'état. Ils sont conservés pour
  la traçabilité et signalés ici comme état antérieur.
- Aucune figure n'a été fabriquée pour combler un contenu manquant.
- Le projet 01 ne porte aucune figure : ses travaux ne sont pas publiés.

