# C037 · Seguretat en sistemes, xarxes i serveis (ASIX2)

**🌐 Web dels apunts: <https://diegogonzalez48.github.io/C037-Seguretat-sistemes-xarxes-serveis/>**

Apunts de teoria del mòdul **C037 (MP21) Seguretat en sistemes, xarxes i serveis** del CFGS ASIX, perfil
professional en ciberseguretat, organitzats per activitats (A1–A8) i resultats d'aprenentatge (RA1–RA4).
És la part defensiva del perfil: el mòdul germà C038 ataca de manera controlada les defenses que es configuren aquí.

| Activitat | Tema | RA |
| --- | --- | --- |
| [A1](docs/a1-fonaments.md) | Fonaments: actualitzacions, bastionatge de base, autenticació i PKI | RA2, RA4 |
| [A2](docs/a2-mobils-iot.md) | Dispositius mòbils i IoT | RA1 |
| [A3](docs/a3-dns-web.md) | Seguretat del DNS i del servidor web | RA2 |
| [A4](docs/a4-commutador-wifi.md) | Seguretat del commutador, 802.1X i xarxa sense fils | RA4 |
| [A5](docs/a5-web.md) | Seguretat d'aplicacions web | RA3 |
| [A6](docs/a6-perimetre-vpn.md) | Encaminament, perímetre, VPN i denegació de servei | RA4 |
| [A7](docs/a7-ftp-correu.md) | Seguretat de la transferència de fitxers i del correu | RA2 |
| [A8](docs/a8-voip-pla.md) | Seguretat de la VoIP i pla de bastionatge | RA2 |

## Web

El web es genera amb [Zensical](https://zensical.org/) (successor de Material for MkDocs, que llegeix el mateix
`mkdocs.yml`) i es publica a GitHub Pages automàticament amb cada `push` a `main`.

Per activar-ho la primera vegada: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Treballar en local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
zensical serve          # http://127.0.0.1:8000
```

Les pàgines són fitxers Markdown a `docs/`; el menú es defineix a `mkdocs.yml`.

## Manteniment

El web és estàtic: el risc és a la cadena de construcció (Python, Zensical i les actions), no al servidor.
Aquest repositori comparteix la plantilla de manteniment amb MP07, MP08, MP14 i C038.

| Component | Versió fixada | Fi de suport |
| --- | --- | --- |
| Zensical (generador) | 0.1.8 (beta, MIT) | sense data; manté `mkdocs.yml` |
| Python (CI) | 3.14 | 31/10/2030 |
| Runner de GitHub Actions | `ubuntu-26.04` | 29/05/2031 |
| Actions (checkout, setup-python, pages) | fixades per SHA | Node 24: 30/04/2028 |

**Automàtic**

- Dependabot obre cada dilluns una PR agrupada si hi ha versions noves (amb 7 dies d'espera).
- El workflow *Auditoria de seguretat* passa `pip-audit` (PyPI i OSV) a cada *push*, PR i l'1 de cada mes, i revisa els enllaços externs.
- Cal tenir actives les alertes de Dependabot i el *secret scanning* amb *push protection* a *Settings → Advanced Security*.

**Revisions manuals**: cada setembre, fusionar les PR pendents i revisar aquesta taula; abans de l'octubre de
2030, passar a Python 3.15; abans del maig de 2031, canviar el runner a la següent LTS d'Ubuntu.

### Actualitzar les dependències a mà

```bash
pip install pip-tools
pip-compile --generate-hashes --strip-extras --allow-unsafe -o requirements.txt requirements.in
pip-compile --generate-hashes --strip-extras --allow-unsafe -o .github/audit/requirements.txt .github/audit/requirements.in
```

Els dibuixos són a `docs/assets/images/` i es generen amb `python3 eines/dibuixos/genera.py` (només biblioteca estàndard). No es retoquen a mà.

Contingut: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). Els textos oficials del currículum són de la Generalitat de Catalunya.
