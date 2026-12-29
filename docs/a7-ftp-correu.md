# A7 · Seguretat de la transferència de fitxers i del correu

> **RA2.** Assegura els serveis de xarxa per garantir el funcionament segur.

!!! abstract "A7 · Transferència de fitxers i correu (9 h, setmanes 28–30)"
    - **Pt7.1** vsftpd amb FTPS, engabiament i sense accés anònim; alternativa SFTP.
    - **Pt7.2** Postfix, Dovecot, SPF, DKIM, DMARC i Rspamd.
    - **Comprovació** amb swaks, Wireshark i les capçaleres d'autenticació.
    - **D7** Registre de bastionatge.

## 1. Transferència de fitxers

| Protocol | Xifrat | Ports | Comentari |
| --- | --- | --- | --- |
| FTP | No | 21 + dades | Usuari i contrasenya visibles a la captura |
| FTPS (FTP sobre TLS) | Sí | 21 (explícit) + dades | Cal obrir el rang passiu al tallafoc |
| SFTP (sobre SSH) | Sí | 22 | Un sol port; recomanat si no cal compatibilitat amb FTP |

```text
# /etc/vsftpd/vsftpd.conf (AlmaLinux) o /etc/vsftpd.conf (Ubuntu)
anonymous_enable=NO
local_enable=YES
write_enable=YES
chroot_local_user=YES
allow_writeable_chroot=NO
ssl_enable=YES
force_local_logins_ssl=YES
force_local_data_ssl=YES
# A Ubuntu l'opció es diu ssl_tlsv12: amb l'altre nom, vsftpd no arrenca
ssl_tlsv1_2=YES
rsa_cert_file=/etc/pki/tls/certs/ftp.crt
rsa_private_key_file=/etc/pki/tls/private/ftp.key
pasv_min_port=40000
pasv_max_port=40100
```

```text
# Alternativa SFTP engabiat: /etc/ssh/sshd_config.d/20-sftp.conf
Match Group sftpusers
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    AllowTcpForwarding no
    X11Forwarding no
```

El directori de l'engabiament ha de ser de `root` i no escrivible per l'usuari; l'usuari escriu en un subdirectori.

## 2. Amenaces al correu

| Amenaça | Què passa | Contramesura |
| --- | --- | --- |
| Reenviament obert | Qualsevol envia correu brossa a través del teu servidor | Només reenviar per a la xarxa pròpia o usuaris autenticats |
| Credencials en clar | SMTP o IMAP sense xifrar | Enviament pel 587 amb STARTTLS, IMAPS al 993 |
| Suplantació del domini | Algú envia correu «des de» `@empresa.lab` | SPF, DKIM i DMARC |
| Correu brossa i programari maliciós | Pesca, adjunts maliciosos | Rspamd, antivirus (ClamAV) |
| Degradació de TLS entre servidors | Un atacant elimina STARTTLS | MTA-STS i DANE |

## 3. Postfix i Dovecot

```text
# /etc/postfix/main.cf (extracte)
smtpd_tls_cert_file = /etc/pki/tls/certs/mail.crt
smtpd_tls_key_file  = /etc/pki/tls/private/mail.key
smtpd_tls_security_level = may
smtp_tls_security_level  = may
smtpd_tls_auth_only = yes
smtpd_sasl_type = dovecot
smtpd_sasl_path = private/auth
smtpd_relay_restrictions = permit_mynetworks, permit_sasl_authenticated, reject_unauth_destination
mynetworks = 127.0.0.0/8 10.10.0.0/16
smtpd_milters = inet:localhost:11332          # Rspamd
non_smtpd_milters = $smtpd_milters

# /etc/postfix/master.cf: port d'enviament 587 amb TLS i autenticació obligatoris
submission inet n - n - - smtpd
  -o smtpd_tls_security_level=encrypt
  -o smtpd_sasl_auth_enable=yes
  -o smtpd_relay_restrictions=permit_sasl_authenticated,reject
```

```text
# Dovecot: només protocols xifrats
ssl = required
ssl_min_protocol = TLSv1.2
disable_plaintext_auth = yes
```

## 4. SPF, DKIM i DMARC

```text
; Zona empresa.lab (BIND, A3)
empresa.lab.                 IN TXT "v=spf1 mx -all"
s2026._domainkey.empresa.lab. IN TXT "v=DKIM1; k=rsa; p=MIIBIjANBgkq..."
_dmarc.empresa.lab.          IN TXT "v=DMARC1; p=quarantine; rua=mailto:dmarc@empresa.lab"
```

| Mecanisme | Què comprova |
| --- | --- |
| SPF | L'adreça IP que envia està autoritzada pel domini del sobre (`MAIL FROM`) |
| DKIM | El missatge porta una signatura vàlida de la clau publicada al DNS |
| DMARC | El domini del `From:` visible coincideix amb SPF o DKIM, i què fer si no (`none`, `quarantine`, `reject`) |

Rspamd signa amb DKIM (`dkim_signing`), comprova SPF, DKIM i DMARC en el correu entrant i puntua el correu brossa.

!!! tip "Per aprofundir: Correu segur"
    Material opcional. El maig de 2026 DMARC va canviar (RFC 9989): `pct` desapareix i arriben `np` i `t`. Ho explica la [L3](https://diegogonzalez48.github.io/Correu-Segur/l3-dmarc/), i la [L5](https://diegogonzalez48.github.io/Correu-Segur/l5-desplegar/) dona el calendari per endurir la política sense perdre correu.

    Al [lab 2](https://diegogonzalez48.github.io/Correu-Segur/labs/lab2/) revises una zona heretada amb vuit problemes.

## 5. Comprovació

```bash
# Reenviament obert: des de fora i sense autenticar, cap a un domini extern → ha de rebutjar
swaks --to algu@extern.test --from prova@extern.test --server mail.empresa.lab
# Enviament autenticat pel 587 amb TLS
swaks --to usuari@empresa.lab --server mail.empresa.lab:587 --tls --auth LOGIN --auth-user usuari
openssl s_client -connect mail.empresa.lab:993 -quiet        # IMAPS
dig empresa.lab TXT +short; dig _dmarc.empresa.lab TXT +short
```

Al missatge rebut, la capçalera `Authentication-Results` ha de mostrar `spf=pass`, `dkim=pass` i `dmarc=pass`.
Una captura de Wireshark de l'enviament pel 587 no ha de mostrar credencials.

## Autoavaluació

??? question "Per què `force_local_logins_ssl=YES` és important a vsftpd?"
    Sense aquesta opció, un client pot iniciar sessió sense TLS i enviar la contrasenya en clar.

??? question "Un domini amb SPF i DKIM però sense DMARC està protegit contra la suplantació del From visible?"
    No del tot: SPF i DKIM validen altres dominis (el del sobre o el de la signatura); DMARC és qui exigeix que coincideixin amb el From visible.

??? question "Quina diferència hi ha entre el port 25 i el 587?"
    El 25 és per al correu entre servidors; el 587 és per a l'enviament dels clients, amb autenticació i TLS obligatoris.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 2d* Assegura el servei FTP (SFTP o FTPS, engabiament, sense accés anònim). | 1 |
| 2e* Assegura el servei de correu (TLS, autenticació, control de reenviament, SPF, DKIM, DMARC i filtratge). | 2, 3, 4, 5 |
| 2g Documenta les configuracions i actualitzacions realitzades. | 5 |
