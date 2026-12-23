# 2. Assegurament als serveis de xarxa

!!! abstract "Resultat d'aprenentatge"
    **RA2.** Assegura els serveis de xarxa per garantir el funcionament segur.

    A la pràctica: Guia del laboratori · [A1](../a1-fonaments.md), [A3](../a3-dns-web.md), [A7](../a7-ftp-correu.md) i [A8](../a8-voip-pla.md).

## 2.1 Assegurament i actualització de serveis

### Superfície d'atac

La **superfície d'atac** és tot allò amb què algú de fora pot interactuar: ports oberts, formularis, comptes, API i persones. **Bastionar** (*hardening*) és reduir-la. L'ordre importa:

1. **Treure** el que no cal: serveis, mòduls, comptes, paquets.
2. **Limitar** qui arriba al que queda: tallafoc, escolta només a la interfície necessària.
3. **Actualitzar-ho**.
4. **Configurar-ho** segons una línia de base.
5. **Vigilar-ho**: registres i alertes.

### Principis

| Principi | A la pràctica |
| --- | --- |
| **Mínim privilegi** | El servei té un usuari propi, sense intèrpret d'ordres |
| **Defensa en profunditat** | Tallafoc, configuració, permisos i detecció: si en falla un, queden els altres |
| **Segur per defecte** | Tot denegat, i s'obre el que cal |
| **Separació de funcions** | Un servei per màquina o contenidor |
| **Fallar de manera segura** | Si l'autenticació cau, ningú entra |

### Gestió de pedaços

| Fase | Pregunta |
| --- | --- |
| Inventari | Què tinc i en quina versió? |
| Avís | Com m'assabento de les vulnerabilitats? (butlletins, INCIBE-CERT, llista KEV de CISA) |
| Prioritat | És accessible des de fora? S'està explotant? |
| Prova | Funciona en una màquina de prova? |
| Desplegament | En grups, amb còpia i finestra de manteniment |
| Verificació | S'ha aplicat i el servei respon? |

La gravetat (**CVSS**) diu com de greu és la fallada; no diu si algú la fa servir. La llista **KEV** recull les que **ja s'exploten**, i l'índex **EPSS** estima la probabilitat que s'explotin aviat. Una vulnerabilitat mitjana explotada passa per davant d'una de crítica que no ho és.

### Línies de base

Una **línia de base** és la configuració mínima acordada, escrita i mesurable.

| Referència | Àmbit |
| --- | --- |
| **CIS Benchmarks** | Guies per producte, amb nivells 1 i 2 |
| **CCN-STIC** | Guies del CCN per complir l'ENS |
| **Guies del fabricant** | Microsoft, Red Hat, Ubuntu, Cisco |

El nivell 1 del CIS es pot aplicar gairebé sempre; el 2 pot trencar funcions i s'ha de provar.

### Autenticació

| Factor | Exemples |
| --- | --- |
| Una cosa que **saps** | Contrasenya, PIN |
| Una cosa que **tens** | Clau FIDO2, telèfon, targeta |
| Una cosa que **ets** | Empremta, cara |

L'**autenticació multifactor** combina factors **diferents**: contrasenya i PIN són el mateix factor. No tots els segons factors valen igual: l'SMS es pot interceptar i el codi TOTP es pot pescar amb una web falsa; **FIDO2 i les claus d'accés** (*passkeys*) hi resisteixen perquè estan lligades al domini.

A Linux, **PAM** és la capa que decideix com s'autentica cada servei. En una xarxa, **LDAP** consulta el directori i **Kerberos** dona tiquets, de manera que la contrasenya no viatja.

### Infraestructura de clau pública

Un **certificat** lliga una clau pública amb un nom, i ho signa una **autoritat de certificació** (CA).

```text
CA arrel (fora de línia) ──signa──► CA intermèdia ──signa──► certificat del servidor
```

- L'arrel es guarda apagada: si es compromet la intermèdia, es revoca i se'n fa una de nova.
- La **revocació** es publica amb una llista (CRL) o es consulta (OCSP).
- El protocol **ACME** automatitza l'emissió i la renovació.
- La vida dels certificats públics s'escurça: màxim de **200 dies** des del 15 de març de 2026, 100 dies el 2027 i **47 dies** el 2029. Renovar a mà deixa de ser viable.

