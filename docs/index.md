# C037 · Seguretat en sistemes, xarxes i serveis

Apunts de teoria del mòdul **C037 (MP21) Seguretat en sistemes, xarxes i serveis** del CFGS
**Administració de Sistemes Informàtics en Xarxa (ASIX)**, perfil professional en ciberseguretat, 2n curs. Curs 2026-27.

!!! info "Què és aquest mòdul"
    C037 és la part **defensiva** del perfil de ciberseguretat: assegures (bastioneges) els sistemes, els serveis,
    la xarxa i les aplicacions web de l'organització simulada que muntes a 0370, 0374 i 0375. El mòdul germà,
    C038, ataca aquestes mateixes defenses de manera controlada per comprovar que funcionen (*purple team*).

| Camp | Valor |
| --- | --- |
| Durada | 99 h al centre (curs anual, 3 h/setmana × 33 setmanes), sense estada a l'empresa |
| Entorn | Proxmox VE 9.3, equips Cisco, MikroTik i OpenWrt del laboratori, i la infraestructura de l'organització simulada de 2n |
| Referència | RD 1629/2009 (títol ASIX) i currículum de Catalunya, perfil de ciberseguretat (promocions 2024-2026 i posteriors) |

## Resultats d'aprenentatge

| RA | Enunciat | Activitats | Pes |
| --- | --- | --- | --- |
| RA1 | Defineix i implementa un funcionament segur per dispositius mòbils i IoT. | A2 | 15 % |
| RA2 | Assegura els serveis de xarxa per garantir el funcionament segur. | A1, A3, A7, A8 | 35 % |
| RA3 | Proposa solucions de seguretat web reconeixent les principals amenaces. | A5 | 20 % |
| RA4 | Assegura la fiabilitat dels canals de comunicació i l'enrutament. | A1, A2, A4, A6 | 30 % |

## Activitats i calendari

Cada servei s'assegura **després** que 0375 l'hagi desplegat, i cada defensa de xarxa es posa en marxa **abans**
que C038 la posi a prova.

| Trimestre | Setmanes | Activitat | Hores |
| --- | --- | --- | --- |
| 1r | 1–3 | [A1 · Fonaments: actualitzacions, bastionatge de base, autenticació i PKI](a1-fonaments.md) | 9 |
| 1r | 4–7 | [A2 · Dispositius mòbils i IoT](a2-mobils-iot.md) | 12 |
| 1r | 8–12 | [A3 · Seguretat del DNS i del servidor web](a3-dns-web.md) (PP1 i Q1) | 15 |
| 2n | 13–17 | [A4 · Seguretat del commutador, 802.1X i xarxa sense fils](a4-commutador-wifi.md) | 15 |
| 2n | 18–23 | [A5 · Seguretat d'aplicacions web](a5-web.md) (PP2 i Q2) | 18 |
| 3r | 24–27 | [A6 · Encaminament, perímetre, VPN i denegació de servei](a6-perimetre-vpn.md) | 12 |
| 3r | 28–30 | [A7 · Seguretat de la transferència de fitxers i del correu](a7-ftp-correu.md) | 9 |
| 3r | 31–33 | [A8 · Seguretat de la VoIP i pla de bastionatge](a8-voip-pla.md) (PP3 i Q3) | 9 |

## Com s'avalua

Cada RA es qualifica de 0 a 10 i se supera amb un 5.
**QMP = 0,15 · RA1 + 0,35 · RA2 + 0,20 · RA3 + 0,30 · RA4**, amb tots els RA superats.

| Instrument | Pes dins del RA | Quan |
| --- | --- | --- |
| **Pt** · Pràctiques de laboratori amb rúbrica | 50 % | A cada activitat |
| **PP** · Prova pràctica individual | 30 % | PP1 (setm. 12), PP2 (setm. 23), PP3 (setm. 33) |
| **Q** · Qüestionari a Moodle | 10 % | Q1, Q2 i Q3, un per trimestre |
| **D** · Documentació i registre de bastionatge en Markdown en un repositori Git | 10 % | A cada pràctica |

Una mesura de seguretat sense la comprovació que demostra que funciona val, com a màxim, «regular».

## Com fer servir aquests apunts

- **[Teoria del currículum](teoria/index.md)**: els continguts oficials del mòdul, amb els mateixos títols i la mateixa numeració, explicats de manera general. És la referència per estudiar i preparar les proves.
- **Guia del laboratori** (les pàgines A1, A2…): com es fa amb els equips de l'aula, activitat per activitat.

Cada pàgina de la guia segueix la mateixa estructura:

1. **Pràctiques de l'activitat**: què es fa al laboratori.
2. **Amenaces**: què pot anar malament i per què.
3. **Configuració de referència**: la contramesura, amb l'exemple comentat.
4. **Comprovació**: com demostres que funciona (i quina prova de C038 la verifica).
5. **Autoavaluació**: preguntes per preparar els qüestionaris.
6. **Criteris d'avaluació**: el text oficial de cada criteri i l'apartat on es treballa. Els criteris
   marcats amb un asterisc (*) estan contextualitzats o afegits a la programació del mòdul.

!!! tip "Convencions"
    - Els exemples fan servir el domini fictici `empresa.lab`, la xarxa de servidors `10.10.10.0/24` i la xarxa
      d'usuaris `10.10.20.0/24`. Substitueix-los per les adreces i el domini del teu enunciat.
    - `ns1`, `www`, `mail`, `pbx` i `dc01` són els servidors de l'organització simulada; `sw1` és un Cisco 2960 i `r1` un Cisco 1941.
    - Abans de cada canvi, fes una instantània a Proxmox o una còpia de la configuració: un bastionatge mal fet també és una caiguda de servei.
    - L'ús d'IA generativa es permet per entendre configuracions i errors, però s'ha de declarar i cal verificar cada ordre abans d'aplicar-la.

!!! note "Llicència i autoria"
    Material docent de Diego González (curs 2026-27), amb llicència [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). Les marques són dels seus propietaris. Els textos oficials del currículum (resultats d'aprenentatge, criteris i títols dels continguts) són de la Generalitat de Catalunya.
