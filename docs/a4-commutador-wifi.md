# A4 · Seguretat del commutador, 802.1X i xarxa sense fils

> **RA4.** Assegura la fiabilitat dels canals de comunicació i l'enrutament.

!!! abstract "A4 · Commutador, 802.1X i Wi-Fi (15 h, setmanes 13–17)"
    - **Pt4.1** Pla de gestió del commutador i ports d'accés.
    - **Pt4.2** Seguretat de port, DHCP snooping, DAI, IP Source Guard, BPDU Guard i Root Guard.
    - **Pt4.3** 802.1X amb FreeRADIUS i MAB per a la impressora.
    - **Pt4.4** WPA3-Personal i WPA3-Enterprise; detecció de punts d'accés no autoritzats.
    - **Verificació porpra** amb C038 A4 (setmanes 13–17). **D4** Documentació.

## 1. Amenaces de capa 2 i la seva contramesura

| Atac (C038 A4) | Què fa | Contramesura (C037) |
| --- | --- | --- |
| Inundació MAC | Omple la taula CAM i el commutador inunda el trànsit | Seguretat de port |
| DHCP starvation | Esgota el grup d'adreces amb MAC falses | Seguretat de port, límit de taxa de DHCP snooping |
| Servidor DHCP fals | Dona una passarel·la o un DNS de l'atacant | DHCP snooping |
| ARP spoofing / MITM | Respostes ARP falses per posar-se al mig | Dynamic ARP Inspection (DAI) |
| Falsificació d'IP | Usa una IP que no li toca | IP Source Guard |
| Atacs a STP | Es proclama pont arrel | BPDU Guard, Root Guard |
| VLAN hopping | Negocia un troncal (DTP) o fa doble etiquetatge | Ports d'accés fixos, `nonegotiate`, VLAN nativa no usada |
| Equip no autoritzat | Es connecta a qualsevol presa | 802.1X |

