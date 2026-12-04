# A11 — Performance, supervision et cloud

## 1. La méthode USE (Brendan Gregg)

Pour **chaque ressource** (CPU, mémoire, disque, réseau), vérifiez :
- **U**tilisation : quelle part du temps la ressource est-elle occupée ?
- **S**aturation : y a-t-il une file d'attente ?
- **E**rreurs : y a-t-il des erreurs ?

| Ressource | Utilisation | Saturation | Erreurs |
|-----------|-------------|------------|---------|
| CPU | `mpstat -P ALL 1` (%usr + %sys) | `vmstat 1` (colonne r > nombre de cœurs), charge moyenne | `dmesg` |
| Mémoire | `free -h` | `vmstat 1` (si/so > 0 : le système utilise le swap), OOM | `dmesg` |
| Disque | `iostat -xz 1` (%util) | `iostat` (aqu-sz, r_await/w_await) | `smartctl`, `dmesg` |
| Réseau | `sar -n DEV 1` | `ss -s`, `nstat` (retransmissions) | `ip -s link` |

## 2. L'analyse en 60 secondes

```bash
sudo apt install sysstat
uptime                 # charge moyenne sur 1, 5 et 15 min : tendance qui monte ou qui descend ?
dmesg -T | tail        # erreurs du noyau, OOM
vmstat 1 5             # r (file d'attente du CPU), si/so (swap), wa (attente des entrées-sorties)
mpstat -P ALL 1 3      # un cœur saturé = un programme qui ne se parallélise pas
pidstat 1 3            # CPU par processus
iostat -xz 1 3         # disques : %util, temps d'attente
free -h
sar -n DEV 1 3         # débit réseau
sar -n TCP,ETCP 1 3    # connexions, retransmissions
top                    # (ou htop) vue d'ensemble
```
**Charge moyenne** : c'est le nombre moyen de processus en état R ou D. Sur une machine à 4 cœurs, une charge de 4 signifie un usage à 100 %. Une charge élevée avec un CPU au repos indique une attente d'entrées-sorties (des processus en état D).

## 3. Tester les performances (benchmarks)

```bash
sudo apt install stress-ng fio iperf3 sysbench
stress-ng --cpu 4 --timeout 30s --metrics-brief
sysbench cpu run ; sysbench memory run
fio --name=test --rw=randread --bs=4k --size=1G --numjobs=4 --iodepth=32 --runtime=30 --time_based --group_reporting --direct=1
iperf3 -s   # serveur ; puis : iperf3 -c ip_serveur -P 4
```

## 4. Réglages courants

- `vm.swappiness=10` pour un serveur avec beaucoup de RAM.
- Limites de fichiers ouverts : `LimitNOFILE=65535` dans le service concerné.
- Ordonnanceur des entrées-sorties : `cat /sys/block/nvme0n1/queue/scheduler` (`none` ou `mq-deadline` pour un SSD).
- `tuned` (profils de réglage : `throughput-performance`, `powersave`).
- Montages en `noatime`.
- Mesurez **avant et après** chaque changement : un réglage sans mesure n'est qu'une superstition.

## 5. Supervision : Prometheus + Grafana avec Docker Compose

`compose.yaml` :
```yaml
services:
  node-exporter:
    image: prom/node-exporter:v1.8.2
    pid: host
    network_mode: host
    volumes: ["/:/host:ro,rslave"]
    command: ["--path.rootfs=/host"]
    restart: unless-stopped
  prometheus:
    image: prom/prometheus:v2.54.1
    network_mode: host
    volumes: ["./prometheus.yml:/etc/prometheus/prometheus.yml:ro", "promdata:/prometheus"]
    restart: unless-stopped
  grafana:
    image: grafana/grafana:11.2.0
    network_mode: host
    volumes: ["grafdata:/var/lib/grafana"]
    restart: unless-stopped
volumes: { promdata: {}, grafdata: {} }
```
`prometheus.yml` :
```yaml
global: { scrape_interval: 15s }
scrape_configs:
  - job_name: noeuds
    static_configs:
      - targets: ["localhost:9100"]     # ajoutez vos autres serveurs ici
```
Lancez `docker compose up -d`, puis ouvrez Grafana sur http://localhost:3000 (identifiants `admin`/`admin` à changer). Ajoutez la source Prometheus (`http://localhost:9090`) et importez le tableau de bord « Node Exporter Full » (ID 1860).
> En production, ces ports ne doivent pas être exposés sur Internet : utilisez le pare-feu, un tunnel SSH ou le VPN.

