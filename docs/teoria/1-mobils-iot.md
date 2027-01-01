# 1. Implementació de funcionament segur per dispositius mòbils i IoT

!!! abstract "Resultat d'aprenentatge"
    **RA1.** Defineix i implementa un funcionament segur per dispositius mòbils i IoT.

    A la pràctica: [Guia del laboratori · A2](../a2-mobils-iot.md).

## 1.1 Arquitectura dels dispositius mòbils

Un telèfon és un ordinador complet integrat en un sol xip, amb dues diferències importants: porta **un segon ordinador** per a la ràdio i **maquinari dedicat a guardar secrets**.

| Component | Què fa | Per què importa a la seguretat |
| --- | --- | --- |
| **SoC** (*System on a Chip*) | CPU, GPU, memòria cau i controladors en un xip | Una fallada al SoC no sempre es pot corregir amb programari |
| **Processador de banda base** | Gestiona 4G i 5G amb el seu propi sistema operatiu | Processa dades de la xarxa abans que Android o iOS les vegin |
| **TEE** (*Trusted Execution Environment*) | Zona aïllada dins del processador principal | Comprova el PIN i la biometria fora de l'abast del sistema |
| **Element segur** | Xip independent, resistent a la manipulació | Desa claus, targetes de pagament i credencials |
| **Sensors i ràdios** | Càmera, micròfon, GPS, Wi-Fi, Bluetooth, NFC | Cada un és una via d'entrada o una font de dades personals |

### La cadena d'arrencada verificada

Cada etapa comprova la **signatura** de la següent abans d'executar-la. La primera clau és gravada al maquinari i no es pot canviar: és l'**arrel de confiança**.

```text
ROM d'arrencada ──► carregador ──► nucli ──► sistema ──► aplicacions
 (immutable)        signat         signat    verificat    signades
```

Si una etapa no és autèntica, el dispositiu no arrenca o avisa. Desbloquejar el carregador trenca la cadena, i per això els telèfons **esborren les dades** quan es fa.

### Per què les claus no surten del xip

El xifratge de les dades fa servir una clau que es deriva del PIN **i** d'un secret del maquinari. Copiar la memòria i provar PIN en un altre ordinador no serveix: les proves s'han de fer al mateix telèfon, que les limita i les alenteix.

## 1.2 Sistemes operatius mòbils: instal·lació i configuració

| | Android | iOS |
| --- | --- | --- |
| Base | Nucli Linux, projecte obert (AOSP) | Nucli XNU, tancat |
| Fabricants | Molts, amb capes pròpies | Només Apple |
| Aplicacions | Google Play, altres botigues i instal·lació directa | App Store; a la UE, també botigues alternatives |
| Aïllament | Un usuari de Linux per aplicació, SELinux i seccomp | *Sandbox* i signatura de codi obligatòria |
| Actualitzacions | Depenen del fabricant del telèfon | Arriben alhora a tots els models admesos |

### El model de seguretat

- **Aïllament** (*sandbox*): cada aplicació té el seu espai i no pot llegir el de les altres.
- **Permisos**: els perillosos (càmera, ubicació, contactes) es demanen quan calen i es poden retirar.
- **Signatura**: una actualització només s'instal·la si la signa el mateix autor.
- **Separació de dades**: el perfil de treball té aplicacions i dades aïllades de les personals.

### Rootejar i fer *jailbreak*

Donen control total a l'usuari, i també a qualsevol aplicació que l'enganyi. Trenquen l'aïllament i l'arrencada verificada. En una organització, un dispositiu així **no compleix** i no ha de tenir accés a les dades.

### Cicle de vida

Un mòbil segur és un mòbil que **encara rep pedaços**. Abans de comprar-lo s'ha de mirar:

1. La data de fi de les actualitzacions de seguretat.
2. La freqüència: mensual, trimestral o cap compromís.
3. Si es pot gestionar de manera centralitzada.

### Instal·lació i configuració inicial

La posada en marxa d'un dispositiu d'empresa no la fa l'usuari pas a pas: s'**inscriu** a la gestió centralitzada durant la primera arrencada (codi QR, NFC o registre previ del número de sèrie) i rep la configuració. Les fases són inscripció, política, aplicacions i comprovació de compliment.

