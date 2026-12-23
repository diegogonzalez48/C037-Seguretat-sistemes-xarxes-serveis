# 3. Solucions de seguretat web

!!! abstract "Resultat d'aprenentatge"
    **RA3.** Proposa solucions de seguretat web reconeixent les principals amenaces.

    A la pràctica: [Guia del laboratori · A5](../a5-web.md).

## 3.1 Principals amenaces de seguretat web

Una aplicació web rep dades de desconeguts i actua amb els permisos del servidor. Gairebé tots els problemes surten d'aquí: **confiar en dades que venen de fora** o **no comprovar qui demana què**.

### Repàs d'HTTP

HTTP no té estat: cada petició és independent. Per recordar qui ets, el servidor dona una **galeta de sessió** que el navegador torna a enviar cada vegada. Qui té la galeta, és l'usuari.

```http
POST /comanda HTTP/1.1
Host: botiga.example
Cookie: sessio=7f3a…
Content-Type: application/x-www-form-urlencoded

producte=12&quantitat=1
```

**Tot** el que hi ha en aquesta petició el controla el client: l'adreça, les capçaleres, la galeta i els camps ocults. La validació amb JavaScript ajuda l'usuari, però no protegeix.

### OWASP Top 10:2025

L'**OWASP** (*Open Worldwide Application Security Project*) publica les categories de risc més importants:

| Categoria | Idea clau |
| --- | --- |
| **A01** Control d'accés trencat | Fer o veure coses que no et toquen. Inclou el SSRF |
| **A02** Configuració de seguretat incorrecta | Valors per defecte, serveis sobrants, errors detallats |
| **A03** Errors a la cadena de subministrament | Biblioteques i eines compromeses o sense mantenir |
| **A04** Errors criptogràfics | Dades sense xifrar o amb algorismes febles |
| **A05** Injecció | Dades que s'executen com a codi |
| **A06** Disseny insegur | El problema és la idea, no el codi |
| **A07** Errors d'autenticació | Contrasenyes febles, sessions mal gestionades |
| **A08** Errors d'integritat del programari o de les dades | Actualitzacions o dades acceptades sense verificar |
| **A09** Errors de registre i d'alerta | Ningú s'assabenta de l'atac |
| **A10** Mala gestió de condicions excepcionals | Errors que deixen el sistema obert o en un estat incoherent |

És una eina de **conscienciació**, no una llista completa. Per verificar una aplicació hi ha l'**ASVS**, i per provar-la, la guia **WSTG**.

### La cadena de subministrament

Una aplicació moderna té més codi d'altres que propi. Mesures:

- Inventari de components (**SBOM**) i avisos de vulnerabilitats.
- Versions **fixades** amb el seu resum criptogràfic.
- Dependències mínimes i mantingudes.
- Permisos mínims a les eines que construeixen i publiquen.

## 3.2 Eines en seguretat web

| Tipus | Què fa | Exemples |
| --- | --- | --- |
| **SAST** | Analitza el codi sense executar-lo | Semgrep, CodeQL |
| **DAST** | Prova l'aplicació en marxa, des de fora | OWASP ZAP |
| **SCA** | Busca components vulnerables | OWASP Dependency-Check, Trivy |
| **Proxy d'intercepció** | Mostra i modifica peticions a mà | Burp Suite, ZAP |
| **WAF** | Filtra peticions malicioses en producció | ModSecurity o Coraza amb OWASP CRS |
| **Comprovadors** | Revisen TLS i capçaleres | testssl.sh, HTTP Observatory |

Un escàner troba bé configuracions errònies i injeccions senzilles. **No entén la lògica**: no sap que en Pau no hauria de veure la factura de la Berta. Això s'ha de provar a mà.

!!! danger "Només amb autorització"
    Escanejar una web sense permís escrit pot ser delicte. Les proves es fan al laboratori o dins de l'abast signat.

### El tallafoc d'aplicacions

Un **WAF** mira el contingut d'HTTP i bloqueja patrons d'atac. S'engega en mode **detecció**, s'ajusten els falsos positius i després es passa a **bloqueig**.

