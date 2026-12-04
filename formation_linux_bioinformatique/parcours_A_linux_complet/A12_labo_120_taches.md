# A12 — Laboratoire : 120 tâches pour devenir autonome

> Le but : quand on vous demande une tâche, vous ouvrez le terminal et vous la faites **seul**.
> Ce module vous entraîne exactement à cela.

## 1. La méthode pour résoudre seul n'importe quelle tâche

1. **Reformuler la tâche** en une phrase précise : quel est l'état de départ ? Quel est l'état attendu ? Comment saurai-je que c'est réussi ?
2. **Décomposer** en sous-étapes (souvent : trouver → filtrer → transformer → vérifier).
3. Pour chaque étape, **chercher l'outil** :
   - `apropos mot-clé`, `man -k mot`,
   - `tldr commande`, `commande --help`,
   - la page `man` (cherchez avec `/` dans la section EXAMPLES),
   - la documentation officielle, puis seulement ensuite les forums.
4. **Tester sur petit et sans risque** : un dossier de test, une copie du fichier, l'option `-n` ou `--dry-run`, `echo` devant la commande destructive.
5. **Exécuter**, puis **vérifier** le résultat (`ls`, `cat`, `echo $?`, `systemctl status`, `curl`).
6. **Rendre réutilisable** : si la tâche reviendra, écrivez un script, versionnez-le et documentez-le.
7. **Noter** dans votre carnet ce que vous avez appris.

Réflexes de sécurité :
- sauvegardez avant de modifier (`cp f{,.bak}`),
- n'utilisez `sudo` que si c'est nécessaire,
- ne lancez jamais une commande que vous ne comprenez pas,
- gardez une session SSH ouverte quand vous modifiez SSH ou le pare-feu.

### Exemple appliqué
> « Trouve quels utilisateurs ont un shell de connexion valide sur ce serveur. »

1. Reformulation : lister les comptes dont le shell n'est ni `nologin` ni `false`.
2. Où trouver l'information ? Avec `man 5 passwd` : le 7e champ de `/etc/passwd` est le shell.
3. Avec quel outil ? `awk -F:` pour découper selon les `:`.
4. Test : `awk -F: '{print $1, $7}' /etc/passwd | head`
5. Solution : `awk -F: '$7 !~ /(nologin|false)$/ {print $1, $7}' /etc/passwd`
6. Vérification : comparez avec `getent passwd` et `cat /etc/shells`.

---

## 2. Les 120 tâches

Travaillez dans une VM. Cochez une tâche quand vous la réussissez **sans aide**. Les solutions de certaines tâches (★) sont données en fin de module.

### Niveau 1 — Navigation et fichiers (1 à 20)
1. ★ Affichez votre dossier courant, puis allez dans `/var/log` et revenez au dossier précédent en une commande.
2. Créez `~/labo/{a,b,c}/{1,2,3}` en une seule commande, puis affichez l'arborescence.
3. ★ Créez 100 fichiers `fichier_001.txt` à `fichier_100.txt`.
4. Déplacez tous les fichiers dont le numéro est pair dans un dossier `pairs/`.
5. Renommez tous les `.txt` d'un dossier en `.md`.
6. ★ Trouvez tous les fichiers de `/etc` modifiés au cours des 2 derniers jours.
7. Trouvez le plus gros fichier de `/usr/share`.
8. Comptez le nombre de fichiers (et pas de dossiers) dans `/etc`, récursivement.
9. Affichez les 15 dernières lignes de `/var/log/syslog` et suivez-le en temps réel.
10. Créez une archive `.tar.zst` de `~/labo`, listez son contenu sans l'extraire, puis extrayez-la dans `/tmp`.
11. Créez un lien symbolique vers `/var/log` dans votre dossier personnel.
12. Trouvez et supprimez tous les fichiers vides d'une arborescence.
13. Comparez deux dossiers et affichez les fichiers qui n'existent que d'un côté.
14. Affichez la taille de chaque sous-dossier de `/var`, triée.
15. Trouvez à quel paquet appartient `/usr/bin/curl`.
16. Calculez le SHA-256 d'un fichier et vérifiez-le avec `sha256sum -c`.
17. Affichez les fichiers cachés de votre dossier personnel uniquement.
18. Copiez un dossier en conservant les droits, les dates et les liens.
19. Trouvez tous les liens symboliques cassés dans `/etc`.
20. Créez un fichier de 1 Go rempli de zéros, en une seconde.