## 1.3 Assegurament dels serveis als dispositius mòbils

### Amenaces

| Amenaça | Exemple |
| --- | --- |
| Pèrdua o robatori | Telèfon sense bloqueig oblidat en un taxi |
| Aplicació maliciosa | Còpia d'una app de banca fora de la botiga |
| Pesca (*phishing*) | SMS amb un enllaç a una web falsa (*smishing*) |
| Xarxa hostil | Wi-Fi oberta que redirigeix el trànsit |
| Programari sense suport | Telèfon que fa tres anys que no rep pedaços |
| Fuita de dades | Document de l'empresa copiat a un núvol personal |

### Mesures al dispositiu

| Mesura | Configuració recomanada |
| --- | --- |
| **Bloqueig** | PIN de sis xifres o més, o contrasenya; bloqueig automàtic curt |
| **Biometria** | Com a comoditat, amb el PIN al darrere |
| **Xifratge** | Actiu per defecte als sistemes actuals; depèn que hi hagi bloqueig |
| **Actualitzacions** | Automàtiques, amb un termini màxim |
| **Origen de les aplicacions** | Només botigues autoritzades; anàlisi activada |
| **Permisos** | Revisió periòdica; ubicació «només mentre es fa servir» |
| **Connexions** | Bluetooth i NFC apagats si no calen; oblidar les Wi-Fi obertes |
| **Depuració USB** | Desactivada |
| **Localització i esborrat remots** | Activats i provats |

### Gestió centralitzada

| Sigla | Què gestiona |
| --- | --- |
| **MDM** | El dispositiu sencer: polítiques, inventari, esborrat |
| **MAM** | Només les aplicacions i les seves dades |
| **UEM** | Mòbils, portàtils i altres equips amb una sola eina |

I segons de qui és l'aparell:

| Model | Propietat | Què pot controlar l'empresa |
| --- | --- | --- |
| **BYOD** | De la persona | Només el perfil de treball |
| **COPE** | De l'empresa, amb ús personal | El dispositiu, respectant la part personal |
| **COBO** | De l'empresa, només feina | Tot |

!!! warning "Privadesa"
    Gestionar un dispositiu no dona dret a mirar-ne el contingut personal. Les persones treballadores han de saber **què es controla**, i la mesura ha de ser proporcionada (LOPDGDD).

### Referència per a les aplicacions

**OWASP MASVS** és l'estàndard de verificació de seguretat per a aplicacions mòbils: emmagatzematge, criptografia, autenticació, xarxa, interacció amb la plataforma, codi, resistència i privadesa. La guia **MASTG** explica com provar cada punt.

## 1.4 Arquitectura dels dispositius IoT

La **internet de les coses** connecta objectes que mesuren o actuen sobre el món físic. Normalment es dibuixa en quatre capes:

```text
 Dispositiu ──► Passarel·la ──► Plataforma ──► Aplicació
 sensor,        concentra,      desa i         tauler,
 actuador       tradueix        processa       mòbil
```

### El dispositiu

| Tipus | Recursos | Exemple | Sistema |
| --- | --- | --- | --- |
| **Microcontrolador** (MCU) | KB de RAM, sense gestió de memòria | Sensor de temperatura | Cap o un RTOS |
| **SoC amb Linux** | Desenes de MB o més | Càmera, encaminador | Linux encastat |

Amb pocs recursos no hi caben un antivirus ni, de vegades, un xifratge complet. La seguretat s'ha de posar **al disseny** i **a la xarxa**.

### Protocols

| Protocol | Àmbit | Notes |
| --- | --- | --- |
| **MQTT** | Missatgeria de publicació i subscripció | Port 1883 sense xifrar, 8883 amb TLS |
| **CoAP** | Petició i resposta sobre UDP | Es protegeix amb DTLS |
| **Zigbee, Z-Wave** | Malla domèstica | Necessiten passarel·la |
| **Thread i Matter** | Malla IP i llenguatge comú de la llar | Matter exigeix identitat i xifratge |
| **Bluetooth LE** | Curt abast | Molt depenent del mode d'aparellament |
| **LoRaWAN, NB-IoT** | Llarg abast i baix consum | Pocs bytes per missatge |

