# A06 — Réseau avancé et services réseau

## 1. Adressage IP et sous-réseaux (à savoir calculer de tête)

- Une adresse IPv4 fait 32 bits. Avec `192.168.10.37/26`, les 26 premiers bits désignent le réseau et les 6 restants les machines.
- Nombre de machines possibles = 2^(32 − préfixe) − 2 (on retire l'adresse du réseau et celle de diffusion).

| Préfixe | Masque | Adresses | Machines |
|---------|--------|----------|----------|
| /8 | 255.0.0.0 | 16 777 216 | 16 777 214 |
| /16 | 255.255.0.0 | 65 536 | 65 534 |
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /30 | 255.255.255.252 | 4 | 2 |

Exemple : `192.168.10.37/26` → réseau `192.168.10.0`, diffusion `192.168.10.63`, machines de `.1` à `.62`.
```bash
sudo apt install ipcalc && ipcalc 192.168.10.37/26
```
- **Plages privées** (RFC 1918) : `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. Ces adresses sortent sur Internet par **NAT**.
- **IPv6** : `2001:db8::1/64` ; `fe80::/10` pour les adresses de lien local ; `::1` pour la boucle locale.
- **ARP** fait correspondre une adresse IP à une adresse MAC sur le réseau local : `ip neigh`.

## 2. La commande ip en profondeur

```bash
ip -br a ; ip -br link                     # vue compacte
sudo ip addr add 192.168.50.10/24 dev eth1 # ajouter une IP (temporaire)
sudo ip link set eth1 up
sudo ip route add 10.20.0.0/16 via 192.168.50.1
ip route get 8.8.8.8                       # quelle route sera utilisée ?
ip -s link                                 # statistiques, erreurs
sudo ip link add br0 type bridge           # pont (pour des VM, par exemple)
sudo ip link add link eth0 name eth0.10 type vlan id 10   # VLAN
```

### Laboratoire : deux « machines » avec des namespaces réseau
```bash
sudo ip netns add rouge
sudo ip link add veth0 type veth peer name veth1
sudo ip link set veth1 netns rouge
sudo ip addr add 10.10.0.1/24 dev veth0 && sudo ip link set veth0 up
sudo ip netns exec rouge ip addr add 10.10.0.2/24 dev veth1
sudo ip netns exec rouge ip link set veth1 up
sudo ip netns exec rouge ip link set lo up
ping -c2 10.10.0.2
sudo ip netns exec rouge ss -tulpn          # le namespace a sa propre pile réseau
sudo ip netns del rouge
```

## 3. Configuration permanente

- **Serveur** : Netplan (voir le module 04). `sudo netplan try` revient en arrière automatiquement en cas d'erreur.
- **Bureau** : NetworkManager.
```bash
nmcli device ; nmcli connection show
nmcli device wifi list ; nmcli device wifi connect "SSID" password "motdepasse"
sudo nmcli connection modify "Wired connection 1" ipv4.method manual \
     ipv4.addresses 192.168.1.50/24 ipv4.gateway 192.168.1.1 ipv4.dns "1.1.1.1 9.9.9.9"
sudo nmcli connection up "Wired connection 1"
nmtui        # interface texte
```

## 4. DNS en profondeur

Chaîne de résolution : l'application → `/etc/nsswitch.conf` (ligne `hosts:`) → `/etc/hosts` → systemd-resolved (127.0.0.53) → serveurs DNS → racine → TLD → serveur faisant autorité.

```bash
dig exemple.org A +short ; dig exemple.org AAAA ; dig exemple.org MX ; dig exemple.org TXT
dig +trace exemple.org          # suivre toute la chaîne depuis la racine
dig @9.9.9.9 exemple.org        # interroger un serveur précis
dig -x 8.8.8.8                  # résolution inverse
resolvectl query exemple.org ; resolvectl flush-caches
getent hosts exemple.org        # résolution comme le fait le système
```
Types d'enregistrements : A, AAAA, CNAME, MX, TXT (SPF, DKIM), NS, SOA, PTR, SRV, CAA.

### Votre propre DNS et DHCP pour le laboratoire : dnsmasq
```bash
sudo apt install dnsmasq
sudo tee /etc/dnsmasq.d/labo.conf <<'EOF'
interface=eth1
domain=labo.lan
dhcp-range=192.168.50.100,192.168.50.200,12h
dhcp-option=option:router,192.168.50.1
dhcp-host=52:54:00:aa:bb:cc,serveur1,192.168.50.10
address=/wiki.labo.lan/192.168.50.10
EOF
sudo systemctl restart dnsmasq
```
> dnsmasq peut entrer en conflit avec systemd-resolved sur le port 53 : utilisez `bind-interfaces` et une interface dédiée.

## 5. L'heure : NTP avec chrony

```bash
timedatectl
sudo apt install chrony && chronyc tracking && chronyc sources -v
```
Une horloge fausse casse les certificats TLS, Kerberos, les journaux et les sauvegardes.

## 6. Partager des fichiers

### NFS (entre machines Linux)
```bash
# Serveur
sudo apt install nfs-kernel-server
sudo mkdir -p /srv/partage && sudo chown nobody:nogroup /srv/partage
echo '/srv/partage 192.168.50.0/24(rw,sync,no_subtree_check)' | sudo tee -a /etc/exports
sudo exportfs -ra && sudo exportfs -v
# Client
sudo apt install nfs-common
sudo mount -t nfs 192.168.50.10:/srv/partage /mnt
```

### Samba (avec Windows et Mac)
```bash
sudo apt install samba
sudo tee -a /etc/samba/smb.conf <<'EOF'
[equipe]
   path = /srv/equipe
   valid users = @equipe
   read only = no
   create mask = 0660
   directory mask = 2770
EOF
sudo smbpasswd -a alice && sudo systemctl restart smbd
testparm                                      # vérifier la configuration
smbclient -L //localhost -U alice
```
Sous Windows, tapez `\\IP\equipe` dans l'explorateur.

### Monter un dossier distant par SSH : sshfs
```bash
sudo apt install sshfs && mkdir ~/distant && sshfs serveur:/home/akona ~/distant
fusermount -u ~/distant
```

## 7. Pare-feu nftables en profondeur, et routeur NAT

`/etc/nftables.conf` pour une machine qui sert de **routeur** entre un réseau local (`eth1`) et Internet (`eth0`) :
```
#!/usr/sbin/nft -f
flush ruleset
table inet filtre {
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    ct state invalid drop
    iif lo accept
    ip protocol icmp accept
    meta l4proto ipv6-icmp accept
    iifname "eth1" tcp dport { 22, 53 } accept
    iifname "eth1" udp dport { 53, 67 } accept
  }
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related accept
    iifname "eth1" oifname "eth0" accept
  }
}
table ip nat {
  chain postrouting {
    type nat hook postrouting priority 100;
    oifname "eth0" masquerade
  }
}
```
```bash
echo 'net.ipv4.ip_forward=1' | sudo tee /etc/sysctl.d/99-routeur.conf && sudo sysctl --system
sudo nft -c -f /etc/nftables.conf            # vérifier la syntaxe
sudo systemctl enable --now nftables
sudo nft list ruleset
```
Pour rediriger un port (DNAT), ajoutez dans `table ip nat` :
`chain prerouting { type nat hook prerouting priority -100; iifname "eth0" tcp dport 8080 dnat to 192.168.50.10:80 }`

## 8. VPN WireGuard

```bash
sudo apt install wireguard
wg genkey | tee serveur.key | wg pubkey > serveur.pub
wg genkey | tee client.key  | wg pubkey > client.pub
```
`/etc/wireguard/wg0.conf` sur le **serveur** :
```ini
[Interface]
Address = 10.8.0.1/24
ListenPort = 51820
PrivateKey = <contenu de serveur.key>

