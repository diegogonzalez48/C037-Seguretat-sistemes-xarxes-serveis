# A8 · Seguretat de la VoIP i pla de bastionatge de l'organització

> **RA2.** Assegura els serveis de xarxa per garantir el funcionament segur.

!!! abstract "A8 · VoIP i pla de bastionatge (9 h, setmanes 31–33)"
    - **Pt8.1** Asterisk amb SIP sobre TLS, SRTP, credencials, ACL, fail2ban i VLAN de veu.
    - **Pt8.2** Pla de bastionatge de l'organització simulada, presentat a 0379.
    - **D8** Documentació. **Q3 i PP3** tanquen el 3r trimestre.

## 1. Amenaces a la VoIP

| Amenaça | Què passa | Contramesura |
| --- | --- | --- |
| Enumeració d'extensions | Es descobreixen les extensions vàlides | Respostes uniformes, `alwaysauthreject` (per defecte a PJSIP) |
| Força bruta de contrasenyes SIP | S'endevina la contrasenya d'una extensió | Contrasenyes llargues, fail2ban, ACL d'origen |
| Frau de trucades (*toll fraud*) | Trucades internacionals pagades per l'organització | Context de sortida limitat, horaris, límits |
| Escoltes | L'àudio RTP viatja en clar | SRTP |
| Manipulació de la senyalització | Es redirigeixen o tallen trucades | SIP sobre TLS |
| Denegació de servei | Inundació de peticions SIP | Límits al tallafoc, VLAN de veu separada |

## 2. Asterisk amb PJSIP

```ini
; /etc/asterisk/pjsip.conf
[transport-tls]
type = transport
protocol = tls
bind = 0.0.0.0:5061
cert_file = /etc/asterisk/keys/pbx.crt
priv_key_file = /etc/asterisk/keys/pbx.key
method = tlsv1_2

[acl-veu]                                  ; s'aplica a totes les peticions SIP
type = acl
deny = 0.0.0.0/0.0.0.0
permit = 10.10.50.0/255.255.255.0          ; només la VLAN de veu

[1001]
type = endpoint
transport = transport-tls
media_encryption = sdes                     ; SRTP
context = interns                           ; sense sortida internacional
disallow = all
allow = alaw
auth = 1001-auth
aors = 1001

[1001-auth]
type = auth
auth_type = userpass
username = 1001
password = <contrasenya llarga i única>

[1001]                                     ; on es registra el telèfon
type = aor
max_contacts = 1
```

```ini
# /etc/fail2ban/jail.d/asterisk.local
[asterisk]
enabled  = true
backend  = auto
logpath  = /var/log/asterisk/security
maxretry = 5
bantime  = 1h
```

Activa el registre de seguretat d'Asterisk (`logger.conf`, canal `security`) perquè fail2ban el pugui llegir.

## 3. VLAN de veu

```text
sw1(config)# interface fa0/10
sw1(config-if)# switchport mode access
sw1(config-if)# switchport access vlan 20
sw1(config-if)# switchport voice vlan 50
sw1(config-if)# mls qos trust cos
```

La VLAN de veu separa els telèfons de les dades (menys exposició i millor QoS). Les defenses de l'A4 també
s'apliquen a la VLAN 50 (DHCP snooping, DAI).

## 4. Comprovació

- Trucada entre dues extensions: a la captura de Wireshark la senyalització és TLS (5061) i l'àudio és SRTP, no es pot reproduir.
- Cinc intents fallits des d'un equip de prova: `fail2ban-client status asterisk` mostra l'adreça bloquejada.
- Una extensió del context `interns` no pot marcar números externs.

## 5. El pla de bastionatge de l'organització

El pla consolida els registres D1–D7 en un document únic per a la «direcció» (professorat de 0379):

| Apartat | Contingut |
| --- | --- |
| Resum executiu | Estat de seguretat en una pàgina: què s'ha fet, risc residual, prioritats |
| Inventari | Equips, sistemes, serveis i versions; data de fi de suport de cadascun |
| Mesures aplicades | Per àmbit (sistemes, serveis, xarxa, web, mòbils/IoT), amb la comprovació |
| Verificació | Resultats de les proves porpra amb C038 i puntuacions de Lynis i OpenSCAP inicial i final |
| Calendari | Actualitzacions, renovació de certificats, revisió de comptes i de regles |
| Risc residual | El que no s'ha pogut resoldre, per què i quina mesura compensatòria hi ha |

Defensa en 10 minuts per equip: ha de quedar clar què protegeix cada mesura i com se sap que funciona.

## Autoavaluació

??? question "Per què SIP sobre TLS no és suficient per protegir una conversa?"
    TLS xifra la senyalització, però l'àudio va per RTP; cal SRTP perquè el contingut de la trucada no es pugui escoltar.

??? question "Com redueix el frau de trucades un context de marcatge limitat?"
    Encara que es comprometi una extensió, només pot trucar als destins permesos en el seu context.

??? question "Per què el pla de bastionatge inclou un calendari i no només les mesures aplicades?"
    Perquè la seguretat es degrada amb el temps: sense actualitzacions, renovacions i revisions periòdiques, les mesures deixen de ser efectives.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 2a* Coneix la necessitat d'assegurar i actualitzar els serveis. | 5 |
| 2f* Assegura el servei de VoIP (SIP sobre TLS, SRTP, credencials, fail2ban i VLAN de veu). | 1, 2, 3, 4 |
| 2g Documenta les configuracions i actualitzacions realitzades. | 5 |
