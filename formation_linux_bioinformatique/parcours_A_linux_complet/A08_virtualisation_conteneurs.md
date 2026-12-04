# A08 — Virtualisation et conteneurs

## 1. Les concepts

| | Machine virtuelle | Conteneur |
|---|-------------------|-----------|
| Ce qui est isolé | Une machine entière (avec son propre noyau) | Des processus (noyau **partagé**) |
| Technologie | Hyperviseur (KVM, VirtualBox, Hyper-V) | namespaces + cgroups (voir A04) |
| Démarrage | quelques dizaines de secondes | moins d'une seconde |
| Taille | plusieurs Go | quelques Mo à quelques centaines de Mo |
| Isolation | forte | moyenne |
| Exemples | KVM/libvirt, Multipass, VirtualBox | Docker, Podman, LXD/Incus |

- **Hyperviseur de type 1** : il tourne directement sur le matériel (KVM fait partie du noyau Linux, ESXi, Proxmox).
- **Hyperviseur de type 2** : il tourne comme une application (VirtualBox).

## 2. KVM / QEMU / libvirt (la virtualisation native de Linux)

```bash
sudo apt install cpu-checker && kvm-ok          # le processeur supporte-t-il la virtualisation ?
sudo apt install qemu-kvm libvirt-daemon-system virtinst virt-manager
sudo usermod -aG libvirt,kvm $USER              # puis déconnectez-vous et reconnectez-vous
virt-manager                                    # interface graphique
```
En ligne de commande :
```bash
virt-install --name vm1 --memory 2048 --vcpus 2 \
  --disk size=20 --cdrom ~/iso/ubuntu-24.04-live-server-amd64.iso \
  --os-variant ubuntu24.04 --network network=default --graphics vnc
virsh list --all
virsh start vm1 ; virsh shutdown vm1 ; virsh destroy vm1     # destroy = débrancher la prise
virsh console vm1
virsh snapshot-create-as vm1 avant-test ; virsh snapshot-list vm1 ; virsh snapshot-revert vm1 avant-test
virsh dominfo vm1 ; virsh domifaddr vm1
virsh net-list --all
virsh undefine vm1 --remove-all-storage
qemu-img info disque.qcow2 ; qemu-img create -f qcow2 disque.qcow2 20G
```

## 3. Multipass et LXD/Incus (outils Canonical)

```bash
# Multipass : des VM Ubuntu en une commande
multipass launch 24.04 --name dev --cpus 2 --memory 4G --disk 20G --cloud-init config.yaml
multipass exec dev -- sudo apt update
multipass mount ~/projets dev:/home/ubuntu/projets
multipass transfer fichier dev:/home/ubuntu/

# LXD : des « conteneurs système » (un Ubuntu complet, mais léger)
sudo snap install lxd && sudo lxd init --minimal
lxc launch ubuntu:24.04 c1
lxc list ; lxc exec c1 -- bash
lxc snapshot c1 s1 ; lxc restore c1 s1
lxc launch ubuntu:24.04 vm1 --vm      # LXD sait aussi lancer de vraies VM
lxc delete -f c1
```
**Incus** est un fork communautaire de LXD, avec les mêmes commandes (`incus launch`…).

## 4. Docker

### Installation
```bash
sudo apt install docker.io docker-compose-v2      # paquets Ubuntu (simple)
# Ou la version la plus récente depuis le dépôt officiel de Docker (voir docs.docker.com/engine/install/ubuntu)
sudo usermod -aG docker $USER    # ⚠️ appartenir au groupe docker équivaut à être root (voir le module 06)
docker run hello-world
```

### Les commandes essentielles
```bash
docker run -d --name web -p 8080:80 nginx:1.27          # lancer en arrière-plan
docker ps ; docker ps -a
docker logs -f web
docker exec -it web bash          # entrer dans le conteneur
docker stop web ; docker start web ; docker rm -f web
docker images ; docker pull ubuntu:24.04 ; docker rmi image
docker inspect web | jq '.[0].NetworkSettings.IPAddress'
docker stats                      # consommation de ressources
docker system df ; docker system prune -a
```

### Volumes : les données persistantes
Un conteneur est **jetable**. Ses données doivent donc vivre dans un volume ou un dossier monté.
```bash
docker volume create pgdata
docker run -d --name pg -e POSTGRES_PASSWORD=secret -v pgdata:/var/lib/postgresql/data postgres:16
docker run --rm -v "$PWD":/travail -w /travail python:3.12 python script.py   # monter le dossier courant
```

