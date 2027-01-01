# Laboratori i registre de bastionatge

## L'entorn de les pràctiques

C037 treballa sobre la **infraestructura real de l'organització simulada**: la xarxa de 0370, els servidors de
0374 i els serveis de 0375. No és un laboratori a part: el que assegures aquí és el que C038 atacarà després.

[![OPNsense, encaminador, commutador i les xarxes, amb l'activitat que protegeix cada punt](assets/images/laboratori-c037.svg){ width="800" loading=lazy }](assets/images/laboratori-c037.svg)

??? note "El mateix esquema, amb tots els detalls"
    ```text
                     Internet (simulat)
                           │
                   ┌───────┴────────┐
                   │ OPNsense 26.7  │  Suricata 8 (IPS) · WireGuard · IPsec        (A6)
                   └───┬────────┬───┘
             DMZ 10.10.30.0/24  │  LAN
            www · mail · pbx    │
                           ┌────┴─────┐
                           │ r1 1941  │  AAA · ACL · uRPF · OSPF autenticat          (A6)
                           └────┬─────┘
                           ┌────┴─────┐
                           │ sw1 2960 │  port-security · DHCP snooping · DAI · 802.1X (A4)
                           └┬───┬───┬─┘
          Servidors 10.10.10.0/24   Usuaris 10.10.20.0/24   IoT 10.10.40.0/24
          ns1 · dc01 · radius       PC · telèfons (VLAN veu)  DIR-882 OpenWrt · MQTT (A2)
                                      │
                             Aironet 1830i / WLC · WPA3                          (A4)
    ```

| Equip o servei | Mòdul que el desplega | Activitat de C037 que l'assegura |
| --- | --- | --- |
| AlmaLinux 10.3, Ubuntu 26.04, Windows Server 2025 | 0374 | A1 |
| DIR-882 amb OpenWrt 25.12, broker MQTT | 0370 / C037 | A2 |
| BIND 9, Apache i Nginx | 0375 (setm. 1–12) | A3 |
| Cisco 2960/2960-X, Aironet, WLC | 0370 | A4 |
| Aplicacions web de prova (DVWA, Juice Shop) i llocs de 0375 | C037 / 0375 | A5 |
| Cisco 1941, MikroTik, OPNsense | 0370 / C037 | A6 |
| vsftpd/OpenSSH, Postfix, Dovecot | 0375 (setm. 13–24) | A7 |
| Asterisk | 0375 (setm. 28–31) | A8 |

## Verificació porpra amb C038

Cada defensa es comprova amb l'atac corresponent de C038, en una sessió conjunta i dins de l'abast que fixa
l'enunciat de C038:

| C037 | C038 | Què s'espera |
| --- | --- | --- |
| A3 · TSIG i versió oculta | A2–A3 · transferència de zona i escaneig de versions | AXFR rebutjat, versió no revelada |
| A4 · capa 2, 802.1X, WPA3 | A4 · ARP spoofing, DHCP starvation, MITM, Wi-Fi | Atac aturat i registrat al syslog |
| A5 · correccions i WAF | A5 · auditoria web | Troballa corregida o bloquejada pel WAF |
| A6 · Suricata i Sysmon | A6 · explotació i moviment lateral | Alerta generada; evidència per a la forense |

## El registre de bastionatge

Tota la documentació del mòdul (instrument **D**) segueix la mateixa forma. Cada canvi és una fila:

| Camp | Exemple |
| --- | --- |
| Data i equip | 2026-10-14 · `ns1` |
| Mesura | Transferències de zona només amb clau TSIG |
| Motiu (amenaça) | Qualsevol equip podia descarregar la zona sencera (reconeixement) |
| Referència | CIS BIND Benchmark · ISC KB |
| Canvi aplicat | `allow-transfer { key "xfr-key"; };` a `named.conf` |
| Comprovació | `dig @ns1 empresa.lab AXFR` → `Transfer failed.` |
| Com desfer-ho | Restaurar `named.conf.bak` i `rndc reload` |

!!! warning "Sense comprovació no hi ha mesura"
    Una configuració que no has comprovat pot no estar aplicada, aplicar-se malament o trencar el servei.
    La rúbrica només dona la nota màxima a un ítem si hi ha l'evidència de la comprovació.

## Bones pràctiques al laboratori

1. **Instantània abans de canviar**: a Proxmox (`qm snapshot`) o còpia de la configuració de l'equip de xarxa.
2. **Un canvi cada vegada**, i comprova'l abans del següent.
3. **No et tanquis fora**: als equips de xarxa, `reload in 10` abans d'aplicar ACL o AAA; als servidors, deixa una sessió SSH oberta mentre proves la nova.
4. **Res de credencials reals** als repositoris: fes servir valors d'exemple o un gestor de secrets.
5. **Les proves d'atac les fa C038** dins del seu abast; a C037 només fas les comprovacions que indica cada enunciat.
