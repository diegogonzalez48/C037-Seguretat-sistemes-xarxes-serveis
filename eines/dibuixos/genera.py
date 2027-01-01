"""Genera els dibuixos del web.

    python3 eines/dibuixos/genera.py    ->  docs/assets/images/*.svg

Els SVG es desen al repositori: el web no carrega cap script ni cap CDN.
Per canviar un dibuix, edita aquest fitxer i torna'l a executar; no retoquis
els SVG a mà. L'estil (estil.py) és el mateix a tots els mòduls.
"""
from estil import *


def laboratori():
    d = Dibuix("laboratori-c037", 540, "Què es protegeix a cada punt de la xarxa",
        "D'internet a dins: OPNsense amb IPS i VPN, la DMZ amb els serveis públics, l'encaminador r1, el commutador sw1 i tres xarxes de servidors, usuaris i IoT.")
    d.nuvol(200, 92); d.text(198, 98, "Internet", 13, pes=600); d.linia([(200, 114), (200, 140)], TINTA, 3)
    for y, n, a, b, c in ((168, "OPNsense", "IPS Suricata · WireGuard · IPsec", "A6", VERMELL), (258, "r1 · Cisco 1941", "AAA · ACL · uRPF · OSPF autenticat", "A6", TEAL), (348, "sw1 · Cisco 2960", "seguretat de port · DHCP snooping · DAI · 802.1X", "A4", TEAL)):
        (d.mur if n == "OPNsense" else (d.encaminador if n[:2] == "r1" else d.commutador))(200, y, c); d.text(250, y - 4, n, 16, c, "start", 700); d.text(250, y + 16, a, 13, SUAU, "start"); d.etiqueta(64, y, b, c, FONS, 14)
    d.linia([(200, 197), (200, 229)], TINTA, 3); d.linia([(200, 287), (200, 327)], TINTA, 3);
    d.zona(552, 128, 220, 84, "DMZ · 10.10.30.0/24", "o"); d.text(566, 178, "www · mail · pbx", 14, anc="start", pes=600); d.text(566, 198, "A3, A5, A7 i A8", 13, SUAU, "start"); d.linia([(213, 148), (548, 148)], TARONJA, 3, doble=True)
    for x, n, ip, s, a, c in ((28, "Servidors", "10.10.10.0/24", "ns1 · dc01 · radius", "A1 i A3", "b"), (280, "Usuaris i Wi-Fi", "10.10.20.0/24", "PC · telèfons · Aironet 1830i", "A4 i A8", "t"), (532, "IoT", "10.10.40.0/24", "OpenWrt · MQTT", "A2", "l")):
        d.linia([(200, 368), (200, 388), (x + 120, 388), (x + 120, 408)], SUAU, 2.4); d.zona(x, 410, 240, 104, n, c); d.text(x + 14, 454, ip, 14, anc="start", mono=True); d.text(x + 14, 476, s, 14, SUAU, "start"); d.etiqueta(x + 200, 496, a, C[c][0], FONS, 13, w=64)
    return d


def cadena_ca():
    d = Dibuix("cadena-certificats", 420, "Per què el navegador es refia d'un certificat",
        "La CA arrel, guardada fora de línia, signa la intermèdia. La intermèdia signa els certificats dels servidors. El client només té instal·lada l'arrel i comprova les signatures de baix a dalt.")
    d.bloc(260, 98, 300, 62, "CA arrel", "fora de línia · 10 anys", c="v", ple=True); d.bloc(260, 198, 300, 62, "CA intermèdia", "en línia · 3 anys", c="o"); d.linia([(260, 131), (260, 164)], TINTA, 2.8, fletxa=True); d.text(272, 153, "signa", 13, SUAU, "start")
    for x, n in ((110, "www"), (260, "mail"), (410, "radius")): d.linia([(260, 231), (260, 248), (x, 248), (x, 266)], TINTA, 2.4, fletxa=True); d.bloc(x, 296, 138, 54, n, "empresa.lab · 1 any", c="t")
    d.pc(620, 110, BLAU); d.text(620, 154, "Client", 15, pes=700); d.text(620, 173, "només té l'arrel", 13, SUAU); d.linia([(590, 98), (414, 98)], BLAU, 2.6, "6 4", True)
    for i, t in enumerate(("El nom és el que volia?", "No ha caducat?", "Cada signatura és bona?", "Acaba en una arrel meva?")): d.numero(530, 212 + i * 32, i + 1, BLAU); d.text(552, 217 + i * 32, t, 14, anc="start")
    d.nota(340, "Si es compromet la intermèdia, es revoca i se'n fa una altra: l'arrel, guardada apagada, continua valent.", "Al servidor s'hi instal·la el certificat i la intermèdia. Si falta la segona, alguns clients donen error.")
    return d