### Niveau 2 — Texte et flux (21 à 40)
21. ★ Comptez le nombre de lignes, de mots et de caractères de `/etc/services`.
22. Affichez les lignes 50 à 60 d'un fichier.
23. ★ Listez les 10 commandes les plus utilisées de votre historique.
24. Extrayez la liste des utilisateurs de `/etc/passwd`, triée alphabétiquement.
25. Remplacez toutes les occurrences de « http: » par « https: » dans un fichier, en gardant une sauvegarde.
26. Supprimez les lignes vides et les commentaires d'un fichier de configuration.
27. Comptez combien de fois chaque shell est utilisé dans `/etc/passwd`.
28. ★ Extrayez toutes les adresses IPv4 d'un fichier journal, avec leur nombre d'occurrences.
29. Convertissez un CSV (séparateur `;`) en TSV.
30. Affichez la 3e colonne d'un CSV, puis calculez sa somme et sa moyenne.
31. Joignez deux fichiers sur une colonne commune (`join`).
32. Mettez en majuscules toute la 2e colonne d'un fichier.
33. Retirez les doublons d'un fichier **sans** changer l'ordre des lignes.
34. Affichez les lignes communes à deux fichiers, puis celles qui sont uniquement dans le premier.
35. Numérotez les lignes non vides d'un fichier.
36. Extrayez d'une API JSON (`curl` + `jq`) une liste de noms.
37. Découpez un gros fichier en morceaux de 1 000 lignes.
38. Inversez l'ordre des colonnes d'un fichier TSV.
39. Corrigez les fins de ligne Windows (`\r\n`) d'un fichier.
40. Remplacez les tabulations par 4 espaces, puis faites l'inverse.

### Niveau 3 — Utilisateurs, droits, processus, paquets (41 à 60)
41. Créez l'utilisateur `test1`, forcez-le à changer son mot de passe à la 1re connexion, puis supprimez-le avec son dossier.
42. ★ Créez un dossier partagé `/srv/projet` pour le groupe `projet`, où tous les nouveaux fichiers appartiennent au groupe.
43. Donnez à un utilisateur le droit de redémarrer nginx **uniquement**, via sudoers.
44. Trouvez tous les fichiers SUID du système.
45. Rendez un script exécutable seulement par son propriétaire.
46. Lancez un processus long, mettez-le en arrière-plan, ramenez-le au premier plan, puis tuez-le proprement.
47. ★ Trouvez le processus qui écoute sur le port 22.
48. Affichez les 5 processus qui consomment le plus de CPU.
49. Lancez une commande avec une priorité minimale.
50. Installez un paquet, listez ses fichiers, puis purgez-le.
51. Trouvez quels paquets peuvent être mis à jour.
52. ★ Écrivez un service systemd qui exécute un script au démarrage et redémarre en cas d'échec.
53. Affichez les journaux d'un service depuis une heure, filtrés sur le mot « error ».
54. Trouvez quels services ont échoué au dernier démarrage.
55. Désactivez un service au démarrage sans l'arrêter maintenant.
56. Limitez un service à 512 Mo de RAM.
57. Trouvez qui s'est connecté à la machine au cours de la semaine.
58. Programmez une tâche cron qui s'exécute tous les lundis à 7 h 30.
59. Remplacez cette tâche par un timer systemd équivalent.
60. Trouvez quel processus a été tué par l'OOM killer (après avoir provoqué la situation).