A **MQTT**, els dispositius no es parlen entre ells: publiquen missatges en un **tema** (`planta1/sala3/temperatura`) d'un **intermediari** (*broker*), que els reparteix als subscriptors.

### Diferències amb la informàtica clàssica

| | Servidor | Dispositiu IoT |
| --- | --- | --- |
| Vida útil | 5 anys | 10 anys o més |
| Qui l'actualitza | L'administrador | Sovint, ningú |
| Accés físic | Sala tancada | Al carrer o a la paret |
| Conseqüència d'un atac | Dades | Dades i **món físic** |

## 1.5 Sistemes operatius per IoT: instal·lació i configuració

| Sistema | Tipus | Ús típic |
| --- | --- | --- |
| **OpenWrt** | Linux encastat | Encaminadors i punts d'accés |
| **Yocto, Buildroot** | Eines per construir un Linux a mida | Productes comercials |
| **Zephyr** | Temps real (RTOS) | Sensors, dispositius portables |
| **FreeRTOS** | Temps real (RTOS) | Microcontroladors |
| **Android** (variants) | Mòbil adaptat | Pantalles, televisors, quioscos |

Un **sistema de temps real** garanteix que una tasca acaba dins d'un termini. No vol dir que sigui més ràpid, sinó **previsible**.

### Microprogramari

El **microprogramari** (*firmware*) és el sistema i l'aplicació en una sola imatge que es grava a la memòria flaix. Per instal·lar-lo:

1. Identificar el model i la **revisió de maquinari** exactes: una imatge equivocada pot deixar l'aparell inservible.
2. Baixar la imatge del lloc oficial i comprovar-ne el **resum** o la signatura.
3. Desar la configuració actual.
4. Gravar-la per la interfície web, per xarxa o pel port sèrie, sense tallar el corrent.
5. Canviar les credencials i actualitzar els paquets.

### Una actualització ben dissenyada

- Imatge **signada**, i el dispositiu en comprova la signatura.
- Dues particions (**A/B**): s'escriu a la inactiva i, si no arrenca, es torna a l'altra.
- **Protecció contra versions antigues**, perquè ningú instal·li una versió vulnerable però autèntica.

## 1.6 Assegurament dels serveis a IoT

### Els errors de sempre

L'**OWASP IoT Top 10** (2018) segueix descrivint bé el problema:

| Error | Contramesura |
| --- | --- |
| Contrasenyes febles, fixes o conegudes | Credencial única per dispositiu i canvi obligatori |
| Serveis de xarxa innecessaris | Tancar Telnet, UPnP i ports de depuració |
| Interfícies web o API insegures | Autenticació, HTTPS, sense accés des d'Internet |
| Sense actualitzacions segures | Imatges signades i calendari de suport |
| Components obsolets | Inventari de components (SBOM) |
| Privadesa insuficient | Recollir el mínim i dir-ho |
| Dades sense protegir | TLS en trànsit, xifratge en repòs |
| Sense gestió dels dispositius | Inventari, estat i baixa controlada |
| Configuració per defecte insegura | Venir segur de fàbrica |
| Sense protecció física | Ports de depuració desactivats, carcassa |

La xarxa de zombis **Mirai** (2016) només necessitava el primer error: provava una llista curta de contrasenyes de fàbrica.

### Segmentació