def acces_port():
    d = Dibuix("8021x", 512, "El port està tancat fins que algú respon per tu",
        "L'equip parla EAPOL amb el commutador, que fa de missatger cap al servidor RADIUS. L'equip i el RADIUS creen un túnel TLS. Quan RADIUS accepta, el commutador obre el port a la VLAN que toca.")
    for x, n, s, i, c in ((120, "Equip", "suplicant", d.pc, BLAU), (400, "sw1", "autenticador", d.commutador, TEAL), (680, "FreeRADIUS", "servidor", d.servidor, LILA)): i(x, 96, c); d.text(x, 138, n, 15, pes=700); d.text(x, 156, s, 13, SUAU); d.linia([(x, 166), (x, 424)], VORA, 2, "5 5")
    for y, a, b, t, c, n in ((188, 122, 396, "EAPOL: vull entrar", BLAU, 1), (230, 398, 124, "qui ets?", TEAL, 2), (272, 402, 676, "Access-Request", TEAL, 3), (360, 678, 404, "Access-Accept · VLAN 20", LILA, 5), (402, 398, 124, "port obert a la VLAN 20", TEAL, 6)): d.linia([(a, y), (b, y)], c, 2.8, fletxa=True); d.etiqueta((a + b) / 2, y - 1, t, c, FONS, 13); d.numero(a + (20 if b > a else -20), y, n, c)
    d.caixa(122, 300, 556, 30, TARONJA_C, TARONJA, 15, 2); d.numero(146, 315, 4, TARONJA); d.text(410, 320, "túnel TLS: l'equip comprova el certificat del servidor abans de dir res", 14, TARONJA, pes=600)
    d.nota(440, "Fins al pas 6, pel port només passa EAPOL. El commutador no veu mai la contrasenya.", "Si l'equip no comprova el certificat, un punt d'accés fals pot capturar les credencials.")
    return d


def snooping():
    d = Dibuix("dhcp-snooping", 440, "Una taula que atura tres atacs",
        "DHCP snooping apunta quin port té cada adreça. Amb aquesta taula, la inspecció ARP descarta respostes falses i IP Source Guard descarta paquets amb l'origen inventat. Un servidor DHCP en un port d'usuari queda bloquejat.")
    d.servidor(84, 110, TEAL); d.text(84, 152, "DHCP bo", 14, pes=700); d.linia([(116, 110), (186, 110)], TEAL, 3, doble=True); d.text(152, 98, "de confiança", 12, TEAL, pes=600)
    d.zona(190, 62, 582, 216, "Commutador", "t"); d.caixa(210, 96, 542, 80, FONS, TEAL, 8, 1.8); d.text(224, 117, "Taula de vincles", 14, TEAL, "start", 700)
    for i, f in enumerate((("IP", "MAC", "port", "VLAN"), ("10.10.20.51", "aa:bb:cc:00:00:51", "Fa0/5", "20"), ("10.10.20.52", "aa:bb:cc:00:00:52", "Fa0/6", "20"))):
        for x, v in zip((224, 380, 580, 690), f): d.text(x, 134 + i * 18, v, 13, SUAU if i == 0 else TINTA, "start", 700 if i == 0 else 400, i > 0)
    for x, t, s in ((284, "DHCP snooping", "ofertes de DHCP"), (480, "DAI", "respostes ARP"), (676, "IP Source Guard", "adreça d'origen")): d.linia([(x, 178), (x, 202)], TEAL, 2.6, fletxa=True); d.bloc(x, 232, 176, 54, t, s, c="t", ple=True, mida=14)
    for x, a, b in ((284, "DHCP fals en un", "port d'usuari"), (480, "«la passarel·la", "soc jo»"), (676, "paquets amb una", "adreça inventada")): d.linia([(x, 308), (x, 264)], VERMELL, 2.8, fletxa=True); d.caixa(x - 88, 310, 176, 54, VERMELL_C, VERMELL, 8, 1.6); d.text(x, 332, a, 14); d.text(x, 351, b, 14)
    d.creu(150, 337); d.text(128, 342, "L'atac", 15, VERMELL, "end", 700)
    d.nota(380, "Els equips amb adreça fixa no surten a la taula: s'hi han d'afegir a mà o DAI els bloquejarà.")
    return d


