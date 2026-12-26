# A5 · Seguretat d'aplicacions web

> **RA3.** Proposa solucions de seguretat web reconeixent les principals amenaces.

!!! abstract "A5 · Aplicacions web (18 h, setmanes 18–23)"
    - **Pt5.1** Eines: escaneig amb ZAP i proxy d'intercepció.
    - **Pt5.2** Injeccions: reconèixer-les i corregir-les al codi.
    - **Pt5.3** Sessions, autenticació i referències a objectes.
    - **Pt5.4** Configuració errònia i tallafoc d'aplicacions web (WAF).
    - **D5** Informe d'amenaces i solucions, coordinat amb l'auditoria de C038 A5. **Q2 i PP2** tanquen el 2n trimestre.

!!! warning "On es practica"
    Les proves es fan sobre DVWA, Juice Shop i els llocs de l'organització simulada, mai sobre llocs web externs.

## 1. Principals amenaces: OWASP Top 10:2025

| Codi | Categoria | Exemple |
| --- | --- | --- |
| A01 | Control d'accés trencat | Canviar `?id=1002` per veure la factura d'un altre (IDOR) |
| A02 | Configuració de seguretat errònia | Llistat de directoris, errors amb traça, comptes per defecte |
| A03 | Errors de la cadena de subministrament de programari | Llibreria vulnerable o compromesa |
| A04 | Errors criptogràfics | Contrasenyes amb MD5, dades en clar |
| A05 | Injecció | SQL, ordres, XSS |
| A06 | Disseny insegur | Recuperació de contrasenya sense límit d'intents |
| A07 | Errors d'autenticació | Sessions que no caduquen, sense MFA |
| A08 | Errors d'integritat de programari o dades | Actualitzacions sense signatura |
| A09 | Errors de registre i alertes | Atacs que no deixen cap rastre |
| A10 | Gestió incorrecta de condicions excepcionals | Errors que deixen l'aplicació en un estat insegur |

Comprova la llista vigent a [owasp.org/Top10](https://owasp.org/Top10/2025/): l'ordre i els noms canvien entre edicions.

## 2. Eines

| Eina | Ús |
| --- | --- |
| OWASP ZAP | Escaneig automàtic, aranya, proxy |
| Burp Suite Community | Proxy d'intercepció, repetidor |
| ModSecurity / Coraza + OWASP CRS | Tallafoc d'aplicacions web (WAF) |
| testssl.sh, Mozilla Observatory | TLS i capçaleres |
| Eines de desenvolupament del navegador | Galetes, capçaleres, peticions |

L'escaneig automàtic troba configuracions errònies i injeccions evidents; els errors de control d'accés i de
lògica només es troben revisant manualment.

## 3. Injeccions

| Tipus | Entrada maliciosa (exemple) | Causa | Solució |
| --- | --- | --- | --- |
| SQL | `' OR '1'='1` | Concatenar l'entrada a la consulta | Consultes parametritzades |
| Camí (*path traversal*) | `../../etc/passwd` | Usar l'entrada com a nom de fitxer | Llista blanca, `basename`, `realpath` dins d'un directori |
| Inclusió de fitxers | `?page=http://...` | `include($_GET['page'])` | Llista blanca de pàgines |
| Ordres | `; cat /etc/passwd` | `system("ping " . $ip)` | Evitar l'intèrpret, validar el format |
| XSS | `<script>…</script>` | Mostrar l'entrada sense codificar | Codificar la sortida, CSP |

```php
// Vulnerable
$r = $db->query("SELECT * FROM users WHERE id = " . $_GET['id']);
// Corregit: consulta parametritzada
$st = $db->prepare("SELECT * FROM users WHERE id = ?");
$st->execute([$_GET['id']]);
// Sortida codificada contra XSS
echo htmlspecialchars($nom, ENT_QUOTES, 'UTF-8');
```

**Validar l'entrada** (format esperat) i **codificar la sortida** (segons on es mostra: HTML, atribut, JavaScript,
URL) són dues defenses diferents i calen totes dues.

