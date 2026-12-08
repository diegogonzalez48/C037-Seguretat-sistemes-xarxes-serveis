# A2 · Dispositius mòbils i IoT

> **RA1.** Defineix i implementa un funcionament segur per dispositius mòbils i IoT.

!!! abstract "A2 · Dispositius mòbils i IoT (12 h, setmanes 4–7)"
    - **Pt2.1** Android 17 a l'emulador: configuració segura, perfil de treball i anàlisi d'una aplicació amb MobSF.
    - **Pt2.2** DIR-882 amb OpenWrt 25.12: accés, serveis, actualització i xarxa IoT separada.
    - **Pt2.3** Broker MQTT (Mosquitto) amb TLS, usuaris i ACL.
    - **Pt2.4** Recuperació: còpia, mode *failsafe* i restabliment.
    - **D2** Documentació, amb els riscos d'altres xarxes (4G/LTE/5G, NFC, Bluetooth).

## 1. Arquitectura d'un dispositiu mòbil

| Component | Funció | Per què importa a la seguretat |
| --- | --- | --- |
| SoC (CPU, GPU, NPU) | Processament | Executa el sistema i les aplicacions |
| Processador de banda base | Ràdio mòbil (4G/5G) | Sistema propi, separat; superfície d'atac remota |
| TEE (TrustZone) i element segur | Claus, biometria, pagaments | Les claus no surten mai del xip |
| Arrencada verificada | Comprova la signatura de cada etapa | Detecta un sistema modificat |
| Emmagatzematge xifrat | Xifratge basat en fitxers | Les dades no es llegeixen sense desbloqueig |

## 2. Sistemes operatius mòbils

| | Android | iOS |
| --- | --- | --- |
| Base | Nucli Linux, AOSP, capes de fabricant | XNU, sistema tancat |
| Aïllament d'aplicacions | Un usuari Linux per aplicació + SELinux | *Sandbox* per aplicació |
| Instal·lació | Google Play, altres botigues i instal·lació lateral | App Store (i botigues alternatives a la UE) |
| Actualitzacions | Depenen del fabricant; butlletí de seguretat mensual | Directes d'Apple per a tots els models suportats |
| Gestió corporativa | Android Enterprise (perfil de treball, dispositiu gestionat) | Apple Business Manager, MDM |

Comprova sempre el **nivell de pegat de seguretat** (Configuració → Quant al telèfon) i la **data de fi de suport**
del model: un mòbil sense actualitzacions és com un servidor sense pegats.

## 3. Assegurar un dispositiu mòbil

- Bloqueig amb PIN o contrasenya llarga i biometria; bloqueig automàtic curt.
- Xifratge actiu (per defecte a Android i iOS actuals) i esborrat remot.
- Permisos mínims per aplicació (ubicació, càmera, micròfon, accessibilitat), revisats periòdicament.
- Instal·lació només de botigues oficials; opcions de desenvolupador i depuració USB desactivades.
- **Perfil de treball**: separa les dades de l'organització de les personals; l'MDM gestiona només el perfil.
- VPN per a xarxes no fiables, Wi-Fi i Bluetooth desactivats quan no s'usen.

```bash
adb shell getprop ro.build.version.release          # versió d'Android
adb shell getprop ro.build.version.security_patch   # nivell de pegat
adb shell settings get global development_settings_enabled
adb shell pm list packages -3                        # aplicacions instal·lades per l'usuari
adb shell dumpsys package com.exemple.app | grep permission
```

**MobSF** fa l'anàlisi estàtica d'un APK: permisos demanats, trànsit en clar permès, secrets al codi, components
exportats. Referència: **OWASP MASVS**.

## 4. Arquitectura i sistemes operatius IoT

```text
Dispositius (sensors, actuadors) ──► Passarel·la ──► Broker / núvol ──► Aplicació
   Zigbee · Thread · BLE · Wi-Fi       MQTT · CoAP      TLS · autenticació
```

| Tipus de sistema | Exemples | Característiques |
| --- | --- | --- |
| Linux encastat | OpenWrt, Yocto, Raspberry Pi OS | Paquets, usuaris, serveis de xarxa com un servidor |
| Sistema en temps real (RTOS) | Zephyr, FreeRTOS | Microcontroladors, pocs KB de RAM, actualització per OTA |
| Microprogramari propietari | Càmeres, endolls intel·ligents | Sovint sense actualitzacions ni registre |

**Riscos principals (OWASP IoT Top 10)**: contrasenyes febles o per defecte, serveis de xarxa insegurs, interfícies
web insegures, manca d'actualitzacions segures, components obsolets, privacitat, transferència sense xifrar,
manca de gestió, configuració per defecte insegura i manca d'enduriment físic.