| Un WAF sí | Un WAF no |
| --- | --- |
| Guanya temps mentre es corregeix el codi | Corregeix la vulnerabilitat |
| Atura atacs automàtics coneguts | Atura un control d'accés mal fet |
| Registra intents | Substitueix les proves |

## 3.3 Tipus d'injeccions (SQL, path, arxius, codi, altres)

Hi ha **injecció** quan una dada de l'usuari s'acaba interpretant com a part d'una ordre. La causa és sempre la mateixa: **barrejar codi i dades en un mateix text**.

### SQL

```php title="Vulnerable"
$sql = "SELECT * FROM usuaris WHERE nom = '" . $_POST['nom'] . "'";
```

Si el nom conté una cometa, el text es tanca i la resta passa a ser SQL. Això pot permetre llegir taules senceres o entrar sense contrasenya.

```php title="Correcte: consulta parametritzada"
$q = $pdo->prepare('SELECT * FROM usuaris WHERE nom = ?');
$q->execute([$_POST['nom']]);
```

La base rep l'ordre i les dades **per separat**: la dada mai no es pot convertir en ordre.

### Altres injeccions

| Tipus | On passa | Causa | Solució |
| --- | --- | --- | --- |
| **Recorregut de camins** (*path traversal*) | Fitxers | El nom conté `../` | Llista de noms permesos; resoldre el camí i comprovar que és dins de la carpeta |
| **Inclusió de fitxers** | Codi | L'usuari tria quin fitxer s'executa | No fer servir mai l'entrada en un `include` |
| **Pujada d'arxius** | Fitxers | S'accepta un guió i s'executa | Comprovar tipus i mida, canviar el nom, desar-los fora del directori públic |
| **Ordres del sistema** | Intèrpret | Es concatena l'entrada a una ordre | Fer servir la funció del llenguatge, no l'intèrpret |
| **Codi** | Avaluadors | S'avalua text de l'usuari | No avaluar-lo |
| **Plantilles** (SSTI) | Motor de plantilles | L'entrada forma part de la plantilla | Passar-la com a variable |
| **LDAP, XPath, NoSQL** | Altres consultes | El mateix que a SQL | Parametritzar o escapar |
| **XXE** | Analitzador XML | Es permeten entitats externes | Desactivar-les |

### XSS

El **Cross-Site Scripting** injecta JavaScript que s'executa al navegador d'**una altra persona**.

| Tipus | On és el codi |
| --- | --- |
| **Reflectit** | A l'enllaç que obre la víctima |
| **Emmagatzemat** | Desat al servidor (un comentari) |
| **Basat en DOM** | El JavaScript de la pàgina escriu l'entrada sense tractar-la |

La solució és **codificar la sortida** segons el lloc on s'escriu (HTML, atribut, JavaScript, URL). Una `Content-Security-Policy` estricta limita el dany si alguna cosa s'escapa.

### Validar i codificar

| | Validar l'entrada | Codificar la sortida |
| --- | --- | --- |
| Quan | En rebre la dada | En escriure-la |
| Pregunta | Té la forma esperada? | És inofensiva en aquest context? |
| Exemple | Un codi postal té 5 xifres | `<` passa a ser `&lt;` |

Calen totes dues. Validar amb una **llista del que es permet** és més segur que amb una del que es prohibeix.

## 3.4 Gestió segura de les sessions i autenticacions

### Galetes

| Atribut | Efecte |
| --- | --- |
| `Secure` | Només viatja per HTTPS |
| `HttpOnly` | JavaScript no la pot llegir: limita el robatori amb XSS |
| `SameSite=Lax` o `Strict` | No s'envia (o gairebé mai) des d'altres webs |
| `Path`, sense `Domain` | Redueix on s'envia |

### Cicle de la sessió

