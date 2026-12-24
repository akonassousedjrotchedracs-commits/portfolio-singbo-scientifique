# Note technique — antibiotiques de recours au Bénin

Note adressée aux autorités sanitaires béninoises, tirée des résultats du
projet 03. Elle expose ce que l'analyse établit, ce que cela implique, et
cinq propositions dont chacune est assortie de la manière dont sa réalisation
se vérifie.

## Fichiers

| Fichier | Rôle |
|---|---|
| `generer_note.py` | Produit la note. Lit `../results/synthese.json` et `../data/presence_lnme.csv` : aucun chiffre n'est recopié à la main. |
| `note_antibiotiques_recours_benin.docx` | Version modifiable, à ouvrir dans un traitement de texte. |
| `note_antibiotiques_recours_benin.pdf` | Version à envoyer. |

## Régénérer

```bash
python3 -I generer_note.py
soffice --headless --convert-to pdf --outdir . note_antibiotiques_recours_benin.docx
```

## Changer le destinataire

Les constantes `DESTINATAIRE` et `COPIES`, en tête de `generer_note.py`,
contiennent les seules lignes à modifier pour réorienter la note vers une
autre direction. Relancer le script suffit.

## Contrôle des références

Les sept références bibliographiques ont été vérifiées une à une sur PubMed
(premier auteur, revue, année). La recommandation de l'IDSA citée est celle
de 2026, la plus récente à la date de rédaction.