!!! tip "La mateixa injecció, en una automatització"
    Material opcional. Al [lab 4 de Git segur](https://diegogonzalez48.github.io/Git-Segur/labs/lab4-flux/), el títol d'una proposta de canvi acaba executant ordres en un *workflow*. La causa és la de la taula, entrada d'altri dins d'una ordre, i la solució també: separar les dades del codi.
    La [L6](https://diegogonzalez48.github.io/Git-Segur/l06-automatitzar/) explica com es bastionen els *workflows*. Només contra el teu servidor, amb el compromís ètic signat.

## 4. Sessions, autenticació i referències a objectes

- Galetes de sessió amb `Secure`, `HttpOnly` i `SameSite=Lax` o `Strict`; identificador nou en iniciar sessió.
- Caducitat per inactivitat i tancament de sessió real al servidor.
- Contrasenyes desades amb **Argon2id** o **bcrypt**, mai amb MD5 o SHA-1 sense sal.
- Limitació d'intents i MFA; missatges d'error que no revelen si l'usuari existeix.
- **IDOR**: l'aplicació ha de comprovar a cada petició que l'objecte demanat pertany a l'usuari. Fer servir
  identificadors no predictibles ajuda, però **no substitueix** la comprovació d'autorització al servidor.

```php
$st = $db->prepare("SELECT * FROM factures WHERE id = ? AND client_id = ?");
$st->execute([$_GET['id'], $_SESSION['client_id']]);   // referència directa, però comprovada
```

## 5. Configuració errònia i WAF

Configuració errònia habitual: missatges d'error amb traça, llistat de directoris, fitxers de còpia (`.bak`,
`.git/`), comptes d'administració per defecte, capçaleres que falten (A3).

```apache
# ModSecurity v3 amb OWASP CRS davant de l'aplicació
SecRuleEngine DetectionOnly        # primer, només detecció: revisa els falsos positius
# SecRuleEngine On                 # després, bloqueig
Include /etc/modsecurity/crs/crs-setup.conf
Include /etc/modsecurity/crs/rules/*.conf
```

El WAF és una capa addicional, no una solució: la correcció de veritat és al codi. Documenta cada excepció que
afegeixis per un fals positiu.

## 6. Informe d'amenaces i solucions

| Camp | Contingut |
| --- | --- |
| Troballa | Nom, URL o paràmetre afectat |
| Categoria | OWASP Top 10:2025 |
| Evidència | Petició i resposta (Burp/ZAP), captura comentada |
| Risc | Impacte i probabilitat (CVSS si escau) |
| Solució | Codi, configuració o WAF, amb l'exemple |
| Verificació | Prova repetida després de la correcció |

Les troballes de l'auditoria de C038 A5 entren a l'informe com a punt de partida.

## Autoavaluació

??? question "Per què escapar cometes no és tan segur com una consulta parametritzada?"
    Perquè depèn del context i del joc de caràcters; amb una consulta parametritzada les dades no es barregen mai amb el codi SQL.

??? question "Un identificador UUID evita l'IDOR?"
    No: el fa més difícil d'endevinar, però si el servidor no comprova la propietat de l'objecte, qualsevol que obtingui l'UUID hi accedeix.

??? question "Per què el WAF es posa primer en mode de detecció?"
    Per veure els falsos positius sobre el trànsit real abans de bloquejar res i no trencar l'aplicació.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 3a Coneix les principals amenaces de seguretat web. | 1 |
| 3b* Coneix les principals eines en seguretat web i el seu ús. | 2, 5 |
| 3c Reconeix una injecció (SQL, path, arxius, codi, altres). | 3 |
| 3d Reconeix una gestió insegura de les sessions i autenticacions. | 4 |
| 3e Reconeix una referència insegura a objectes directes. | 4 |
| 3f Reconeix una configuració de seguretat errònia. | 5 |
| 3g Documenta i realitza un informe d'amenaces i solucions. | 6 |
| 3h* Interpreta documentació professional en llengua anglesa. | OWASP, CRS |