### Niveau 4 — Disques et réseau (61 à 80)
61. Ajoutez un disque à la VM, partitionnez-le, formatez-le en ext4 et montez-le de façon permanente par UUID.
62. Agrandissez un volume logique LVM de 1 Go à chaud.
63. Créez un fichier swap de 2 Go actif au démarrage.
64. ★ Trouvez ce qui remplit le disque et libérez de l'espace sans rien casser.
65. Configurez une adresse IP statique avec Netplan (et `netplan try`).
66. ★ Trouvez votre adresse IP, votre passerelle et vos serveurs DNS.
67. Testez si le port 443 d'un site est ouvert, sans navigateur.
68. Mettez en place la connexion SSH par clé et désactivez les mots de passe.
69. Créez un alias SSH avec un rebond (ProxyJump).
70. Transférez un dossier de 2 Go avec reprise en cas de coupure.
71. Ouvrez une application web distante (port 8080) en local par tunnel SSH.
72. Configurez UFW pour n'autoriser que SSH et HTTP/HTTPS.
73. Bloquez une adresse IP précise.
74. Capturez 20 paquets DNS avec tcpdump.
75. Partagez un dossier par NFS vers une autre VM.
76. Montez un partage Samba de façon permanente.
77. Mettez en place un tunnel WireGuard entre deux VM.
78. Mesurez le débit réseau entre deux VM.
79. Trouvez combien de connexions TCP sont établies et vers quelles IP.
80. Résolvez un nom de domaine en interrogeant directement un serveur DNS précis.

### Niveau 5 — Scripts et automatisation (81 à 100)
81. ★ Écrivez un script qui prend un dossier en argument et affiche le nombre de fichiers par extension.
82. Écrivez un script qui sauvegarde un dossier dans une archive datée et ne garde que les 7 dernières.
83. Écrivez un script avec getopts (`-v` verbeux, `-o` sortie, `-h` aide).
84. Écrivez un script qui vérifie qu'une liste de sites répond (code 200).
85. Écrivez un script qui crée des utilisateurs depuis un CSV.
86. Écrivez un script qui alerte (dans le journal) si un disque dépasse 80 %.
87. Écrivez un script qui renomme des photos selon leur date (`exiftool` ou `stat`).
88. Rendez un script idempotent (on peut le relancer sans effet de bord).
89. Ajoutez un verrou `flock` à un script lancé par cron.
90. Ajoutez un `trap` qui nettoie les fichiers temporaires.
91. Faites passer tous vos scripts dans ShellCheck sans avertissement.
92. Écrivez un Makefile qui compresse tous les `.log` modifiés seulement.
93. Versionnez vos scripts dans Git avec des commits clairs et un `.gitignore`.
94. Écrivez un playbook Ansible qui installe vos outils sur 2 VM.
95. Ajoutez un rôle Ansible avec un modèle Jinja2.
96. Écrivez en Python un script qui lit un CSV et produit un résumé statistique.
97. Surveillez un dossier avec inotifywait et compressez automatiquement chaque nouveau fichier.
98. Lancez 4 tâches en parallèle avec `xargs -P` ou `parallel`.
99. Écrivez un menu interactif `select` d'administration.
100. Générez chaque soir un rapport HTML de l'état du système.

