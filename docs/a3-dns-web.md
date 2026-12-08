# A3 · Seguretat del DNS i del servidor web

> **RA2.** Assegura els serveis de xarxa per garantir el funcionament segur.

!!! abstract "A3 · DNS i servidor web (15 h, setmanes 8–12)"
    - **Pt3.1** BIND: transferències amb TSIG, recursió limitada, limitació de taxa i versió oculta.
    - **Pt3.2** DNSSEC i DNS sobre TLS.
    - **Pt3.3** Apache i Nginx: TLS 1.3, capçaleres de seguretat i configuració mínima.
    - **Verificació porpra** amb C038 (transferència de zona i escaneig de versions).
    - **D3** Registre de bastionatge. **Q1 i PP1** tanquen el 1r trimestre.

## 1. Amenaces al DNS

| Amenaça | Què passa | Contramesura |
| --- | --- | --- |
| Transferència de zona oberta | Qualsevol pot descarregar tots els noms i adreces | `allow-transfer` amb TSIG |
| Resolutor obert | El servidor resol per a tothom i s'usa en atacs d'amplificació | `allow-recursion` només per a la xarxa interna |
| Amplificació | Respostes grans cap a una víctima amb origen falsificat | Limitació de taxa (RRL), resolutor tancat |
| Enverinament de la memòria cau | Respostes falses desades al resolutor | Port d'origen aleatori, DNSSEC |
| Divulgació de versió | `version.bind` revela la versió exacta | `version "none";` |
| Espionatge | Les consultes viatgen en clar | DNS sobre TLS (DoT) o HTTPS (DoH) |

## 2. BIND: transferències, recursió i limitació de taxa

```bash
tsig-keygen -a hmac-sha256 xfr-key > /etc/named/xfr-key.conf     # mateixa clau al primari i al secundari
```

```text
// named.conf (primari)
include "/etc/named/xfr-key.conf";
acl interna { 10.10.0.0/16; localhost; };

options {
    version "none";
    recursion yes;
    allow-recursion { interna; };
    allow-query-cache { interna; };
    allow-transfer { none; };                 // per defecte, cap
    rate-limit { responses-per-second 10; };
};

zone "empresa.lab" {
    type primary;
    file "empresa.lab.zone";
    allow-transfer { key "xfr-key"; };        // només qui té la clau
    notify yes;
};
```

Al secundari: `primaries { 10.10.10.11 key "xfr-key"; };`. Comprova la sintaxi amb `named-checkconf` i
`named-checkzone` abans de `rndc reload`. En un servidor autoritatiu públic, la recursió es desactiva del tot.

## 3. DNSSEC i DNS xifrat

```text
zone "empresa.lab" {
    type primary;
    file "empresa.lab.zone";
    dnssec-policy default;      // BIND genera les claus i signa la zona automàticament
    inline-signing yes;
};
```

```bash
dig @ns1 empresa.lab DNSKEY +dnssec       # claus publicades
dig @ns1 www.empresa.lab A +dnssec        # resposta amb RRSIG
delv @10.10.10.11 www.empresa.lab         # validació: "; fully validated"
```

Per a una zona interna sense cadena des de l'arrel, el resolutor valida amb una **àncora de confiança** pròpia
(`trust-anchors`). DoT: el resolutor escolta al port 853 amb el certificat de la CA interna (`listen-on port 853 tls ...`).

## 4. Amenaces al servidor web

| Amenaça | Contramesura |
| --- | --- |
| Trànsit en clar o TLS obsolet | Només TLS 1.2 i 1.3, redirecció a HTTPS, HSTS |
| Divulgació d'informació (versió, errors, llistat de directoris) | `ServerTokens Prod`, `server_tokens off`, sense `Indexes` |
| Atacs al navegador (XSS, *clickjacking*, MIME *sniffing*) | Capçaleres CSP, X-Frame-Options/`frame-ancestors`, X-Content-Type-Options |
| Mòduls i fitxers innecessaris | Només els mòduls que calen, sense fitxers de prova |
| Escalada si es compromet el servei | Usuari sense privilegis, permisos de només lectura al contingut |

## 5. Configuració de referència

=== "Nginx"

    ```nginx
    server_tokens off;
    server {
        listen 443 ssl;
        http2 on;
        server_name www.empresa.lab;
        ssl_certificate     /etc/pki/tls/certs/www.crt;
        ssl_certificate_key /etc/pki/tls/private/www.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        add_header Strict-Transport-Security "max-age=31536000" always;
        add_header Content-Security-Policy "default-src 'self'; frame-ancestors 'none'" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    }
    server { listen 80; server_name www.empresa.lab; return 301 https://$host$request_uri; }
    ```

=== "Apache"

    ```apache
    ServerTokens Prod
    ServerSignature Off
    TraceEnable Off
    SSLProtocol -all +TLSv1.2 +TLSv1.3
    <VirtualHost *:443>
        ServerName www.empresa.lab
        SSLEngine on
        SSLCertificateFile    /etc/pki/tls/certs/www.crt
        SSLCertificateKeyFile /etc/pki/tls/private/www.key
        Header always set Strict-Transport-Security "max-age=31536000"
        Header always set Content-Security-Policy "default-src 'self'; frame-ancestors 'none'"
        Header always set X-Content-Type-Options "nosniff"
        <Directory /var/www/html>
            Options -Indexes
            AllowOverride None
        </Directory>
    </VirtualHost>
    ```

Referència per triar els xifratges: la configuració *intermediate* del **Mozilla SSL Configuration Generator**.

## 6. Comprovació i verificació porpra

```bash
dig @ns1 empresa.lab AXFR                         # sense clau → "Transfer failed."
dig @ns1 empresa.lab AXFR -k xfr-key.conf         # amb clau → zona sencera (només el secundari)
dig @ns1 version.bind CH TXT                      # → "none"
dig @ns1 www.google.com                           # des de fora de la xarxa interna → REFUSED
./testssl.sh https://www.empresa.lab              # protocols, xifratges i vulnerabilitats TLS
curl -sI https://www.empresa.lab --cacert ca.crt  # capçaleres
```

C038 repeteix la transferència de zona (A2) i l'escaneig de versions (A3) que va fer abans del bastionatge.
Guarda les dues sortides, abans i després, al registre.

## Autoavaluació

??? question "Per què un resolutor obert és perillós per a altres organitzacions?"
    Perquè un atacant hi envia consultes amb l'adreça d'origen falsificada i el resolutor envia respostes molt més grans a la víctima (amplificació).

??? question "Què aporta DNSSEC i què no?"
    Garanteix l'autenticitat i la integritat de les respostes, però no les xifra: per a la confidencialitat cal DoT o DoH.

??? question "Per què HSTS es fa servir juntament amb la redirecció HTTP → HTTPS?"
    La redirecció protegeix la primera visita només parcialment; HSTS fa que el navegador ja no intenti HTTP en les visites següents.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 2b* Assegura el servei de DNS (TSIG, recursió limitada, DNSSEC i DNS xifrat). | 1, 2, 3, 6 |
| 2c* Assegura el servei Web (TLS 1.3, capçaleres, mòduls mínims i separació de privilegis). | 4, 5, 6 |
| 2g Documenta les configuracions i actualitzacions realitzades. | 6 |
