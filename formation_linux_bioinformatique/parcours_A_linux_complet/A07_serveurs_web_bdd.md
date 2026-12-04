# A07 — Serveurs web, déploiement d'applications et bases de données

## 1. Comment fonctionne le web (en bref)

Le navigateur demande l'adresse IP au **DNS**, ouvre une connexion TCP sur le port **443**, établit le chiffrement **TLS** (avec un certificat), puis envoie une requête **HTTP** (`GET /page`). Le serveur répond avec un code (200 OK, 301 redirection, 403 interdit, 404 introuvable, 500 erreur serveur, 502 application injoignable) et un contenu.

```bash
curl -I https://ubuntu.com
curl -s -o /dev/null -w '%{http_code}\n' https://ubuntu.com
```

## 2. nginx

```bash
sudo apt install nginx
systemctl status nginx
curl localhost              # page par défaut
```
Organisation des fichiers :
- `/etc/nginx/nginx.conf` : configuration globale,
- `/etc/nginx/sites-available/` : un fichier par site, et `sites-enabled/` pour les liens vers les sites actifs,
- `/var/www/` : le contenu,
- `/var/log/nginx/access.log` et `error.log` : les journaux.

### Un site statique
```bash
sudo mkdir -p /var/www/monsite && echo '<h1>Bonjour</h1>' | sudo tee /var/www/monsite/index.html
sudo tee /etc/nginx/sites-available/monsite <<'EOF'
server {
    listen 80;
    server_name monsite.exemple.org;
    root /var/www/monsite;
    index index.html;
    location / { try_files $uri $uri/ =404; }
    access_log /var/log/nginx/monsite.access.log;
}
EOF
sudo ln -s /etc/nginx/sites-available/monsite /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx      # TOUJOURS tester avant de recharger
```
Pour tester sans DNS : `curl -H 'Host: monsite.exemple.org' http://localhost`, ou ajoutez une ligne dans `/etc/hosts`.

### Reverse proxy vers une application
```nginx
server {
    listen 80;
    server_name app.exemple.org;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    client_max_body_size 50M;
}
```

### HTTPS gratuit avec Let's Encrypt
Il faut un vrai nom de domaine qui pointe vers le serveur, et le port 80 ouvert.
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d monsite.exemple.org
sudo certbot renew --dry-run          # le renouvellement est automatique (timer systemd)
```
Durcissement de base dans `http {}` : `server_tokens off;`, et les en-têtes `add_header Strict-Transport-Security "max-age=31536000" always;` et `add_header X-Content-Type-Options nosniff;`.

**Caddy** est une alternative plus simple : HTTPS automatique avec une configuration de 3 lignes.
```
monsite.exemple.org {
    reverse_proxy 127.0.0.1:8000
}
```
**Apache** (`apache2`) reste très répandu : `a2ensite`, `a2enmod`, `apache2ctl configtest`.

## 3. Déployer une application Python (FastAPI) en production

```bash
sudo adduser --system --group --home /opt/api api
sudo -u api python3 -m venv /opt/api/venv
sudo -u api /opt/api/venv/bin/pip install fastapi "uvicorn[standard]" gunicorn
sudo -u api tee /opt/api/main.py <<'EOF'
from fastapi import FastAPI
app = FastAPI()
@app.get("/")
def racine():
    return {"statut": "ok"}
EOF
```
`/etc/systemd/system/api.service` :
```ini
[Unit]
Description=API FastAPI
After=network.target

[Service]
User=api
Group=api
WorkingDirectory=/opt/api
ExecStart=/opt/api/venv/bin/gunicorn -k uvicorn.workers.UvicornWorker -w 2 -b 127.0.0.1:8000 main:app
Restart=on-failure
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload && sudo systemctl enable --now api
curl 127.0.0.1:8000 ; journalctl -u api -f
```
Enfin, ajoutez le reverse proxy nginx décrit plus haut, puis certbot. Le résultat est un service propre, sécurisé et redémarré automatiquement en cas de panne.

## 4. Analyser les journaux web

```bash
# Les 10 IP les plus actives
awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -rn | head
# Les pages en erreur 404
awk '$9 == 404 {print $7}' /var/log/nginx/access.log | sort | uniq -c | sort -rn | head
# Requêtes par heure
awk '{print substr($4, 14, 2)}' /var/log/nginx/access.log | sort | uniq -c
sudo apt install goaccess && goaccess /var/log/nginx/access.log --log-format=COMBINED   # tableau de bord
```

## 5. PostgreSQL

```bash
sudo apt install postgresql
sudo -u postgres psql
```
```sql
CREATE ROLE alice WITH LOGIN PASSWORD 'phrase-de-passe-longue';
CREATE DATABASE labo OWNER alice;
\q
```
```bash
psql -h localhost -U alice -d labo
```
Les commandes de `psql` :
| Commande | Action |
|----------|--------|
| `\l` | lister les bases |
| `\c base` | se connecter à une base |
| `\dt` | lister les tables |
| `\d table` | décrire une table |
| `\du` | lister les rôles |
| `\x` | affichage étendu |
| `\timing` | afficher la durée des requêtes |
| `\i fichier.sql` | exécuter un fichier |
| `\copy` | importer ou exporter un CSV |
| `\q` | quitter |

Fichiers de configuration (`/etc/postgresql/16/main/`) :
- `postgresql.conf` : `listen_addresses = 'localhost'`, c'est-à-dire **pas** d'exposition sur Internet,
- `pg_hba.conf` : qui a le droit de se connecter, depuis où, et avec quelle méthode (`scram-sha-256`).

### Le SQL essentiel
```sql
CREATE TABLE clients (
    id        SERIAL PRIMARY KEY,
    nom       TEXT NOT NULL,
    ville     TEXT,
    inscrit   DATE DEFAULT CURRENT_DATE
);
CREATE TABLE commandes (
    id         SERIAL PRIMARY KEY,
    client_id  INT REFERENCES clients(id),
    montant    NUMERIC(10,2) CHECK (montant >= 0),
    date_cmd   TIMESTAMP DEFAULT now()
);
INSERT INTO clients (nom, ville) VALUES ('Awa', 'Cotonou'), ('Koffi', 'Parakou');
INSERT INTO commandes (client_id, montant) VALUES (1, 15000), (1, 4200), (2, 9900);

