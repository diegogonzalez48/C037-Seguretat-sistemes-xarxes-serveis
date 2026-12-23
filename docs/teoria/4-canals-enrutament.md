# 4. Seguretat dels canals de comunicació i d'enrutament

!!! abstract "Resultat d'aprenentatge"
    **RA4.** Assegura la fiabilitat dels canals de comunicació i l'enrutament.

    A la pràctica: Guia del laboratori · [A1](../a1-fonaments.md), [A2](../a2-mobils-iot.md), [A4](../a4-commutador-wifi.md) i [A6](../a6-perimetre-vpn.md).

## 4.1 Principis de la seguretat en xarxes

### Objectius

| Propietat | Pregunta | Amenaça |
| --- | --- | --- |
| **Confidencialitat** | Ho pot llegir algú altre? | Escolta |
| **Integritat** | Ho han canviat? | Manipulació |
| **Disponibilitat** | Funciona quan cal? | Denegació de servei |
| **Autenticitat** | És qui diu ser? | Suplantació |
| **Traçabilitat** | Qui ho va fer? | Negació |

### Atacs passius i actius

Un atac **passiu** escolta i no deixa rastre: es **prevé** amb xifratge. Un atac **actiu** modifica, injecta o talla: es pot **detectar**.

### Models

| Model | Idea | Límit |
| --- | --- | --- |
| **Perímetre** | Dins és de confiança, fora no | Qui entra es mou lliurement |
| **Defensa en profunditat** | Diverses capes independents | Més gestió |
| **Confiança zero** (*zero trust*) | No confiar en la posició a la xarxa: verificar cada accés | Cal identitat, inventari i polítiques |

La **confiança zero** (NIST SP 800-207) no és un producte. Es basa a verificar explícitament, donar el mínim accés i assumir que ja hi ha algú dins.

### Segmentació

Dividir la xarxa en zones limita fins on arriba un incident. El **moviment lateral**, passar d'un equip compromès a un altre, és el que converteix un PC infectat en un desastre.

| Zona | Exemple | Pot iniciar connexions cap a |
| --- | --- | --- |
| Usuaris | Ordinadors | Servidors (ports concrets), Internet |
| Servidors | Directori, fitxers | Molt poc |
| DMZ | Web i correu públics | Gairebé res de l'interior |
| Gestió | Equips de xarxa, hipervisors | Tot el que s'administra |
| IoT i convidats | Càmeres, mòbils de visites | Només Internet |

### Els tres plans d'un equip de xarxa

| Pla | Funció | Com es protegeix |
| --- | --- | --- |
| **Gestió** | Administrar-lo (SSH, SNMP) | Xarxa pròpia, SSH, AAA, SNMPv3 |
| **Control** | Decidir el camí (OSPF, STP) | Autenticació de protocols, CoPP |
| **Dades** | Moure el trànsit | ACL, uRPF, seguretat de port |

## 4.2 Seguretat al switch

La capa 2 confia en tothom: ARP, DHCP i STP no autentiquen ningú. Un equip connectat a la presa d'una sala de reunions és **dins**.

| Atac | Què aprofita | Defensa |
| --- | --- | --- |
| **Inundació MAC** | La taula d'adreces és finita; plena, el commutador envia a tots els ports | Seguretat de port |
| **ARP spoofing** | Qualsevol pot dir «la passarel·la soc jo» | DAI |
| **DHCP fals** | Respon el primer que arriba | DHCP snooping |
| **Esgotament de DHCP** | Es demanen totes les adreces | Límit de taxa, seguretat de port |
| **Falsificació d'IP** | L'origen no es comprova | IP Source Guard |
| **Atac a STP** | Qui té la prioritat més baixa és l'arrel | BPDU Guard, Root Guard |
| **VLAN hopping** | Negociació automàtica de troncals o doble etiqueta | Sense DTP; VLAN nativa sense ús |

### Com encaixen les defenses

```text
DHCP snooping ──► taula de vincles (IP, MAC, port, VLAN)
                        │
            ┌───────────┴───────────┐
           DAI               IP Source Guard
     (comprova ARP)          (comprova IP)
```

**DHCP snooping** és la base: divideix els ports en **de confiança** (cap al servidor) i **no de confiança** (usuaris), i apunta qui té cada adreça. Els equips amb IP fixa no surten a la taula i s'hi han d'afegir a mà.