### Réseaux
```bash
docker network create monreseau
docker run -d --network monreseau --name db postgres:16
docker run -d --network monreseau --name app monimage   # « app » joint la base par le nom « db »
```

### Écrire un Dockerfile
```dockerfile
# Construction en plusieurs étapes : une image finale petite et propre
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -r -u 1001 appuser
USER appuser                       # ne pas tourner en root
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000')"
CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000", "main:app"]
```
```bash
docker build -t monapi:1.0 .
docker run -d -p 8000:8000 monapi:1.0
docker history monapi:1.0          # taille de chaque couche
```
Bonnes pratiques :
- une image de base **précise** (pas `latest`),
- un `.dockerignore`,
- les instructions qui changent rarement d'abord (pour profiter du cache),
- un utilisateur non root,
- aucun secret dans l'image,
- une analyse de vulnérabilités avec `trivy image monapi:1.0`.

### Docker Compose : une application à plusieurs services
`compose.yaml` :
```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD_FILE: /run/secrets/db_mdp
      POSTGRES_DB: app
    volumes: [dbdata:/var/lib/postgresql/data]
    secrets: [db_mdp]
    restart: unless-stopped
  api:
    build: .
    depends_on: [db]
    environment:
      DB_HOST: db                              # le nom du service sert de nom d'hôte
      DB_USER: app
      DB_PASSWORD_FILE: /run/secrets/db_mdp    # l'application lit le mot de passe dans ce fichier
    secrets: [db_mdp]
    ports: ["127.0.0.1:8000:8000"]       # exposée en local seulement ; nginx fait le reste
    restart: unless-stopped
volumes:
  dbdata:
secrets:
  db_mdp:
    file: ./db_mdp.txt
```
```bash
docker compose up -d ; docker compose ps ; docker compose logs -f api
docker compose down          # arrêter (ajoutez -v pour supprimer AUSSI les volumes ⚠️)
docker compose pull && docker compose up -d     # mettre à jour
```
> Attention : `-p 8000:8000` publie le port sur **toutes** les interfaces et **contourne UFW** (Docker écrit directement ses propres règles de pare-feu). Liez les ports à `127.0.0.1` sauf nécessité.

## 5. Podman : Docker sans démon et sans root

```bash
sudo apt install podman
podman run --rm -it docker.io/library/alpine sh      # même syntaxe que docker
podman ps ; podman images
podman generate systemd --new --name web > ~/.config/systemd/user/web.service   # ancienne méthode ; préférez les fichiers Quadlet (.container)
```

## 6. Introduction à Kubernetes

Kubernetes orchestre des conteneurs sur plusieurs machines : redémarrage automatique, montée en charge, mises à jour progressives.
```bash
sudo snap install microk8s --classic          # ou k3s : curl -sfL https://get.k3s.io | sh -  (lisez le script avant !)
sudo microk8s status --wait-ready
alias kubectl='sudo microk8s kubectl'
kubectl create deployment web --image=nginx:1.27 --replicas=3
kubectl expose deployment web --port=80 --type=NodePort
kubectl get pods,svc -o wide
kubectl scale deployment web --replicas=5
kubectl logs deploy/web ; kubectl describe pod <nom>
kubectl delete deployment web
```
Les objets à connaître : Pod, Deployment, Service, Ingress, ConfigMap, Secret, PersistentVolume, Namespace. On les décrit en YAML et on les applique avec `kubectl apply -f`.

## Exercices A08

1. Créez une VM avec `virt-install`, prenez un instantané, cassez-la, puis restaurez-la.
2. Lancez 3 conteneurs LXD et installez nginx dans chacun avec une boucle bash.
3. Écrivez un Dockerfile pour l'API du module A07, avec un utilisateur non root et une image de moins de 200 Mo.
4. Écrivez un `compose.yaml` avec l'API et PostgreSQL et un volume persistant. Supprimez les conteneurs et vérifiez que les données ont survécu.
5. Montrez qu'un port Docker publié contourne UFW, puis corrigez-le en liant le port à `127.0.0.1`.
6. Refaites l'exercice 4 avec Podman, sans root.
7. Déployez nginx avec 3 réplicas sur microk8s, supprimez un pod et observez sa recréation automatique.
