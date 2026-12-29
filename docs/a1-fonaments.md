# A1 · Fonaments: actualitzacions, bastionatge de base, autenticació i PKI

> **RA2.** Assegura els serveis de xarxa per garantir el funcionament segur. · **RA4.** Assegura la fiabilitat dels canals de comunicació i l'enrutament.

!!! abstract "A1 · Fonaments (9 h, setmanes 1–3)"
    - **Pt1.1** Línia de base a AlmaLinux i Ubuntu (Lynis, OpenSCAP, actualitzacions automàtiques).
    - **Pt1.2** Línia de base a Windows Server 2025 amb directives de grup.
    - **Pt1.3** Autenticació: SSH amb claus, PAM amb TOTP, directives de contrasenyes.
    - **Pt1.4** CA interna: arrel, intermèdia, emissió i revocació.
    - **D1** Registre de bastionatge en Markdown al repositori Git.

## 1. Per què cal assegurar i actualitzar

Un servei es compromet, gairebé sempre, per una d'aquestes tres portes:

| Porta d'entrada | Exemple | Contramesura |
| --- | --- | --- |
| Vulnerabilitat coneguda sense pegat | Servei exposat amb una CVE del catàleg KEV de CISA | Gestió de pegats amb calendari i prioritat |
| Configuració per defecte o insegura | Contrasenya de fàbrica, servei innecessari obert | Línia de base (CIS, CCN-STIC) i mínim privilegi |
| Credencials febles o robades | Contrasenya reutilitzada, sense segon factor | MFA, claus SSH, directives de contrasenyes |

**Principis**: confidencialitat, integritat i disponibilitat (CIA); **mínim privilegi**; **reducció de la superfície
d'atac** (el que no s'usa, no s'instal·la o s'atura); **defensa en profunditat** (diverses capes independents);
**confiança zero** (cap equip és de confiança només per ser a la xarxa interna).

### Amenaces principals de xarxa

| Amenaça | Exemple | On es treballa |
| --- | --- | --- |
| Reconeixement | Escaneig de ports, transferència de zona | A3, A6 |
| Suplantació i MITM | ARP spoofing, DHCP fals, punt d'accés fals | A4 |
| Accés no autoritzat | Credencials febles, serveis exposats | A1, A6 |
| Programari maliciós i explotació | Ransomware, explotació d'una CVE | A1, A6 |
| Denegació de servei | Inundació SYN, amplificació DNS | A3, A6 |

## 2. Línia de base a Linux

```bash
# Mesura inicial
sudo lynis audit system --quick | tee lynis-abans.txt        # mira "Hardening index"
sudo oscap xccdf eval --profile xccdf_org.ssgproject.content_profile_cis_server_l1 \
     --report oscap-abans.html /usr/share/xml/scap/ssg/content/ssg-almalinux10-ds.xml

# Serveis i ports
ss -tulpn                                   # què escolta i qui
sudo systemctl disable --now cups avahi-daemon   # exemples de serveis innecessaris en un servidor

# Tallafoc local amb denegació per defecte
sudo firewall-cmd --set-default-zone=drop           # AlmaLinux
sudo firewall-cmd --permanent --zone=drop --add-service=ssh && sudo firewall-cmd --reload
sudo ufw default deny incoming && sudo ufw allow OpenSSH && sudo ufw enable   # Ubuntu

# Actualitzacions automàtiques de seguretat
sudo dnf install dnf-automatic && sudo systemctl enable --now dnf-automatic-install.timer   # AlmaLinux
sudo apt install unattended-upgrades && sudo dpkg-reconfigure -plow unattended-upgrades     # Ubuntu
```

El perfil i el nom exacte del fitxer SCAP depenen de la versió del paquet `scap-security-guide`: comprova'ls amb
`oscap info`. Repeteix les mesures al final i compara.

## 3. Línia de base a Windows Server