**Normativa**: l'estàndard **ETSI EN 303 645** fixa els requisits de l'IoT de consum (sense contrasenyes universals,
política de vulnerabilitats, actualitzacions). El **Reglament de ciberresiliència (CRA, UE 2024/2847)** obliga els
fabricants a notificar vulnerabilitats explotades i incidents greus des de l'11 de setembre de 2026, i a complir
tots els requisits de seguretat des de l'11 de desembre de 2027.

## 5. Assegurar el DIR-882 amb OpenWrt

```bash
passwd                                           # contrasenya de root (o claus SSH)
uci set dropbear.@dropbear[0].PasswordAuth='off'
uci set dropbear.@dropbear[0].Interface='lan'    # SSH només des de la LAN
uci set uhttpd.main.redirect_https='1'           # LuCI només per HTTPS
uci commit && service dropbear restart && service uhttpd restart
apk update && apk upgrade                        # OpenWrt 25.12 fa servir apk
```

- Xarxa IoT a part (VLAN i zona de tallafoc pròpies) que no pot iniciar connexions cap a la LAN.
- Comprova-ho amb `nmap -sV` des de la xarxa d'aula i des de la xarxa IoT, abans i després.

## 6. MQTT amb TLS i ACL

```text
# /mosquitto/config/mosquitto.conf
listener 8883
cafile   /mosquitto/certs/ca.crt
certfile /mosquitto/certs/mqtt.crt
keyfile  /mosquitto/certs/mqtt.key
allow_anonymous false
password_file /mosquitto/config/passwd
acl_file      /mosquitto/config/acl

# /mosquitto/config/acl
user sensor01
topic write planta1/temperatura
user panell
topic read planta1/#
```

```bash
mosquitto_passwd -c /mosquitto/config/passwd sensor01
mosquitto_pub --cafile ca.crt -h mqtt.empresa.lab -p 8883 -u sensor01 -P '***' -t planta1/temperatura -m 21.5
```

Un client sense credencials, o que publica en un tema que no té a l'ACL, ha de ser rebutjat.

## 7. Recuperació

| Situació | Procediment a OpenWrt |
| --- | --- |
| Configuració trencada | Restaurar la còpia: `sysupgrade -r copia.tar.gz` (feta amb `sysupgrade -b`) |
| No hi ha accés per xarxa | Mode *failsafe*: prémer un botó durant l'arrencada quan parpelleja el LED, IP 192.168.1.1, `mount_root` i `firstboot` |
| Microprogramari malmès | Mode de recuperació del fabricant (web de recuperació del D-Link) i tornar a instal·lar OpenWrt |

A l'Android: còpia de seguretat, restabliment de fàbrica i restauració; amb Android Enterprise, el dispositiu
es torna a inscriure i recupera les polítiques automàticament. Documenta el **temps de recuperació**.

## 8. Riscos d'altres xarxes

| Xarxa | Risc | Mesura |
| --- | --- | --- |
| 2G/4G/LTE/5G | Estacions base falses (IMSI catchers), degradació a 2G, SMS falsos (*smishing*), intercanvi de SIM | Desactivar 2G, no fer servir SMS com a segon factor, PIN de la SIM |
| NFC | Lectura a prop sense consentiment, retransmissió en pagaments | Pagament amb desbloqueig, NFC desactivat si no s'usa |
| Bluetooth | Vulnerabilitats de la pila, emparellament no autoritzat, rastreig | Mode no visible, actualitzacions, desactivar si no s'usa |
| Xarxes IoT de baixa potència | Claus de xarxa per defecte, repetició de missatges | Claus úniques, actualització del microprogramari |

## Autoavaluació

??? question "Per què el perfil de treball és millor que gestionar tot el mòbil personal?"
    Separa les dades: l'organització controla i pot esborrar només el perfil, i no veu les dades personals.

??? question "Què vol dir que un dispositiu IoT no té «contrasenyes universals»?"
    Que cada unitat surt de fàbrica amb una contrasenya única o obliga a definir-ne una en la configuració inicial (ETSI EN 303 645).

??? question "Quan faries servir el mode failsafe d'OpenWrt?"
    Quan l'equip arrenca però no s'hi pot accedir per una configuració de xarxa o de tallafoc errònia.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 1a Coneix l'arquitectura dels dispositius mòbils. | 1 |
| 1b Coneix els diferents sistemes operatius per dispositius mòbils. | 2 |
| 1c* Assegura els serveis dels dispositius mòbils. | 3 |
| 1d Coneix l'arquitectura dels dispositius IoT. | 4 |
| 1e Coneix els diferents sistemes operatius per IoT. | 4 |
| 1f* Assegura els serveis de IoT. | 5, 6 |
| 1g* Recupera el bon funcionament dels dispositius. | 7 |
| 4g Coneix els possibles riscos d'altres xarxes: 4G, LTE, NFC, altres. | 8 |