SELECT nom, ville FROM clients WHERE ville = 'Cotonou' ORDER BY nom;
SELECT c.nom, COUNT(*) AS nb, SUM(o.montant) AS total
FROM clients c JOIN commandes o ON o.client_id = c.id
GROUP BY c.nom HAVING SUM(o.montant) > 10000 ORDER BY total DESC;
SELECT c.nom FROM clients c LEFT JOIN commandes o ON o.client_id = c.id WHERE o.id IS NULL;  -- clients sans commande
UPDATE clients SET ville = 'Porto-Novo' WHERE id = 2;
DELETE FROM commandes WHERE montant = 0;
CREATE INDEX ON commandes (client_id);
EXPLAIN ANALYZE SELECT * FROM commandes WHERE client_id = 1;     -- l'index est-il utilisé ?
BEGIN; UPDATE ...; ROLLBACK;   -- transaction : on peut tout annuler
```
Concepts à maîtriser ensuite : jointures (INNER, LEFT, FULL), sous-requêtes, CTE (`WITH`), fonctions de fenêtrage (`ROW_NUMBER() OVER (PARTITION BY ...)`), vues, contraintes, transactions et isolation, droits (`GRANT`).

### Sauvegarder et restaurer
```bash
pg_dump -U alice -Fc labo > labo_$(date +%F).dump
pg_restore -U alice -d labo_test labo_2026-03-01.dump
sudo -u postgres pg_dumpall > tout.sql
```
Automatisez ces sauvegardes avec un timer systemd (module 05) et envoyez-les hors du serveur.

## 6. MariaDB / MySQL (en bref)

```bash
sudo apt install mariadb-server
sudo mysql_secure_installation
sudo mysql
```
```sql
CREATE DATABASE app; CREATE USER 'app'@'localhost' IDENTIFIED BY '...'; GRANT ALL ON app.* TO 'app'@'localhost';
```
Sauvegarde : `mysqldump app > app.sql`.

## 7. Autres services à connaître

| Service | Usage | Installation |
|---------|-------|--------------|
| **Redis** | Cache, files d'attente | `apt install redis-server` ; `redis-cli ping` |
| **SQLite** | Base de données dans un fichier | `apt install sqlite3` |
| **msmtp** | Envoyer des e-mails d'alerte via un compte SMTP | `apt install msmtp-mta` |
| Postfix + Dovecot | Vrai serveur de messagerie (complexe : SPF, DKIM, DMARC, réputation) | à n'entreprendre qu'en connaissance de cause |
| **Nextcloud** | Cloud personnel (fichiers, agenda) | `sudo snap install nextcloud` |
| **Gitea / Forgejo** | GitHub auto-hébergé | binaire ou Docker |

## Exercices A07

1. Hébergez deux sites statiques sur le même nginx (deux `server_name`) et testez-les avec `curl -H Host:`.
2. Déployez l'API FastAPI derrière nginx avec un service systemd durci. Tuez le processus et vérifiez le redémarrage automatique.
3. Si vous avez un domaine : activez HTTPS avec certbot et obtenez la note A sur ssllabs.com.
4. Créez dans PostgreSQL une base « bibliothèque » (livres, auteurs, emprunts) et écrivez 10 requêtes, dont 3 jointures et 2 agrégations.
5. Programmez une sauvegarde quotidienne `pg_dump` avec rotation sur 7 jours, puis testez la restauration dans une autre base.
6. Analysez un `access.log` : top des IP, des codes HTTP et des pages, puis générez un rapport goaccess.