## 2.2 Vulnerabilitats i assegurament del servei DNS

El DNS es va dissenyar sense autenticació: qui rep una resposta la creu.

| Amenaça | En què consisteix | Contramesura |
| --- | --- | --- |
| **Transferència de zona** oberta | Qualsevol copia tots els registres i dibuixa la xarxa | Permetre-la només als secundaris, amb **TSIG** |
| **Enverinament de la memòria cau** | S'injecta una resposta falsa al resolutor | **DNSSEC**, ports i identificadors aleatoris |
| **Resolutor obert** | Respon a tothom i serveix per amplificar atacs | Recursió només per a la xarxa interna |
| **Amplificació** | Petició petita amb origen fals, resposta gran a la víctima | Limitació de taxa (RRL) |
| **Segrest del domini** | Roben el compte del registrador | MFA i bloqueig de transferència |
| **Túnel DNS** | Dades amagades dins de les consultes | Registrar i detectar noms llargs i volum anòmal |
| **Observació** | L'operador veu quines webs es visiten | DoT o DoH |

### TSIG

Una clau secreta compartida entre primari i secundari signa cada missatge. Garanteix **qui** demana la transferència i que el missatge no s'ha canviat. No xifra.

### DNSSEC

Signa els registres de la zona. El resolutor en comprova la signatura seguint una cadena que comença a l'arrel:

```text
arrel ──DS──► .cat ──DS──► exemple.cat ──RRSIG──► www.exemple.cat
```

| Registre | Contingut |
| --- | --- |
| **DNSKEY** | Clau pública de la zona |
| **RRSIG** | Signatura d'un conjunt de registres |
| **DS** | Resum de la clau de la zona filla, publicat a la zona mare |
| **NSEC / NSEC3** | Prova signada que un nom **no** existeix |

DNSSEC dona **autenticitat i integritat**, no confidencialitat. Si la signatura no quadra, el resolutor respon `SERVFAIL`: una signatura caducada deixa el domini fora de servei.

### DNS xifrat

| | Port | Característica |
| --- | --- | --- |
| **DoT** (DNS sobre TLS) | 853/TCP | Port propi, fàcil de gestionar |
| **DoH** (DNS sobre HTTPS) | 443/TCP | Es confon amb el trànsit web |

Xifren el tram entre el client i el resolutor. Complementen DNSSEC, no el substitueixen. En una empresa, un navegador amb DoH extern es pot saltar el filtratge del DNS intern.

## 2.3 Vulnerabilitats i assegurament del servei web

Aquí es tracta el **servidor**; les aplicacions són al [bloc 3](3-seguretat-web.md).

### TLS

TLS dona confidencialitat, integritat i autenticació del servidor.

| Versió | Estat |
| --- | --- |
| SSL 2.0 i 3.0 | Prohibides |
| TLS 1.0 i 1.1 | Obsoletes (RFC 8996) |
| TLS 1.2 | Acceptable amb xifratges moderns (ECDHE i AEAD) |
| **TLS 1.3** | Recomanada: menys opcions, més ràpida, sempre amb secret cap endavant |

El **secret cap endavant** (*forward secrecy*) fa servir claus temporals: robar la clau del servidor demà no permet desxifrar el que s'ha gravat avui.

### Capçaleres de seguretat

| Capçalera | Protegeix de |
| --- | --- |
| `Strict-Transport-Security` | Tornar a HTTP sense xifrar |
| `Content-Security-Policy` | Execució de guions injectats |
| `X-Content-Type-Options: nosniff` | Que el navegador endevini el tipus del fitxer |
| `Referrer-Policy` | Filtrar adreces internes a tercers |
| `Permissions-Policy` | Ús de càmera, micròfon o ubicació |

La directiva `frame-ancestors` de la CSP evita que una altra web incrusti la nostra (*clickjacking*).

!!! warning "HSTS no es desfà fàcilment"
    El navegador recorda l'ordre durant el temps indicat. Comença amb pocs minuts i puja-ho quan tot funcioni per HTTPS.

### Configuració del servidor

- Mòduls mínims i versió oculta.
- Usuari propi, sense permís d'escriptura als fitxers que publica.
- Sense llistat de directoris ni fitxers sobrants (`.git`, còpies, `phpinfo`).
- Límits de mida, de temps i de connexions.
- Registres fora del directori públic i enviats a un altre servidor.