[Peer]
PublicKey = <contenu de client.pub>
AllowedIPs = 10.8.0.2/32
```
Sur le **client** :
```ini
[Interface]
Address = 10.8.0.2/24
PrivateKey = <contenu de client.key>

[Peer]
PublicKey = <contenu de serveur.pub>
Endpoint = ip.publique.serveur:51820
AllowedIPs = 10.8.0.0/24          # 0.0.0.0/0 pour faire passer TOUT le trafic par le VPN
PersistentKeepalive = 25
```
```bash
sudo chmod 600 /etc/wireguard/wg0.conf
sudo ufw allow 51820/udp
sudo systemctl enable --now wg-quick@wg0
sudo wg show
```
Une fois le VPN en place, n'ouvrez SSH **qu'à travers le VPN** : `sudo ufw allow in on wg0 to any port 22`.

## 9. Diagnostiquer le réseau

```bash
mtr -rwc 50 ubuntu.com               # traceroute + ping : où se perdent les paquets
sudo tcpdump -i eth0 -nn 'tcp port 443 and host 1.2.3.4' -c 20
sudo tcpdump -i any -w capture.pcap  # puis ouvrir le fichier dans Wireshark
nmap -sn 192.168.1.0/24              # machines actives sur VOTRE réseau
nmap -sV -p 1-1000 192.168.1.10      # services d'une de VOS machines
iperf3 -s   /   iperf3 -c serveur    # mesurer le débit entre deux machines
curl -v https://site ; curl -w '%{time_total}\n' -o /dev/null -s https://site
openssl s_client -connect site:443 -servername site </dev/null | openssl x509 -noout -dates -subject
ss -s ; ss -tanp state time-wait | wc -l
```

## 10. SSH avancé

```bash
ssh -J bastion serveur_interne              # rebond (ProxyJump)
ssh -L 5432:localhost:5432 serveur          # accès local à la base de données distante
ssh -fN -D 1080 serveur                     # proxy SOCKS en arrière-plan
ssh-keygen -lf ~/.ssh/id_ed25519.pub        # empreinte d'une clé
ssh-keygen -R serveur                       # oublier une ancienne clé d'hôte
```
Multiplexage dans `~/.ssh/config` (les connexions suivantes sont instantanées) :
```
Host *
    ControlMaster auto
    ControlPath ~/.ssh/cm-%r@%h:%p
    ControlPersist 10m
```

## Exercices A06

1. Calculez à la main le réseau, la diffusion et le nombre de machines pour `10.4.17.200/21`, puis vérifiez avec ipcalc.
2. Reproduisez le laboratoire des namespaces avec **deux** namespaces reliés par un pont `br0`.
3. Avec deux VM : transformez lab1 en routeur NAT et serveur DHCP/DNS (dnsmasq) pour lab2.
4. Partagez un dossier par NFS et par Samba, puis montez-les depuis l'autre VM, de façon permanente dans fstab.
5. Montez un tunnel WireGuard entre les deux VM et n'autorisez SSH que par `wg0`.
6. Capturez avec tcpdump une requête DNS et une connexion HTTP, puis analysez-les dans Wireshark.
7. Faites un `dig +trace` sur un domaine et expliquez chaque étape.