1. Identificador **aleatori i llarg**, generat pel servidor.
2. **Nou identificador en entrar**, per evitar la fixació de sessió.
3. Caducitat per inactivitat i màxima.
4. En sortir, s'invalida **al servidor**, no només al navegador.
5. Mai dins de l'adreça: quedaria a l'historial i als registres.

### CSRF

Una altra web fa que el teu navegador enviï una petició amb la teva galeta. Es prevé amb un **testimoni** imprevisible a cada formulari i amb `SameSite`. Les accions que canvien dades no s'han de fer mai amb `GET`.

### Contrasenyes

- Es desen amb una funció **lenta i amb sal**: **Argon2id**, scrypt o bcrypt. Mai xifrades ni amb SHA-256 sol.
- La **sal** fa que dues contrasenyes iguals donin resums diferents.
- Longitud abans que complexitat; comparar amb llistes de contrasenyes filtrades (NIST SP 800-63B).
- Mateix missatge si falla l'usuari o la contrasenya.
- Límit d'intents, i MFA o claus d'accés.

El **farciment de credencials** (*credential stuffing*) prova parelles d'usuari i contrasenya filtrades en altres webs. Cap política de complexitat no ho evita; l'MFA, sí.

### Delegar l'autenticació

**OpenID Connect** diu **qui** ets; **OAuth 2.0** dona permís a una aplicació per actuar en nom teu. Fer servir un proveïdor d'identitat evita programar el més delicat, però s'han de validar bé els testimonis que retorna.

## 3.5 Referència a objectes de forma directa i indirecta

Una **referència directa** exposa l'identificador intern:

```text
https://botiga.example/factura?id=1043
```

Què passa si algú escriu 1044? Si el servidor la mostra, hi ha una **IDOR** (*Insecure Direct Object Reference*), la forma més habitual de control d'accés trencat.

### La solució és autoritzar

```php title="Vulnerable: busca només per id"
SELECT * FROM factures WHERE id = ?
```

```php title="Correcte: comprova de qui és"
SELECT * FROM factures WHERE id = ? AND client_id = ?
```

El segon valor surt de la **sessió**, no de la petició.

### Referències indirectes

Es canvia l'identificador per un valor sense significat: un UUID aleatori o un índex vàlid només dins de la sessió.

| | Què aporta | Què no |
| --- | --- | --- |
| **Directa** amb autorització | És segura | — |
| **Indirecta** sense autorització | Dificulta endevinar | No és segura: l'enllaç es pot filtrar |
| **Indirecta** amb autorització | Defensa en profunditat | — |

### Tipus de control d'accés trencat

- **Horitzontal**: veure dades d'un altre usuari del mateix nivell.
- **Vertical**: fer accions d'administrador sense ser-ho.
- **Per funció amagada**: el botó no surt, però l'adreça funciona.

La regla: **denegar per defecte** i comprovar-ho **al servidor**, a **cada** petició.

## 3.6 Configuració i creació d'aplicacions web segures

### Configuració errònia

| Error | Solució |
| --- | --- |
| Comptes i contrasenyes per defecte | Canviar-los a la instal·lació |
| Missatges d'error amb traces | Error genèric a l'usuari, detall al registre |
| Llistat de directoris, `.git`, còpies | Bloquejar-los i no publicar-los |
| Tauler d'administració obert | Restringir per xarxa i MFA |
| CORS amb `*` i credencials | Llista d'orígens concrets |
| Entorn de proves amb dades reals | Dades inventades |
| Secrets al codi | Variables d'entorn o gestor de secrets |

### Seguretat al cicle de desenvolupament

| Fase | Activitat |
| --- | --- |
| Requisits | Quines dades tractem? Quina llei s'hi aplica? |
| **Disseny** | Modelar amenaces: qui voldria atacar això i com (STRIDE) |
| Codi | Guies, revisió entre iguals, SAST |
| Construcció | SCA, versions fixades, artefactes signats |
| Proves | DAST i proves manuals de control d'accés |
| Producció | Bastionatge, WAF, registres, pedaços |
| Manteniment | Canal per rebre avisos (`security.txt`), correcció |

