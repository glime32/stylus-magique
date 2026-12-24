#!/usr/bin/env python3
"""Passage des anciens noms de variables aux nouveaux : les couleurs restent, et un site ne lit plus rien qui désigne quelqu'un.

    python3 tools/essai-noms.py EXTENSION_AVANT EXTENSION_APRES ETUDE_AVANT MOT     sur le PC fixe, moins d'une minute

L'extension est mise à jour sous Helium ouvert, comme en vrai. MOT : ce qu'aucun site ne doit pouvoir lire.
"""

import http.server
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.expanduser("~/pdfjs-custom/tools/banc-essai"), str(Path(__file__).resolve().parent),
                os.path.expanduser("~/claude/theme-sombre/tools")]
from cdp import WS, Helium  # noqa: E402
import palette  # noqa: E402
from apercu import css_pour  # noqa: E402
from etude import CIBLE  # noqa: E402

avant, apres, etude_avant = (Path(p).expanduser() for p in sys.argv[1:4])
mot = sys.argv[4].lower()
tmp = Path(tempfile.mkdtemp(prefix="noms-", dir=os.environ["XDG_RUNTIME_DIR"]))
SITE = "https://www.exemple.test/"
STYLES = {"/avant": css_pour(etude_avant, SITE), "/apres": css_pour(CIBLE, SITE), "/sans": ""}
rates = 0


class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(f"<!doctype html><style>{STYLES.get(self.path, '')}</style><p id=p>texte <a href=/x>lien</a> <button>bouton</button></p>".encode())

    def log_message(self, *a):
        pass


def dire(quoi, bon, vu=""):
    global rates
    rates += not bon
    print(f"{'OUI' if bon else 'NON'}  {quoi} {vu}", flush=True)


JETONS = ["--sm-violet", "--sm-violet-vif", "--sm-accent", "--sm-bleu-vif", "--sm-lien", "--sm-lien-trait", "--sm-lien-vu", "--sm-survol", "--sm-actif-fond", "--sm-nonlu-fond"]
COULEURS = "JSON.stringify(%s.map(n => { const e = document.createElement('i'); e.style.color = `var(${n})`; document.body.append(e); const c = getComputedStyle(e).color; e.remove(); return c; }))" % json.dumps(JETONS)
# tout ce qu'une page peut lire : noms de variables, code de la page, feuilles de style
LISIBLE = """(() => { const v = [...document.documentElement.computedStyleMap()].map(e => e[0]).filter(n => n.startsWith('--'));
  const f = [...document.styleSheets, ...document.adoptedStyleSheets].flatMap(s => { try { return [...s.cssRules].map(r => r.cssText) } catch { return [] } });
  return JSON.stringify([v, document.documentElement.outerHTML + f.join('')]) })()"""


def noms(page):
    v, texte = json.loads(page.js(LISIBLE))
    return [n for n in v if mot in n.lower()], mot in texte.lower(), sum(n.startswith("--pc-") for n in v)


def ouvrir(chemin):
    for _ in range(6):
        ident = nav.appel("Target.createTarget", url=url + chemin)["targetId"]
        fin = time.time() + 5
        while time.time() < fin:
            time.sleep(.3)
            page = WS(f"ws://127.0.0.1:{h.port}/devtools/page/{ident}")
            if page.js("location.href !== 'about:blank' && document.readyState === 'complete' && !!document.getElementById('p')"):
                return page
            page.s.close()
        nav.appel("Target.closeTarget", targetId=ident)
    sys.exit(f"RATÉ  {chemin} ne s'ouvre pas")


rouge = palette.palette("rouge", "oled")
neuf = palette.remplir((palette.ICI / "moteur/modeles/sites.css").read_text(), rouge)
ancien = re.sub(r"/\* Passage.*", "", neuf, flags=re.S).replace("--pc-", f"--{mot}-")
ext = tmp / "nouvel-onglet"
shutil.copytree(avant, ext, ignore=shutil.ignore_patterns(".git", "_metadata", "theme-*.css"))
(ext / "theme-sites.css").write_text(ancien)
serveur = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
threading.Thread(target=serveur.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{serveur.server_port}"
h = Helium(extensions=[str(ext)], args=["--headless=new", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"], port=0, profil=str(tmp / "profil"), visible=True)
try:
    nav = h.onglet()
    # sans le mode développeur, Helium éteint l'extension au lieu de la recharger
    ident = nav.appel("Target.createTarget", url="chrome://extensions")["targetId"]
    time.sleep(2)
    WS(f"ws://127.0.0.1:{h.port}/devtools/page/{ident}").js("chrome.developerPrivate.updateProfileConfiguration({inDeveloperMode: true})", True)
    ouvrir("/avant")
    time.sleep(2)
    vieille = ouvrir("/avant")
    voulu = vieille.js(COULEURS)
    dire("avant : le site lit bien le mot (l'essai mesure quelque chose)", bool(noms(vieille)[0]), noms(vieille)[0][:2])
    dire("avant : les couleurs du thème sont là", "rgb(255, 51, 68)" in voulu)

    shutil.copytree(apres, ext, ignore=shutil.ignore_patterns(".git", "_metadata", "theme-*.css"), dirs_exist_ok=True)
    (ext / "theme-sites.css").write_text(neuf)
    sw = next(c for c in h.cibles() if c["type"] == "service_worker" and "fond.js" in c["url"])
    WS(sw["webSocketDebuggerUrl"]).envoyer({"id": 1, "method": "Runtime.evaluate", "params": {"expression": "chrome.runtime.reload()"}})
    perdues = 0
    fin = time.time() + 8
    while time.time() < fin:
        perdues += vieille.js(COULEURS) != voulu
        time.sleep(.05)
    dire("page ouverte pendant la mise à jour : couleurs jamais perdues", perdues == 0, f"({perdues} relevés)")
    v, _, pc = noms(vieille)
    dire("page ouverte : les nouveaux noms sont arrivés", pc > 0)
    print(f"     page ouverte avant, pas rechargée : {len(v)} anciens noms encore là, le navigateur ne sait pas les retirer")
    for chemin, nom in (("/avant", "Étude d'avant, page neuve"), ("/apres", "Étude neuve, page neuve")):
        p = ouvrir(chemin)
        vu = p.js(COULEURS)
        dire(f"{nom} : mêmes couleurs", vu == voulu, "" if vu == voulu else [(j, a, b) for j, a, b in zip(JETONS, json.loads(voulu), json.loads(vu)) if a != b])
        v, texte, _ = noms(p)
        dire(f"{nom} : rien dans les variables", not v, v[:3])
        if chemin == "/apres":
            dire(f"{nom} : rien dans la page ni les styles", not texte)
    v, texte, _ = noms(ouvrir("/sans"))
    dire("site sans style : rien", not v and not texte)
finally:
    h.fin()
    serveur.shutdown()
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(rates > 0)