[![La VLAN d'IoT arriba al broker i al fabricant, però no als usuaris ni als servidors](../assets/images/segmentacio-iot.svg){ width="800" loading=lazy }](../assets/images/segmentacio-iot.svg)

Un dispositiu que no es pot assegurar s'ha d'**aïllar**. La xarxa IoT és una VLAN pròpia amb regles senzilles:

| Origen | Destinació | Regla |
| --- | --- | --- |
| IoT | Internet | Només el que necessita el fabricant |
| IoT | Xarxa d'usuaris i servidors | **Denegat** |
| IoT | *Broker*, DNS i NTP interns | Permès |
| Administració | IoT | Permès |

### MQTT segur

1. **TLS**, perquè ningú llegeixi ni canviï els missatges.
2. **Autenticació** amb usuari o, millor, amb certificat de client.
3. **ACL per tema**: un sensor només pot publicar al seu.
4. Sense accés anònim i sense exposar el *broker* a Internet.

### Normes

| Norma | Què demana |
| --- | --- |
| **ETSI EN 303 645** | Bones pràctiques per a l'IoT de consum: sense contrasenyes per defecte universals, via per comunicar vulnerabilitats, actualitzacions |
| **Reglament de ciberresiliència** (UE 2024/2847) | Obligacions als fabricants de productes digitals: notificació des de l'11/9/2026 i aplicació completa l'11/12/2027 |
| **EN 18031** | Norma harmonitzada per complir els requisits de ciberseguretat dels equips de ràdio (Reglament delegat UE 2022/30), exigibles des de l'1/8/2025 |
| **IEC 62443** | Seguretat dels sistemes industrials (OT) |

## 1.7 Posada en servei i recuperació del funcionament dels dispositius

### Posada en servei

1. **Inventari**: model, número de sèrie, MAC, ubicació, responsable i data de fi de suport.
2. **Actualització** abans de connectar-lo a la xarxa definitiva.
3. **Credencials** noves i desades al gestor de contrasenyes.
4. **Bastionatge**: serveis tancats, administració només des de la xarxa de gestió.
5. **Còpia** de la configuració.
6. **Prova** de funcionament i d'aïllament.
7. **Monitoratge**: que algú sàpiga quan deixa de respondre.

### Nivells de recuperació

De menys a més destructiu:

| Nivell | Què es perd |
| --- | --- |
| Reiniciar | Res |
| Arrencar en mode segur o *failsafe* | Res: permet corregir la configuració |
| Restaurar la còpia | Els canvis posteriors a la còpia |
| Restabliment de fàbrica | Tota la configuració |
| Regravar el microprogramari (TFTP, recuperació, sèrie) | Tot |
| Substituir l'aparell | Tot, i temps |

Si la causa és un **compromís**, reiniciar no n'hi ha prou: s'aïlla, es conserven les evidències, es regrava amb una imatge de confiança i **es canvien totes les credencials** que tenia.

### Baixa

Abans de llençar o vendre un dispositiu: esborrat segur, desvinculació del compte i de la gestió, revocació de certificats i gestió com a residu electrònic.

## Complements

### Mesurar el risc d'un dispositiu

| Pregunta | Si la resposta és no |
| --- | --- |
| Encara rep pedaços? | Aïllar-lo i planificar-ne la substitució |
| Es pot canviar la contrasenya? | No connectar-lo |
| Funciona sense Internet? | Permetre només les destinacions necessàries |
| Sabem quines dades envia? | Capturar-ne el trànsit i decidir |

### Desenvolupar i provar

L'**emulador** d'Android permet provar configuracions i aplicacions sense risc. L'**anàlisi estàtica** mira el codi i el manifest sense executar l'aplicació; la **dinàmica** n'observa el comportament mentre s'executa.

## Aprofundiment

### Cas: un telèfon perdut, minut a minut

Una comercial perd el telèfon a les 18:00 i avisa a les 18:40.

| Hora | Situació | Què protegeix les dades |
| --- | --- | --- |
| 18:00 | El telèfon queda en un taxi, bloquejat | El **xifratge** lligat al PIN i al maquinari |
| 18:05 | Algú prova PIN | L'**element segur** alenteix i limita els intents |
| 18:10 | Treuen la SIM i la posen en un altre aparell | El **PIN de la SIM**. Sense, poden rebre els SMS de verificació |
| 18:40 | Avís al servei d'informàtica | L'**MDM** bloqueja l'aparell i ordena l'esborrat del perfil de treball |
| 18:45 | L'aparell és apagat o sense cobertura | L'ordre queda **pendent** fins que es connecti: no es pot donar per fet |
| 18:50 | Es tanquen les sessions al **servidor** i es revoquen els certificats | Funciona encara que el telèfon no torni a connectar-se mai |

Dues lliçons: l'esborrat remot **no és immediat**, i l'acció més segura es fa al servidor, no al telèfon. Si el dispositiu tenia dades personals i no estava xifrat, s'ha de valorar si és una **bretxa** notificable.

### Avaluar una aplicació abans d'autoritzar-la

| Pregunta | On es mira | Senyal d'alarma |
| --- | --- | --- |
| Qui la publica? | Fitxa de la botiga, web del fabricant | Nom gairebé igual al d'una altra |
| Quins permisos demana? | Manifest, fitxa de privadesa | Una llanterna que demana contactes i SMS |
| Demana **accessibilitat** o ser administradora? | Primera execució | Permet llegir la pantalla i prémer botons: molt habitual en troians bancaris |
| Quan es va actualitzar? | Fitxa | Anys sense versions |
| On envia les dades? | Captura al laboratori amb un compte de prova | HTTP sense xifrar, dominis desconeguts |

### MQTT segur, comprovat

Un *broker* Mosquitto que exigeix certificat de client i aplica permisos per tema:

```text title="mosquitto.conf"
listener 8883
cafile /etc/mosquitto/ca.crt
certfile /etc/mosquitto/broker.crt
keyfile /etc/mosquitto/broker.key
require_certificate true
use_identity_as_username true
allow_anonymous false
acl_file /etc/mosquitto/acl
```

```text title="acl"
pattern write planta1/%u/#

user tauler
topic read planta1/#
```

`%u` és el nom del certificat: cada sensor només pot escriure a la seva branca, sense haver de fer una regla per a cadascun. Tres proves i el que respon (sortides reals):

| Prova | Resultat | Registre del *broker* |
| --- | --- | --- |
| `sensor1` publica a `planta1/sensor1/temp` | Arriba al tauler: `planta1/sensor1/temp 21.5` | `Received PUBLISH` |
| `sensor1` publica a `planta1/sensor2/temp` | `Publish 1 failed: Not authorized.` | `Denied PUBLISH` |
| Un client sense certificat | `Error: The connection was lost.` | `peer did not return a certificate` |

La segona prova és la important: si **roben un sensor**, no pot falsejar les dades dels altres. L'avís «Not authorized» només el rep el client amb **MQTT 5** i QoS 1; amb MQTT 3.1.1 el *broker* descarta el missatge i el client no se n'assabenta.

### Signar un microprogramari

El fabricant signa un **manifest** amb la versió i el resum de la imatge; el dispositiu només porta la clau **pública**:

```text title="manifest"
versio=2.4.1
sha256=<resum de la imatge>
```

```text
$ openssl pkeyutl -verify -rawin -pubin -inkey publica.pem -in manifest -sigfile manifest.sig
Signature Verified Successfully

$ sed -i 's/2.4.1/2.4.9/' manifest      # algú intenta canviar el número de versió
$ openssl pkeyutl -verify …
Signature Verification Failure
```

El dispositiu ha de fer **quatre** comprovacions, i en aquest ordre:

1. La signatura del manifest és correcta.
2. El model i la revisió de maquinari coincideixen.
3. La versió és **més nova** que la instal·lada.
4. El resum de la imatge coincideix amb el del manifest.

Publicar només un SHA-256 al costat de la imatge no és el mateix: qui pugui canviar la imatge del servidor, també pot canviar el resum.

### Càmera desconeguda: de la caixa a la xarxa

| Pas | Què s'observa | Decisió |
| --- | --- | --- |
| 1. Xarxa de proves aïllada | Demana DHCP, DNS i NTP | Normal |
| 2. Ports oberts | 80, 554 i **23** | Tancar Telnet; si no es pot, descartar-la |
| 3. Trànsit de sortida | Connexió permanent a un núvol extern | Es pot fer servir sense? Bloquejar i provar |
| 4. Credencials | `admin` i contrasenya de fàbrica | Canviar-les abans de res més |
| 5. Suport | L'última versió és de fa tres anys | **No comprar-ne més** |
| 6. Ubicació definitiva | VLAN IoT; només el gravador hi arriba | Regla i prova que no arriba a la xarxa d'usuaris |

### Terminis del Reglament de ciberresiliència

Des de l'11 de setembre de 2026, el fabricant que sap que s'està **explotant** una vulnerabilitat del seu producte, o que té un incident greu, ho comunica per la plataforma única d'ENISA:

| Termini | Què s'envia |
| --- | --- |
| 24 hores | Avís inicial |
| 72 hores | Notificació completa |
| 14 dies des que hi ha correcció (vulnerabilitat) o 1 mes (incident) | Informe final |

Qui compra també hi té un paper: demanar per contracte la **data de fi de suport** i el canal d'avisos de seguretat.

## Exercicis resolts

??? example "1. BYOD, COPE o COBO?"
    a) Una ONG on el voluntariat fa servir el seu mòbil per llegir el correu. b) Un hospital amb tauletes compartides per registrar constants. c) Una consultora que dona un mòbil a cada persona i en permet l'ús privat.

    a) **BYOD** amb MAM: l'organització només controla les aplicacions de feina. b) **COBO**, en mode quiosc i sense comptes personals. c) **COPE**: gestiona l'aparell i respecta l'espai personal. En tots tres casos cal una política escrita que digui què es controla.