Com més tard es troba un error, més costa. **Moure la seguretat a l'esquerra** (*shift left*) és buscar-lo abans.

### Gestió d'errors

Si alguna cosa falla, l'aplicació ha de quedar **tancada**: sense permís, sense canvi a mitges i amb un registre. Un `catch` buit que continua endavant pot convertir un error en un accés.

### Què s'ha de registrar

Inicis de sessió correctes i fallits, accessos denegats, canvis de permisos i operacions importants, amb data, usuari i origen. **No** s'hi posen contrasenyes, testimonis ni números de targeta.

## 3.7 Realització d'informes d'amenaces i solucions

Un informe ha de servir a dues persones: qui **decideix** i qui **corregeix**.

| Apartat | Per a qui |
| --- | --- |
| **Resum executiu** (una pàgina, sense tecnicismes) | Direcció |
| Abast, dates, mètode i limitacions | Tothom |
| Taula de troballes ordenada per risc | Tothom |
| Fitxa de cada troballa | Equip tècnic |
| Pla de correcció amb responsable i termini | Direcció i equip |

### Fitxa d'una troballa

| Camp | Exemple |
| --- | --- |
| Títol | Un client pot veure factures d'altres clients |
| Categoria | A01 Control d'accés trencat (CWE-639) |
| Gravetat | Alta, amb el vector CVSS |
| On | `GET /factura?id=` |
| Evidència | Dues peticions amb comptes de prova, dades tapades |
| Impacte | Exposició de dades personals de tots els clients |
| **Solució** | Comprovar el propietari al servidor a cada petició |
| Solució temporal | Desactivar la descàrrega de factures |
| Verificació | Repetir la prova: ha de donar 403 o 404 |

### Bones pràctiques

- Una troballa, una causa. Vint formularis amb el mateix error són **una** troballa.
- La solució ha d'atacar la **causa**: «parametritzar les consultes», no «filtrar les cometes».
- Prioritzar per risc **real**: probabilitat i impacte en aquella organització.
- L'informe és confidencial: explica com atacar el sistema.
- Es tanca amb una **segona prova**, no quan algú diu que ja està arreglat.

## Complements

### Política del mateix origen

Un **origen** és protocol, nom i port. Una pàgina no pot llegir respostes d'un altre origen, tret que aquest ho permeti amb **CORS**. És la barrera que evita que una web qualsevol llegeixi el teu correu obert en una altra pestanya.

### SSRF

El **Server-Side Request Forgery** fa que el **servidor** demani una adreça triada per l'atacant, normalment interna. Solució: llista de destinacions permeses, bloqueig d'adreces privades i segmentació de la xarxa.

## Preguntes de repàs

??? question "Per què una consulta parametritzada evita la injecció i filtrar cometes no sempre?"
    Perquè separa ordre i dades. Filtrar depèn d'haver previst tots els casos: camps numèrics, codificacions, altres caràcters.

??? question "Has canviat els números de factura per UUID. Ja no hi ha IDOR?"
    Costa més d'endevinar, però si no es comprova el propietari, qualsevol que tingui l'enllaç hi entra.

??? question "Quin atribut de la galeta redueix el dany d'un XSS?"
    `HttpOnly`: el guió injectat no la pot llegir. No evita que faci accions en nom de l'usuari.

??? question "Per què SHA-256 no és adequat per desar contrasenyes?"
    És massa ràpid: es poden provar milers de milions per segon. Cal una funció lenta i amb sal, com Argon2id.

??? question "L'escàner diu que no hi ha res. L'aplicació és segura?"
    No necessàriament. Els escàners no entenen la lògica ni el control d'accés; cal provar-ho amb comptes diferents.

??? question "Quina diferència hi ha entre validar l'entrada i codificar la sortida?"
    Validar comprova la forma de la dada en rebre-la; codificar la fa inofensiva al lloc on s'escriu.

??? question "Què hauria de fer l'aplicació si falla la comprovació de permisos?"
    Denegar l'accés, registrar-ho i mostrar un missatge genèric.