### Seguretat de port

Limita quantes MAC, o quines, pot tenir un port. Davant d'una violació:

| Mode | Descarta | Avisa | Tanca el port |
| --- | --- | --- | --- |
| `protect` | Sí | No | No |
| `restrict` | Sí | Sí | No |
| `shutdown` | Sí | Sí | Sí |

Una MAC es pot copiar: la seguretat de port **no autentica**. Per a això hi ha 802.1X.

### 802.1X

Control d'accés a la xarxa basat en identitat. El port no deixa passar res més que l'autenticació fins que el servidor diu que sí.

| Paper | Qui és |
| --- | --- |
| **Suplicant** | L'equip que es vol connectar |
| **Autenticador** | El commutador o el punt d'accés |
| **Servidor d'autenticació** | RADIUS, que consulta el directori |

| Mètode EAP | Credencial | Seguretat |
| --- | --- | --- |
| **EAP-TLS** | Certificat de client | La més alta; cal PKI |
| **PEAP** | Usuari i contrasenya dins d'un túnel TLS | Bona **si el client valida el certificat del servidor** |
| **MAB** | Adreça MAC | Feble: només per a equips sense 802.1X, en una VLAN limitada |

RADIUS pot retornar també la **VLAN** que toca a cada persona.

### Pla de gestió

SSH en lloc de Telnet, comptes personals (AAA), xarxa de gestió separada, SNMPv3, hora sincronitzada, registres enviats fora i ports no usats tancats.

## 4.3 Seguretat a les xarxes sense fils

L'aire és compartit: qualsevol pot escoltar, i no cal entrar a l'edifici.

| Generació | Xifratge | Estat |
| --- | --- | --- |
| **WEP** | RC4 | Trencat; es recupera la clau en minuts |
| **WPA** | TKIP | Obsolet |
| **WPA2** | AES-CCMP | Acceptable amb una contrasenya llarga |
| **WPA3** | AES, SAE i PMF obligatori | Recomanat |

### Personal i Enterprise

| | Personal | Enterprise |
| --- | --- | --- |
| Credencial | Una clau per a tothom | Una per persona (802.1X) |
| Si algú marxa | Canviar la clau a tot arreu | Donar de baixa el seu compte |
| Infraestructura | Cap | RADIUS i, millor, PKI |

### Què millora WPA3

- **SAE** substitueix la clau precompartida: capturar l'encaixada no permet provar contrasenyes fora de línia.
- **Secret cap endavant**: saber la clau demà no desxifra el que s'ha capturat avui.
- **PMF** (802.11w) protegeix les trames de gestió i evita les desautenticacions falses.
- **OWE** xifra les xarxes obertes sense demanar contrasenya. No autentica el punt d'accés.

El **mode de transició** (WPA2 i WPA3 alhora) manté la compatibilitat, però també les debilitats de WPA2.

### Amenaces

| Amenaça | Defensa |
| --- | --- |
| **Punt d'accés no autoritzat** (*rogue*) connectat a la xarxa | 802.1X al cable, detecció al controlador |
| **Bessó malvat** (*evil twin*) amb el mateix nom | EAP-TLS i validació del certificat |
| **Diccionari** sobre WPA2 | WPA3 o frase llarga i aleatòria |
| **WPS amb PIN** | Desactivar-lo |
| **Convidats a la xarxa interna** | SSID i VLAN separats, amb aïllament de clients |

Amagar el nom de la xarxa o filtrar per MAC **no són mesures de seguretat**: totes dues dades viatgen en clar.

## 4.4 Seguretat del router i de l'enrutament

### Protegir l'encaminador

- **AAA**: autenticació, autorització i registre centralitzats, amb un compte local d'emergència.
- Accés només per SSH, des de la xarxa de gestió.
- **CoPP** (*Control Plane Policing*): limita el trànsit que arriba al processador, perquè una inundació no el deixi sense resposta.
- Serveis innecessaris apagats i sistema actualitzat.

### Protegir els protocols

Si un encaminador accepta rutes de qualsevol, un atacant pot **desviar** el trànsit cap a ell o cap a enlloc.