def iot():
    d = Dibuix("segmentacio-iot", 420, "Un aparell del qual no et pots refiar, tancat en una xarxa",
        "Els dispositius IoT són en una VLAN pròpia. Poden arribar al broker, al DNS i al NTP, i a internet només cap al fabricant. No poden arribar a usuaris ni servidors. L'administració sí que hi pot entrar.")
    d.zona(28, 140, 210, 138, "VLAN IoT", "l")
    for x, t in ((82, "càmera"), (184, "sensor")): d._(f'<circle cx="{x}" cy="206" r="18" fill="{FONS}" stroke="{LILA}" stroke-width="2.4"/><circle cx="{x}" cy="206" r="6" fill="{LILA}"/>'); d.text(x, 246, t, 14, pes=600)
    d.mur(360, 208)
    for y, t, s, c, ok in ((88, "Broker, DNS i NTP interns", "el que necessiten per funcionar", "t", 1), (160, "Internet", "només el servidor del fabricant", "b", 1), (232, "Usuaris i servidors", "denegat i registrat", "v", 0)):
        col = C[c][0]; d.caixa(500, y - 28, 272, 56, C[c][1], col, 8, 1.7); d.text(516, y - 3, t, 15, col, "start", 700); d.text(516, y + 17, s, 13, anc="start"); d.linia([(374, 208 + (y - 208) * .15), (496, y)], col, 3, "" if ok else "6 4", True); (d.be if ok else d.creu)(436, (208 + y) / 2 + (0 if y != 232 else 4))
    d.linia([(242, 208), (346, 208)], LILA, 3, fletxa=True); d.pc(360, 300, TEAL); d.text(396, 306, "Administració", 14, TEAL, "start", 700); d.linia([(334, 300), (200, 300), (200, 282)], TEAL, 3, fletxa=True)
    d.nota(338, "Si entren a la càmera, no poden passar d'aquí. La connexió la comença sempre l'administració, mai l'aparell.", "Abans de comprar: fins quan rep actualitzacions? Es pot canviar la contrasenya? Funciona sense el núvol?")
    return d


def correu():
    d = Dibuix("spf-dkim-dmarc", 440, "Tres preguntes abans d'acceptar un correu",
        "SPF comprova si el servidor pot enviar en nom del domini. DKIM comprova que el missatge és signat i sencer. DMARC exigeix que almenys un dels dos coincideixi amb el domini que veu la persona i diu què fer si no.")
    for x, t, q, a, b, c in ((150, "SPF", "D'on ve?", "la IP és a la llista", "del domini tècnic?", "b"), (400, "DKIM", "Està sencer?", "la signatura és bona", "amb la clau del DNS?", "l")): d.caixa(x - 112, 64, 224, 122, C[c][1], C[c][0], 9, 1.8); d.text(x, 90, t, 18, C[c][0], pes=700); d.text(x, 114, q, 15, pes=700); d.text(x, 138, a, 14); d.text(x, 158, b, 14); d.linia([(x, 188), (x, 216)], C[c][0], 3, fletxa=True)
    d.caixa(38, 220, 474, 92, TARONJA_C, TARONJA, 9, 1.8); d.text(275, 246, "DMARC · Coincideix amb el que es veu?", 17, TARONJA, pes=700); d.text(275, 272, "N'hi ha prou que SPF o DKIM passi", 14); d.text(275, 293, "i que sigui el mateix domini del remitent visible", 14)
    d.linia([(514, 244), (566, 176)], TEAL, 3, fletxa=True); d.linia([(514, 288), (566, 288)], VERMELL, 3, fletxa=True); d.bloc(670, 148, 200, 62, "Sí: s'entrega", c="t", ple=True)
    d.caixa(570, 220, 200, 104, VERMELL_C, VERMELL, 9, 1.8); d.text(670, 243, "No: el que digui p=", 14, VERMELL, pes=700)
    for i, (p, s) in enumerate((("none", "només informa"), ("quarantine", "brossa"), ("reject", "es rebutja"))): d.text(582, 266 + i * 20, p, 13, anc="start", pes=700, mono=True); d.text(762, 266 + i * 20, s, 13, SUAU, "end")
    d.nota(340, "Un atacant pot tenir SPF correcte… del seu propi domini. Només DMARC mira el que veu la persona.", "Comença per p=none, llegeix els informes i puja-ho quan tots els enviaments legítims passin.", "Cap dels tres no diu si el contingut és cert.")
    return d


desa(laboratori, cadena_ca, acces_port, snooping, iot, correu)