- Descarrega el **Microsoft Security Compliance Toolkit** i importa la línia de base de Windows Server 2025 en un GPO.
- Enllaça el GPO a una OU de prova de servidors (no a tot el domini) i comprova l'efecte abans d'ampliar-lo.
- Comprova-ho amb `gpresult /h informe.html` i amb Policy Analyzer.
- Microsoft Defender actiu amb protecció en temps real i protecció contra manipulació; Windows Update gestionat (WSUS o directives).

## 4. Autenticació

| Mecanisme | Quan | Exemple al laboratori |
| --- | --- | --- |
| Contrasenya + directiva | Usuaris del domini | Longitud mínima i bloqueig per GPO |
| Claus SSH | Administració de Linux | `PasswordAuthentication no` |
| Segon factor (TOTP) | Administradors | PAM amb `pam_google_authenticator` |
| Directori centralitzat (LDAP, Kerberos) | Tots els serveis | Active Directory de 0374 |
| RADIUS | Equips de xarxa, 802.1X, VPN | FreeRADIUS (A4, A6) |

```text
# /etc/ssh/sshd_config.d/10-bastionatge.conf
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication yes
AuthenticationMethods publickey,keyboard-interactive    # clau + TOTP
MaxAuthTries 3
AllowGroups admins
```

Afegeix `auth required pam_google_authenticator.so` a `/etc/pam.d/sshd`, genera el secret amb
`google-authenticator` per a cada administrador i **prova-ho amb una segona sessió** abans de tancar la primera.

## 5. PKI: la CA interna del curs

Tots els serveis del curs (web, correu, FTPS, RADIUS, VPN, VoIP) faran servir certificats d'una CA pròpia.

```text
CA arrel (fora de línia, 10 anys)
   └── CA intermèdia "empresa.lab" (en línia, 3 anys)
          ├── www.empresa.lab        (servidor, 1 any)
          ├── mail.empresa.lab
          └── radius.empresa.lab
```

```bash
# Amb step-ca (alternativa: easy-rsa)
step ca init --name "Empresa Lab CA" --dns ca.empresa.lab --address :443 --provisioner admin
step ca provisioner update admin --x509-max-dur=8760h     # per defecte, 24 h; reinicia step-ca després
step ca certificate www.empresa.lab www.crt www.key --san www.empresa.lab --not-after 8760h
openssl x509 -in www.crt -noout -subject -issuer -dates -ext subjectAltName
step ca revoke --cert www.crt --key www.key     # revocació
```

La clau privada de l'arrel no es queda mai a la màquina en línia. Distribueix el certificat de l'arrel als clients
(GPO a Windows, `update-ca-trust` o `update-ca-certificates` a Linux).

!!! tip "Per aprofundir: Certificats segurs"
    Material opcional. Una CA de dos nivells i [step-ca amb ACME](https://diegogonzalez48.github.io/Certificats-Segurs/l3-step/), [mTLS](https://diegogonzalez48.github.io/Certificats-Segurs/l5-mtls/) i què passa quan [es filtra una clau](https://diegogonzalez48.github.io/Certificats-Segurs/l6-revocar/): revocar-la no serveix de res si el servidor no rep la llista nova.

## Autoavaluació

??? question "Per què una línia de base ha de ser mesurable?"
    Perquè cal poder comprovar que s'ha aplicat i que no es degrada amb el temps: una puntuació de Lynis o un informe d'OpenSCAP abans i després ho demostren.

??? question "Quin risc té `PasswordAuthentication no` si no proves la connexió amb clau abans?"
    Et pots quedar sense accés al servidor. Per això cal mantenir una sessió oberta mentre proves la nova configuració.

??? question "Per què la CA arrel es manté fora de línia?"
    Si es compromet la clau de l'arrel, tots els certificats perden la confiança. Fora de línia, només la intermèdia és exposada i es pot revocar.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 2a* Coneix la necessitat d'assegurar i actualitzar els serveis (gestió de pegats, línies de base i bastionatge del sistema). | 1, 2, 3 |
| 2g Documenta les configuracions i actualitzacions realitzades. | Registre de bastionatge |
| 4a Coneix les principals amenaces de seguretat en xarxes. | 1 |