| Mesura | Efecte |
| --- | --- |
| **Autenticació** d'OSPF amb HMAC-SHA | Només parlen encaminadors amb la clau |
| **Interfícies passives** | No s'envien ni s'accepten veïns a les xarxes d'usuaris |
| **Filtratge de rutes** | Es rebutgen prefixos inesperats |
| **RPKI** (a BGP) | Es comprova que un prefix el pot anunciar qui l'anuncia |

### Filtrar

Les **llistes de control d'accés** s'avaluen de dalt a baix i s'aturen a la primera coincidència. Al final hi ha un **denegar tot** implícit.

| | Estàndard | Ampliada |
| --- | --- | --- |
| Filtra per | Origen | Origen, destinació, protocol i port |
| On es posa | A prop de la destinació | A prop de l'origen |

**uRPF** descarta paquets amb un origen que no podria arribar per aquella interfície: evita que la xarxa enviï trànsit amb adreces falsificades (BCP 38).

### Tallafoc i detecció

| Tipus | Què mira |
| --- | --- |
| Filtre sense estat | Cada paquet per separat |
| **Amb estat** | A quina connexió pertany |
| **Nova generació** (NGFW) | Aplicació, usuari i contingut |

Un **IDS** avisa; un **IPS**, posat en línia, també bloqueja. Poden detectar per **signatures** (coneixen l'atac) o per **anomalies** (coneixen la normalitat). El trànsit xifrat els deixa molt menys informació.

## 4.5 Seguretat dels equips terminals

Amb el teletreball i el xifratge, sovint l'equip final és **l'últim lloc on es pot veure** què passa.

| Mesura | Funció |
| --- | --- |
| Tallafoc local | Bloqueja connexions entre equips: frena el moviment lateral |
| Xifratge de disc | Protegeix les dades d'un equip robat |
| Actualitzacions gestionades | Redueixen l'exposició |
| Usuari sense privilegis | Limita el que pot fer el programari maliciós |
| Control d'aplicacions | Només s'executa el que és a la llista |
| **EDR** | Registra comportament, detecta i permet aïllar l'equip |
| Registre ampliat (Sysmon) | Deixa evidències per investigar |

| | Antivirus clàssic | EDR | XDR |
| --- | --- | --- | --- |
| Mira | Fitxers | Comportament de l'equip | Equip, xarxa, correu i identitat |
| Respon | Elimina el fitxer | Aïlla i investiga | Coordina la resposta |

### Connexió entre extrems: VPN

Una **VPN** crea un canal xifrat i autenticat sobre una xarxa que no controlem.

| | Accés remot | Entre seus |
| --- | --- | --- |
| Uneix | Una persona i la xarxa | Dues xarxes |
| Extrems | Client i passarel·la | Dues passarel·les |

| | **IPsec** (IKEv2) | **WireGuard** | **TLS** (OpenVPN) |
| --- | --- | --- | --- |
| Capa | Xarxa | Xarxa (sobre UDP) | Transport |
| Algorismes | Es negocien | Fixos i moderns | Es negocien |
| Autenticació | Certificats o clau | Claus públiques | Certificats, usuari |
| Punt fort | Estàndard entre fabricants | Senzill i ràpid | Travessa gairebé qualsevol xarxa |
| Punt feble | Complex | Sense gestió d'usuaris pròpia | Més lent |

**IPsec** té dos modes: **transport**, que protegeix la càrrega del paquet, i **túnel**, que l'encapsula sencer. **ESP** xifra i autentica; **AH** només autentica i no funciona amb NAT.

**Túnel dividit** (*split tunnel*): només el trànsit de l'empresa va per la VPN. És més ràpid, però la resta surt sense els controls corporatius.

## 4.6 Denegació de servei: atacs i mitigació

Una **denegació de servei** (DoS) esgota un recurs perquè els usuaris legítims no el puguin fer servir. Si ve de molts orígens, és **distribuïda** (DDoS).

| Tipus | Recurs que esgota | Exemple | Mitigació |
| --- | --- | --- | --- |
| **Volumètric** | Ample de banda | Amplificació DNS o NTP | Proveïdor, xarxa de distribució (CDN) |
| **De protocol** | Taules d'estat | Inundació SYN | SYN cookies, límits |
| **D'aplicació** | CPU, base de dades | Moltes cerques cares | Límit de taxa, memòria cau, WAF |

### Amplificació i reflexió

L'atacant envia peticions petites amb l'**adreça de la víctima** com a origen a servidors oberts, que responen amb missatges molt més grans. La solució de fons és doble: que ningú pugui falsificar l'origen (BCP 38) i que no hi hagi servidors oberts.

### SYN cookies

En una inundació SYN, l'atacant obre connexions i no les acaba, i la taula s'omple. Amb SYN cookies, el servidor **no reserva memòria**: codifica l'estat al número de seqüència i el recupera quan arriba la confirmació.

### Pla de resposta

1. **Abans**: conèixer el trànsit normal, tenir el contacte del proveïdor i un servei de mitigació previst.
2. **Durant**: confirmar que és un atac i no un pic d'èxit; limitar, filtrar i avisar.
3. **Després**: analitzar, documentar i ajustar.

Un atac volumètric que omple la línia **no es pot aturar des del propi tallafoc**: el trànsit ja ha arribat. S'ha de tallar abans, al proveïdor.

Un DDoS també pot ser una **distracció** mentre passa una altra cosa: cal continuar mirant la resta d'alertes.

## 4.7 Riscos en altres xarxes

| Xarxa | Riscos | Mesures |
| --- | --- | --- |
| **2G** | No autentica la xarxa: estacions falses | Desactivar-la al telèfon si es pot |
| **4G / LTE** | Baixada forçada a xarxes antigues, seguiment | VPN, aplicacions amb xifratge propi |
| **5G** | Millor: l'identificador permanent va xifrat. Encara conviu amb 4G | Xarxes autònomes (*standalone*) |
| **SMS** | Intercepció i duplicat de SIM (*SIM swapping*) | No fer-lo servir com a segon factor |
| **NFC** | Lectura a curta distància, retransmissió | Desactivar-lo, límits de pagament |
| **RFID** | Clonació de targetes antigues | Targetes amb criptografia (DESFire) |
| **Bluetooth** | Aparellament feble, seguiment | No visible, actualitzat, apagat si no cal |
| **Zigbee, LoRaWAN** | Claus per defecte o compartides | Claus úniques per dispositiu |
| **Satèl·lit** | Senyal molt extens, xifratge no sempre present | Xifrar d'extrem a extrem |
| **GPS / GNSS** | Interferència i senyal fals | Fonts de temps i posició alternatives |

La conclusió és comuna: **no confiar en la seguretat del transport**. Si les dades importen, han d'anar xifrades i autenticades d'extrem a extrem.

## Complements

### Registres i hora

Sense l'hora sincronitzada (NTP), els registres de dos equips no es poden comparar. Els registres s'han d'enviar a un servidor central: el primer que fa un intrús és esborrar els locals.

### Verificar una defensa

Una regla escrita no és una defensa provada. Cada mesura s'ha de comprovar de tres maneres:

1. El trànsit **legítim** passa.
2. El **prohibit** es bloqueja.
3. L'intent **queda registrat**.

## Preguntes de repàs

??? question "Per què DAI no funciona bé sense DHCP snooping?"
    Perquè compara cada missatge ARP amb la taula de vincles que omple DHCP snooping.

??? question "Un equip amb IP fixa deixa de funcionar en activar DAI. Per què?"
    No té entrada a la taula de vincles. Cal afegir-la a mà o fer una ACL d'ARP.

??? question "Què passa amb PEAP si el client no valida el certificat del servidor?"
    Es pot connectar a un punt d'accés fals i lliurar-li les credencials.

??? question "Per què WPA3-Personal resisteix el diccionari fora de línia?"
    SAE obliga a interactuar amb el punt d'accés per a cada intent; capturar l'encaixada no serveix.

??? question "Tens una línia d'1 Gbit/s i reps un atac de 20 Gbit/s. Quina regla poses al tallafoc?"
    Cap no ho resol: la línia ja és plena. Cal que ho filtri el proveïdor o un servei de mitigació.

??? question "Quina diferència hi ha entre IDS i IPS?"
    L'IDS observa una còpia del trànsit i avisa; l'IPS és en línia i pot bloquejar. Un fals positiu de l'IPS talla el servei.

??? question "Per què AH no funciona a través de NAT?"
    Perquè autentica també les adreces de la capçalera IP, i NAT les canvia.

??? question "Què és el moviment lateral i què el frena?"
    Passar d'un equip compromès a altres. El frenen la segmentació, el tallafoc local i el mínim privilegi.