Ocultar la versió no corregeix res: només retarda. És l'última mesura, no la primera.

## 2.4 Vulnerabilitats i assegurament del servei FTP

El protocol original (1985) envia **usuari, contrasenya i dades sense xifrar**, i fa servir dues connexions, cosa que complica els tallafocs.

| | FTP | FTPS | SFTP |
| --- | --- | --- | --- |
| Què és | L'original | FTP dins de TLS | Subsistema d'SSH |
| Ports | 21 i dades | 21 (explícit) o 990 (implícit) i dades | **22** |
| Xifratge | No | Sí | Sí |
| Autenticació | Contrasenya | Contrasenya i certificat | Contrasenya o **clau** |
| Tallafoc | Difícil | Més difícil: el tallafoc no veu el canal de control | Fàcil |

Tot i el nom, SFTP **no és** FTP: és un protocol diferent.

### Mesures

- Triar **SFTP** sempre que es pugui; FTPS si un client antic ho exigeix.
- **Engabiar** l'usuari al seu directori (*chroot*), sense intèrpret d'ordres.
- Sense accés anònim, o només de lectura i en un servidor a part.
- Rang de ports passius fix i petit.
- Quotes, límit d'intents i registre de cada transferència.

En un engabiament d'SSH, el directori arrel ha de ser propietat de `root` i l'usuari no hi pot escriure: té una subcarpeta per pujar fitxers.

## 2.5 Vulnerabilitats i assegurament del servei de correu

L'SMTP tampoc no comprova qui envia: l'adreça del remitent es pot escriure lliurement.

| Amenaça | Contramesura |
| --- | --- |
| **Reenviament obert** (*open relay*) | Reenviar només per a usuaris autenticats i xarxes pròpies |
| **Suplantació** del domini | SPF, DKIM i DMARC |
| **Lectura en trànsit** | TLS, i MTA-STS o DANE per fer-lo obligatori |
| **Brossa i pesca** | Filtre de contingut, reputació, llistes |
| **Fitxers maliciosos** | Antivirus, bloqueig d'extensions |
| **Robatori de comptes** | MFA, límit d'enviament per usuari |

### Els tres registres

| | Què diu | On és | Què comprova |
| --- | --- | --- | --- |
| **SPF** | Quins servidors poden enviar en nom del domini | TXT del domini | Adreça IP de qui es connecta |
| **DKIM** | Signatura del missatge | Clau pública en un TXT | Que no s'ha modificat i qui l'ha signat |
| **DMARC** | Què fer si fallen, i on enviar informes | TXT a `_dmarc` | Que el domini de SPF o DKIM **coincideix** amb el que veu l'usuari |

```text
exemple.cat.                    TXT "v=spf1 mx -all"
s2026._domainkey.exemple.cat.   TXT "v=DKIM1; k=rsa; p=…"
_dmarc.exemple.cat.             TXT "v=DMARC1; p=reject; rua=mailto:dmarc@exemple.cat"
```

DMARC es desplega a poc a poc: `p=none` per rebre informes, després `quarantine` i finalment `reject`. SPF es trenca amb els reenviaments; DKIM els sobreviu si el missatge no canvia.

Un domini que **no envia correu** també s'ha de protegir: SPF `v=spf1 -all` i DMARC `p=reject`.

### Xifratge

- **STARTTLS** converteix una connexió normal en xifrada. És **oportunista**: un atacant al mig pot amagar-ne l'oferta.
- **MTA-STS** i **DANE** publiquen que el domini exigeix TLS.
- Els clients fan servir els ports 465 o 587 per enviar i 993 per llegir.
- L'extrem a extrem (**S/MIME**, **OpenPGP**) xifra el contingut; les capçaleres es continuen veient.

## 2.6 Vulnerabilitats i assegurament del servei de VoIP

La veu sobre IP separa la **senyalització** (SIP: qui truca a qui) i el **mitjà** (RTP: el so).