!!! tip "Per què importa el DHCP fals: Arrencada per xarxa segura"
    Un DHCP fals no només canvia la passarel·la: als equips que arrenquen per xarxa els pot donar **el sistema sencer**. Al [lab 2](https://diegogonzalez48.github.io/NetBoot-Segur/labs/lab2-intrus/) es veu què atura Secure Boot i què no, i la [L12](https://diegogonzalez48.github.io/NetBoot-Segur/l12-defensa/) té la llista de mesures. És opcional.

## 2. Pla de gestió i ports

```text
sw1(config)# ip domain-name empresa.lab
sw1(config)# crypto key generate rsa modulus 3072
sw1(config)# ip ssh version 2
sw1(config)# username admin privilege 15 algorithm-type scrypt secret ********
sw1(config)# aaa new-model
sw1(config)# aaa authentication login default local
sw1(config)# login block-for 120 attempts 3 within 60
sw1(config)# line vty 0 15
sw1(config-line)# transport input ssh
sw1(config-line)# access-class GESTIO in
sw1(config)# banner login ^Accés restringit al personal autoritzat^

! Ports d'accés: fixos, sense DTP. Ports no usats: tancats i a una VLAN d'aparcament
sw1(config)# interface range fa0/1 - 20
sw1(config-if-range)# switchport mode access
sw1(config-if-range)# switchport nonegotiate
sw1(config)# interface range fa0/21 - 22
sw1(config-if-range)# switchport access vlan 999
sw1(config-if-range)# shutdown
! Troncal amb VLAN nativa que no fa servir ningú
sw1(config)# interface gi0/1
sw1(config-if)# switchport trunk native vlan 998
sw1(config-if)# switchport nonegotiate
```

## 3. Defenses de capa 2

```text
! Seguretat de port
sw1(config)# interface range fa0/1 - 20
sw1(config-if-range)# switchport port-security
sw1(config-if-range)# switchport port-security maximum 2
sw1(config-if-range)# switchport port-security mac-address sticky
sw1(config-if-range)# switchport port-security violation restrict
sw1(config-if-range)# spanning-tree portfast
sw1(config-if-range)# spanning-tree bpduguard enable

! DHCP snooping: només el port del servidor i el troncal són de confiança
sw1(config)# ip dhcp snooping
sw1(config)# ip dhcp snooping vlan 20
sw1(config)# no ip dhcp snooping information option
sw1(config)# interface gi0/1
sw1(config-if)# ip dhcp snooping trust
sw1(config)# interface range fa0/1 - 20
sw1(config-if-range)# ip dhcp snooping limit rate 10

! DAI i IP Source Guard fan servir la taula de vincles de DHCP snooping
sw1(config)# ip arp inspection vlan 20
sw1(config)# interface gi0/1
sw1(config-if)# ip arp inspection trust
sw1(config)# interface range fa0/1 - 20
sw1(config-if-range)# ip verify source

! Root Guard als ports cap a commutadors que no han de ser mai arrel
sw1(config)# interface gi0/2
sw1(config-if)# spanning-tree guard root
```

```text
sw1# show port-security
sw1# show ip dhcp snooping binding
sw1# show ip arp inspection statistics
sw1# show ip verify source
sw1# show errdisable recovery
```

Els equips amb IP fixa (servidors, impressora) no tenen vincle de DHCP: cal una ACL ARP o una entrada estàtica
(`ip source binding`) perquè DAI i IP Source Guard no els bloquegin.

## 4. 802.1X amb FreeRADIUS

[![L'equip parla amb el commutador, aquest amb FreeRADIUS, i el port s'obre quan RADIUS accepta](assets/images/8021x.svg){ width="800" loading=lazy }](assets/images/8021x.svg)

```text
! sw1
sw1(config)# radius server RADIUS1
sw1(config-radius-server)# address ipv4 10.10.10.20 auth-port 1812 acct-port 1813
sw1(config-radius-server)# key ********
sw1(config)# aaa authentication dot1x default group radius
sw1(config)# aaa authorization network default group radius
sw1(config)# dot1x system-auth-control
sw1(config)# interface fa0/5
sw1(config-if)# authentication port-control auto
sw1(config-if)# dot1x pae authenticator
! Impressora sense suplicant: MAB (MAC Authentication Bypass)
sw1(config)# interface fa0/18
sw1(config-if)# mab
sw1(config-if)# authentication port-control auto
```

```text
# FreeRADIUS 3.2: /etc/raddb/clients.conf
client sw1 {
    ipaddr = 10.10.10.2
    secret = ********
}
# mods-enabled/eap: certificat del servidor emès per la CA interna (A1)
# EAP-TLS (certificat de client) o PEAP-MSCHAPv2 contra l'AD (mods-enabled/mschap + ntlm_auth)
```

Prova primer amb `radtest` i `radiusd -X` (mode de depuració), i després amb un PC real. Un equip sense
credencials ha de quedar sense accés (o a una VLAN d'invitats).

## 5. Seguretat de les xarxes sense fils

| Mode | Autenticació | Punt fort | Punt feble |
| --- | --- | --- | --- |
| WPA2-Personal | PSK | Compatible | Atac de diccionari fora de línia sobre l'encaixada |
| WPA3-Personal | SAE | Resisteix el diccionari fora de línia, *forward secrecy* | Equips antics no compatibles |
| WPA3-Enterprise | 802.1X (EAP-TLS, PEAP) | Credencials per usuari, revocació | Cal RADIUS i PKI |

**PMF (802.11w)**, obligatori a WPA3, protegeix les trames de gestió i evita la desautenticació forçada.

```bash
# OpenWrt (cal el paquet wpad complet per a 802.1X)
uci set wireless.default_radio0.encryption='sae'            # WPA3-Personal
uci set wireless.default_radio0.ieee80211w='2'               # PMF obligatori
# WPA3-Enterprise:
uci set wireless.default_radio0.encryption='wpa3'
uci set wireless.default_radio0.auth_server='10.10.10.20'
uci set wireless.default_radio0.auth_secret='********'
uci commit wireless && wifi reload
```

Al **WLC/Mobility Express**: WLAN amb seguretat de capa 2 WPA3 (SAE o 802.1X), PMF *Required*, servidor RADIUS i
**detecció de punts d'accés no autoritzats** (*Rogue AP*) amb classificació i alertes al syslog.

## 6. Verificació porpra

| Atac de C038 | Defensa | Aturat? | Evidència |
| --- | --- | --- | --- |
| DHCP fals | DHCP snooping | Sí/No | `%DHCP_SNOOPING-5-DHCP_SNOOPING_UNTRUSTED_PORT` |
| ARP spoofing | DAI | Sí/No | `%SW_DAI-4-DHCP_SNOOPING_DENY` |
| Inundació MAC | Seguretat de port | Sí/No | `%PORT_SECURITY-2-PSECURE_VIOLATION` |
| Diccionari WPA2 | WPA3-SAE | Sí/No | Sense encaixada aprofitable |

Omple la taula amb el grup de C038 i adjunta els missatges reals del syslog o de Zabbix.

## Autoavaluació

??? question "Per què DAI necessita DHCP snooping?"
    Perquè valida cada resposta ARP contra la taula de vincles IP–MAC–port que construeix DHCP snooping.

??? question "Quina diferència hi ha entre BPDU Guard i Root Guard?"
    BPDU Guard tanca un port d'accés si hi rep qualsevol BPDU; Root Guard deixa passar BPDU però bloqueja el port si un equip hi intenta ser arrel.

??? question "Per què WPA3-Enterprise millora WPA2-PSK en una empresa?"
    Cada persona té les seves credencials (o el seu certificat), es poden revocar individualment i no hi ha una clau compartida que es pugui filtrar.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 4a Coneix les principals amenaces de seguretat en xarxes. | 1 |
| 4b* Assegura l'accés i funcionament de la xarxa local de forma cablejada. | 2, 3, 4 |
| 4c* Assegura l'accés i funcionament de la xarxa local de forma sense fils. | 5 |
| 4h* Interpreta documentació professional en llengua anglesa. | Guies de Cisco, FreeRADIUS i OpenWrt |