Requêtes PromQL utiles :
```
100 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100     # % de CPU utilisé
(1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) * 100           # % de mémoire utilisée
100 - node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"} * 100   # % de disque utilisé
```
Alternatives plus simples : **Netdata** (une seule commande, très visuel), **Uptime Kuma** (disponibilité des sites), **Zabbix** (complet).

## 6. Journaux centralisés

- Envoyez les journaux de rsyslog vers un serveur central avec la ligne `*.* @@serveur-logs:514` (TCP), dans `/etc/rsyslog.d/90-distant.conf`.
- Pile moderne : **Loki + Promtail/Alloy + Grafana**, ou Elasticsearch/OpenSearch.
- `journalctl -o json | jq` permet d'exploiter les journaux de façon structurée.

## 7. Le cloud

### Un serveur dans le cloud (VPS)
Les fournisseurs (Hetzner, OVHcloud, Scaleway, DigitalOcean, AWS, GCP, Azure…) suivent tous le même principe :
1. créer la VM en ajoutant **votre clé SSH publique**,
2. vous connecter avec `ssh root@IP` ou `ssh ubuntu@IP`,
3. **durcir immédiatement** (module 06) : des robots tentent de se connecter dans les minutes qui suivent.

### cloud-init : configurer une machine dès son premier démarrage
`user-data.yaml` :
```yaml
#cloud-config
hostname: web01
users:
  - name: akona
    groups: [sudo]
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    ssh_authorized_keys:
      - ssh-ed25519 AAAA... votre_cle
package_update: true
package_upgrade: true
packages: [ufw, fail2ban, unattended-upgrades, nginx]
runcmd:
  - ufw allow OpenSSH
  - ufw allow 'Nginx Full'
  - ufw --force enable
  - sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
  - systemctl restart ssh
```
Testez-le en local : `multipass launch 24.04 --name test --cloud-init user-data.yaml`

### L'infrastructure as code avec Terraform / OpenTofu
```hcl
# main.tf (exemple générique ; chaque fournisseur a son « provider »)
terraform {
  required_providers { hcloud = { source = "hetznercloud/hcloud" } }
}
provider "hcloud" { token = var.hcloud_token }
variable "hcloud_token" { sensitive = true }

resource "hcloud_server" "web" {
  name        = "web01"
  image       = "ubuntu-24.04"
  server_type = "cx22"
  user_data   = file("user-data.yaml")
}
output "ip" { value = hcloud_server.web.ipv4_address }
```
```bash
tofu init ; tofu plan ; tofu apply ; tofu destroy    # (ou terraform ...)
```

### Stockage objet et synchronisation
```bash
sudo apt install rclone && rclone config     # configure S3, Google Drive, OneDrive, Backblaze…
rclone sync /srv/sauvegardes distant:bucket/sauvegardes --progress
```

### Bonnes pratiques cloud
- Activez la double authentification sur la console du fournisseur.
- Définissez des alertes de **budget**.
- Détruisez ce que vous n'utilisez plus.
- Ne mettez jamais de clé d'API dans Git.
- Configurez les pare-feu du fournisseur (security groups) **en plus** d'UFW.
- Faites des sauvegardes hors du fournisseur.

## Exercices A11

1. Lancez `stress-ng` successivement sur le CPU, la mémoire et le disque, et identifiez chaque goulot avec l'analyse en 60 secondes.
2. Mesurez les performances du disque avec fio (lecture aléatoire 4k et lecture séquentielle 1M) et interprétez les résultats.
3. Déployez Prometheus, node-exporter et Grafana pour superviser vos deux VM, puis créez une alerte quand le disque dépasse 85 %.
4. Créez une VM Multipass entièrement configurée par cloud-init (utilisateur, pare-feu, nginx).
5. Si vous avez un compte cloud : créez un VPS avec Terraform/OpenTofu, durcissez-le avec Ansible, puis détruisez-le.