### Niveau 6 — Services, sécurité, conteneurs, dépannage (101 à 120)
101. Installez nginx et servez un site statique sur un `server_name` personnalisé.
102. Mettez une application Python derrière nginx en reverse proxy, avec systemd.
103. Créez une base PostgreSQL, un utilisateur, une table, et faites une sauvegarde puis une restauration.
104. Lancez un conteneur nginx qui sert un dossier local.
105. Écrivez un Dockerfile non root pour une petite application.
106. Écrivez un `compose.yaml` (application + base de données + volume).
107. Durcissez SSH selon le module 06 et testez avec ssh-audit.
108. Installez et configurez fail2ban, puis provoquez et levez un bannissement.
109. Lancez Lynis, puis corrigez 5 recommandations et remontez le score.
110. Configurez auditd pour surveiller `/etc/sudoers`.
111. Chiffrez un fichier avec GPG, puis avec age.
112. Créez un volume chiffré LUKS dans un fichier.
113. Mettez en place des sauvegardes restic chiffrées et testez la restauration.
114. Réparez un `/etc/fstab` volontairement cassé.
115. Récupérez l'accès à une VM dont vous avez « oublié » le mot de passe.
116. Réparez GRUB depuis une ISO live (en chroot).
117. Diagnostiquez une machine lente (stress-ng lancé par un « collègue »).
118. Réparez apt bloqué (`dpkg` interrompu).
119. Un site renvoie 502 : trouvez la cause (l'application est arrêtée) et réparez.
120. **Projet final** : reconstruisez entièrement un serveur web sécurisé, supervisé et sauvegardé avec Ansible, sur une VM vierge, en moins de 30 minutes.

---

## 3. Mises en situation (« on vous demande… »)

Pour chacune, appliquez la méthode : reformuler, décomposer, outils, test, exécution, vérification, documentation.

1. **« Le serveur est lent depuis ce matin. »** → analyse en 60 secondes (A11), journaux, ce qui a changé (`/var/log/apt/history.log`, `last`).
2. **« Un collègue a supprimé un fichier important hier. »** → sauvegardes (restic/Timeshift), instantané LVM/Btrfs, ou `lsof +L1` si le fichier est encore ouvert.
3. **« On a reçu un avertissement : quelqu'un essaie de se connecter en SSH. »** → `journalctl -u ssh`, top des IP, fail2ban, durcissement de SSH.
4. **« Il faut ajouter 5 stagiaires avec accès au dossier du projet. »** → script CSV (A10, projet 3), groupe, dossier SGID.
5. **« Le site web affiche une erreur de certificat. »** → `openssl s_client`, `certbot certificates`, `systemctl list-timers` (le renouvellement), l'heure du système.
6. **« Il faut que ce script tourne chaque nuit et qu'on soit prévenu s'il échoue. »** → timer systemd, `OnFailure=` vers une unité d'alerte, journal.
7. **« Peux-tu vérifier si une hypothèse est vraie : les erreurs 500 viennent-elles toutes du même chemin ? »** → `awk '$9 == 500 {print $7}' access.log | sort | uniq -c`, puis conclusion argumentée.

---

## 4. Solutions des tâches marquées ★

```bash
# 1
pwd ; cd /var/log ; cd -
# 3
touch fichier_{001..100}.txt
# 6
find /etc -type f -mtime -2 2>/dev/null
# 21
wc -l -w -c /etc/services
# 23
history | awk '{print $2}' | sort | uniq -c | sort -rn | head
# 28
grep -oE '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b' fichier.log | sort | uniq -c | sort -rn
# 42
sudo groupadd projet ; sudo mkdir -p /srv/projet
sudo chown root:projet /srv/projet ; sudo chmod 2775 /srv/projet
# 47
sudo ss -tlnp 'sport = :22'      # ou : sudo lsof -i :22
# 52  (/etc/systemd/system/montache.service)
#   [Unit]
#   Description=Ma tâche
#   [Service]
#   ExecStart=/usr/local/bin/montache.sh
#   Restart=on-failure
#   [Install]
#   WantedBy=multi-user.target
sudo systemctl daemon-reload && sudo systemctl enable --now montache
# 64
df -h ; sudo du -xh --max-depth=1 / 2>/dev/null | sort -h | tail
sudo journalctl --vacuum-size=200M ; sudo apt clean ; sudo lsof +L1
# 66
ip -br a ; ip r | grep default ; resolvectl status | grep -A2 'DNS Servers'
# 81
#!/usr/bin/env bash
set -euo pipefail
dir=${1:?usage: $0 DOSSIER}
find "$dir" -type f -name '*.*' | sed 's/.*\.//' | sort | uniq -c | sort -rn
```

Pour toutes les autres tâches : la réponse se trouve dans les modules du parcours A, dans `man`, et dans votre capacité à chercher. **C'est précisément la compétence que vous développez.**
