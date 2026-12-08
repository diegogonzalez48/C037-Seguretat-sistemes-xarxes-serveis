# A6 · Encaminament, perímetre, VPN i denegació de servei

> **RA4.** Assegura la fiabilitat dels canals de comunicació i l'enrutament.

!!! abstract "A6 · Encaminament, perímetre i VPN (12 h, setmanes 24–27)"
    - **Pt6.1** Encaminador: AAA i SSH, CoPP, autenticació d'OSPF, ACL ampliades i uRPF.
    - **Pt6.2** OPNsense 26.7 amb Suricata 8 en mode IPS; Sysmon als equips terminals.
    - **Pt6.3** VPN: WireGuard d'accés remot i IPsec entre seus.
    - **Denegació de servei**: atacs i mitigació.
    - **D6** Documentació amb la verificació porpra de C038 A6.

## 1. Els tres plans d'un equip de xarxa

| Pla | Què hi ha | Amenaça | Protecció |
| --- | --- | --- | --- |
| Gestió | SSH, SNMP, syslog, NTP | Accés no autoritzat a l'equip | AAA, SSH, ACL de gestió, SNMPv3 |
| Control | OSPF, ARP, ICMP | Rutes injectades, saturació de la CPU | Autenticació d'OSPF, interfícies passives, CoPP |
| Dades | Trànsit dels usuaris | Origen falsificat, trànsit no permès | ACL, uRPF, tallafoc |

## 2. Assegurar l'encaminador i l'OSPF

```text
r1(config)# key chain OSPF-KEYS
r1(config-keychain)# key 1
r1(config-keychain-key)# key-string ********
r1(config-keychain-key)# cryptographic-algorithm hmac-sha-256
r1(config)# interface gi0/0
r1(config-if)# ip ospf authentication key-chain OSPF-KEYS
r1(config)# router ospf 1
r1(config-router)# passive-interface default
r1(config-router)# no passive-interface gi0/0          # només cap als altres encaminadors

! uRPF: descarta paquets amb una adreça d'origen que no arribaria per aquella interfície
r1(config)# interface gi0/1
r1(config-if)# ip verify unicast source reachable-via rx

! ACL ampliada a prop de l'origen: usuaris → només web i DNS cap a la DMZ
r1(config)# ip access-list extended USUARIS-DMZ
r1(config-ext-nacl)# permit tcp 10.10.20.0 0.0.0.255 host 10.10.30.10 eq 443
r1(config-ext-nacl)# permit udp 10.10.20.0 0.0.0.255 host 10.10.10.11 eq 53
r1(config-ext-nacl)# deny ip 10.10.20.0 0.0.0.255 10.10.30.0 0.0.0.255 log
r1(config-ext-nacl)# permit ip any any
```

L'autenticació d'OSPF amb *key chain* i HMAC-SHA depèn de la versió d'IOS: comprova-la a la guia del teu equip
(alternativa: `ip ospf message-digest-key 1 md5`). Al MikroTik, l'equivalent és l'autenticació a
`/routing ospf interface-template`. Abans d'aplicar ACL o AAA en remot: `reload in 10`.

**CoPP** (Control Plane Policing) limita el trànsit dirigit a la CPU de l'encaminador (SSH, SNMP, ICMP) amb una
política de QoS aplicada a `control-plane`.

## 3. Perímetre: OPNsense amb Suricata

- **Zones**: WAN, DMZ (serveis publicats), LAN; regles amb **denegació per defecte** i només el que cal.
- **Suricata 8** en mode IPS (*inline*, netmap) amb les regles ET Open; revisa les alertes abans de passar regles a bloqueig.
- Registres de l'OPNsense i de Suricata cap al syslog (Zabbix/Splunk).

Una regla pròpia de prova, per veure que el motor funciona:

```text
alert icmp any any -> $HOME_NET any (msg:"C037 prova ICMP cap a la xarxa interna"; sid:1000001; rev:1;)
```

## 4. Equips terminals