??? example "2. Regles per a una VLAN de sensors"
    Els sensors (10.40.0.0/24) publiquen a un *broker* (10.10.10.30), necessiten hora (10.10.10.10) i res més. Escriu les regles.

    | N. | Origen | Destinació | Servei | Acció |
    | --- | --- | --- | --- | --- |
    | 1 | 10.40.0.0/24 | 10.10.10.30 | TCP 8883 | Permetre |
    | 2 | 10.40.0.0/24 | 10.10.10.10 | UDP 123 | Permetre |
    | 3 | 10.40.0.0/24 | Qualsevol | Qualsevol | **Denegar i registrar** |

    Si el *broker* es configura amb un nom, cal també el DNS. La regla 3 amb registre és una alarma gratuïta: un sensor que prova d'anar a un altre lloc està mal configurat o compromès.

??? example "3. Un encaminador que no arrenca després d'actualitzar"
    El LED parpelleja i no respon a la seva adreça. Ordena les accions.

    1. Esperar el temps que indica el fabricant, sense tallar el corrent. 2. Arrencar en *failsafe* i mirar si el sistema hi és. 3. Restablir la configuració. 4. Recuperació per TFTP amb la imatge **exacta** de la revisió de maquinari. 5. Consola sèrie. 6. Substituir-lo i restaurar la còpia. Es comença sempre pel que destrueix menys.