| Amenaça | En què consisteix | Contramesura |
| --- | --- | --- |
| **Enumeració** | Provar extensions fins a trobar-ne de vàlides | Mateixa resposta per a tots els errors, fail2ban |
| **Robatori de credencials** | Extensions amb contrasenya igual al número | Secrets llargs i aleatoris |
| **Frau de trucades** (*toll fraud*) | Trucades a números cars des de la centraleta | Pla de marcatge restringit i límit de despesa |
| **Escolta** | Capturar RTP i reconstruir la conversa | **SRTP** |
| **Manipulació de la senyalització** | Canviar destinacions | **SIP sobre TLS** |
| **Denegació de servei** | Inundar la centraleta | Limitació de taxa, tallafoc, SBC |
| **Suplantació** (*vishing*) | Falsejar el número que truca | Formació i procediments de verificació |

### Mesures de xarxa

- **VLAN de veu** separada, amb prioritat (QoS).
- Centraleta no exposada a Internet: accés per VPN o a través d'un **controlador de frontera de sessió** (SBC).
- SRTP sense SIP TLS no serveix de gaire: la clau viatjaria a la vista dins de la senyalització (SDES).

Enregistrar trucades és un **tractament de dades personals**: cal una base legal i informar-ne.

## 2.7 Documentació: Aspectes a incloure

Una mesura que no està documentada no es pot mantenir, ni revisar, ni desfer.

### Registre de bastionatge

| Camp | Exemple |
| --- | --- |
| Identificador i data | B-014, 12/01/2027 |
| Sistema i servei | `ns1`, BIND 9 |
| **Amenaça** | Transferència de zona oberta |
| **Mesura** | `allow-transfer` només amb clau TSIG |
| **Referència** | CIS, CCN-STIC o guia del fabricant |
| Configuració anterior i nova | Fragment o *commit* |
| **Comprovació** | `dig axfr` des d'una màquina no autoritzada: rebutjat |
| **Reversió** | Restaurar la versió anterior |
| Responsable | Qui ho ha fet i qui ho ha revisat |

### Altres documents

- **Inventari** de serveis amb versió, port, responsable i fi de suport.
- **Calendari d'actualitzacions** i finestres de manteniment.
- **Excepcions**: mesures que no s'apliquen, per què, qui ho accepta i fins quan.
- **Risc residual** després de les mesures.

La documentació es desa amb control de versions i **sense secrets**: hi va *on* és la clau, no la clau.

## Complements

### Comprovar des de fora

| Servei | Eina |
| --- | --- |
| Ports oberts | `nmap` (només en sistemes propis o autoritzats) |
| TLS | `testssl.sh` |
| DNS | `dig`, `delv` |
| Correu | Capçaleres `Authentication-Results`, informes DMARC |
| Sistema | Lynis, OpenSCAP |

Qui configura no és qui ho hauria de donar per bo: una eina independent o una altra persona detecta el que tu dones per fet.

### Servei segur, pas a pas

1. Què ha de fer i per a qui?
2. Qui hi ha d'arribar? Tallafoc.
3. Amb quin usuari s'executa? Permisos.
4. Què viatja? Xifratge.
5. Qui ets? Autenticació.
6. Què ha passat? Registres.
7. I si es trenca? Còpia i restauració provada.

## Preguntes de repàs

??? question "Dues vulnerabilitats: una amb CVSS 9,8 sense explotació coneguda en un servidor intern, i una de 7,5 a la llista KEV en un servidor públic. Quina primer?"
    La segona: s'està explotant i és accessible des de fora. El CVSS mesura gravetat, no probabilitat.

??? question "DNSSEC evita que l'operador vegi quines webs visites?"
    No. Garanteix que la resposta és autèntica, però va en clar. Per això hi ha DoT i DoH.

??? question "Què passa si caduquen les signatures DNSSEC d'una zona?"
    Els resolutors que validen responen `SERVFAIL` i el domini deixa de funcionar per a ells.

??? question "Un correu passa SPF però el domini del remitent visible és un altre. Què ho detecta?"
    DMARC, que exigeix que el domini validat coincideixi amb el que veu l'usuari.

??? question "Per què SFTP és més fàcil de filtrar que FTPS?"
    Perquè fa servir una sola connexió al port 22; FTPS necessita ports de dades negociats dins d'un canal que el tallafoc no pot llegir.

??? question "Per què la CA arrel es guarda fora de línia?"
    Perquè si es compromet, tots els certificats perden la confiança. Amb una intermèdia, només cal revocar aquesta.

??? question "Has activat SRTP però la senyalització va per SIP sense xifrar. Està protegida la conversa?"
    Amb SDES, no: la clau viatja en clar dins de la senyalització. Cal SIP sobre TLS.