- Tallafoc local actiu (A1) i només els ports que cal.
- **Sysmon** als servidors Windows amb una configuració de referència (creació de processos, connexions de xarxa,
  càrrega de controladors) i reenviament dels esdeveniments.
- **EDR**: detecta comportaments (no només signatures) i pot aïllar l'equip; Microsoft Defender en fa la funció bàsica.

## 5. VPN: connexió segura entre extrems

| | WireGuard | IPsec (IKEv2) |
| --- | --- | --- |
| Configuració | Molt curta, claus públiques | Més complexa (fases, propostes) |
| Criptografia | Fixa i moderna (ChaCha20, Curve25519) | Negociable (AES-GCM, ECDH) |
| Ús típic | Accés remot, OpenWrt, OPNsense | Entre seus, interoperabilitat amb equips Cisco |
| Autenticació | Clau per parell | Certificats (CA interna) o PSK |

```ini
# /etc/wireguard/wg0.conf (client d'accés remot)
[Interface]
PrivateKey = <clau privada del client>
Address = 10.99.0.2/32
DNS = 10.10.10.11

[Peer]
PublicKey = <clau pública del servidor>
Endpoint = vpn.empresa.lab:51820
AllowedIPs = 10.10.0.0/16
PersistentKeepalive = 25
```

```text
# strongSwan (swanctl.conf), túnel entre seus amb certificats
connections {
  seu-b {
    remote_addrs = 203.0.113.20
    local  { auth = pubkey  certs = seuA.crt }
    remote { auth = pubkey  id = seuB.empresa.lab }
    children { lan { local_ts = 10.10.0.0/16  remote_ts = 10.20.0.0/16  esp_proposals = aes256gcm16-x25519 } }
    proposals = aes256-sha256-x25519
  }
}
```

Comprova el túnel amb `wg show`, `swanctl --list-sas` i una captura que només mostri ESP o UDP 51820.

## 6. Denegació de servei

| Tipus | Exemple | Mitigació |
| --- | --- | --- |
| Volumètric | Inundació UDP, amplificació DNS o NTP | Servei de mitigació del proveïdor, resolutors tancats (A3) |
| Protocol | Inundació SYN | SYN cookies, límits de connexions al tallafoc |
| Aplicació | Moltes peticions HTTP costoses | Límits de taxa, WAF (A5), memòria cau |

```bash
sysctl net.ipv4.tcp_syncookies          # 1 = actives
```

La demostració es fa només a la VLAN aïllada i contra un equip de prova. A l'empresa, la mitigació de volum la
fa el proveïdor: la teva feina és detectar, limitar i tenir el contacte i el procediment preparats.

## 7. Verificació porpra amb C038 A6

| Acció de C038 | Detectat per | Alerta / esdeveniment |
| --- | --- | --- |
| Escaneig de ports | Suricata | ET SCAN … |
| Explotació d'un servei | Suricata, registre del servei | Signatura de l'exploit |
| Execució d'ordres a Windows | Sysmon | Event ID 1 (creació de procés) |
| Connexió sortint inesperada | Sysmon, OPNsense | Event ID 3, registre del tallafoc |

Les alertes són evidències per a l'anàlisi forense de C038 A7: conserva-les.

## Autoavaluació

??? question "Què evita l'autenticació d'OSPF?"
    Que un equip no autoritzat estableixi adjacència i injecti rutes falses.

??? question "Per què uRPF ajuda contra la denegació de servei?"
    Descarta paquets amb adreça d'origen falsificada, que són la base dels atacs per reflexió i amplificació.

??? question "Quan triaries IPsec en lloc de WireGuard?"
    Quan l'altre extrem és un equip (per exemple un Cisco) que no suporta WireGuard, o quan cal autenticació amb la PKI corporativa.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 4d* Assegura l'enrutament d'una xarxa. | 1, 2, 3 |
| 4e* Assegura una connexió entre extrems. | 4, 5 |
| 4f Coneix els atacs de denegació de servei i com mitigar-los. | 6 |
| 4h* Interpreta documentació professional en llengua anglesa. | Guies de Cisco, OPNsense i Suricata |