??? example "4. Prioritzar dispositius"
    Tens una càmera exterior sense suport, una impressora actualitzable amb la contrasenya de fàbrica i un termòstat aïllat amb suport fins al 2030. Per on comences?

    Per la **impressora**: es resol en cinc minuts i és a la xarxa d'usuaris. Després, la **càmera**: aïllar-la avui i planificar-ne la substitució; és la que té més risc, perquè no té solució i està en un lloc accessible. El termòstat ja està controlat: revisar-lo un cop l'any.

## Preguntes de repàs

??? question "Per què desbloquejar el carregador d'arrencada esborra les dades?"
    Perquè trenca la cadena de confiança. Si no les esborrés, qui robés el telèfon podria arrencar un sistema propi i llegir-les.

??? question "Quina diferència hi ha entre MDM i MAM?"
    L'MDM gestiona tot el dispositiu; el MAM només les aplicacions de feina i les seves dades. En un telèfon personal, el segon és menys intrusiu.

??? question "Un sensor no admet TLS ni canvi de contrasenya. Què fas?"
    Si no el pots substituir, l'aïlles en una xarxa que només arribi al *broker*, sense accés a Internet ni a la xarxa interna, i en documentes el risc.

??? question "Per què una actualització autèntica i signada pot ser un perill?"
    Perquè podria ser una versió antiga amb una vulnerabilitat coneguda. Cal protecció contra la instal·lació de versions anteriors.

??? question "Què aporten les particions A/B?"
    Que una actualització fallida no deixi el dispositiu inservible: arrenca des de l'altra partició.

??? question "Quines són les dues dates clau del Reglament de ciberresiliència?"
    L'11 de setembre de 2026 (notificació de vulnerabilitats explotades i incidents greus) i l'11 de desembre de 2027 (aplicació completa).
