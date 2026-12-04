# Site de la formation (version privée, hors ligne)

Ce dossier contient la **version site** de la formation (celle publiée en artifact privé sur claude.ai).

- `index.html` — l'application de lecture (navigation, recherche, thème clair/sombre) **et** l'« Atelier audio & prononciation ».
- `data.js` — tout le contenu des modules (Linux, Biosciences, Anglais) injecté sous forme de `window.FORMATION`.

## Ouvrir le site

Ouvre simplement `index.html` dans un navigateur, ou sers le dossier :

```bash
cd formation_linux_bioinformatique/site && python3 -m http.server 8000
```

puis ouvre http://localhost:8000.

## Atelier audio & prononciation

- **Écoute** : bouton 🔊 (et 🐢 Lent) — lit la phrase en anglais. Sur claude.ai, utilise la voix
  intégrée (capacité `tts`) ; en local, la voix du navigateur (`speechSynthesis`).
- **Notation vocale** : bouton 🎤 — tu parles, l'outil transcrit, compare à la phrase et met une
  note sur 10. Sur claude.ai, via la capacité `dictation` ; en local, via la reconnaissance vocale
  du navigateur (`webkitSpeechRecognition`, surtout Chrome/Edge).

La reconnaissance vocale nécessite un navigateur Chromium (Chrome/Edge) ou l'app Claude, et
l'autorisation du micro.
