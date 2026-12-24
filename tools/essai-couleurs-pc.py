#!/usr/bin/env python3
"""L'extension couleurs-pc donne-t-elle la couleur du thème aux pages, sans recharger ? Puis avant / après sur les pages enregistrées.

    python3 tools/essai-couleurs-pc.py SORTIE [COMMIT]     sur le PC fixe, moins d'une minute

COMMIT : la version des styles d'avant (1.3.0 = ac841cb). Helium jetable, sans fenêtre, jamais son profil.
"""

import base64
import http.server
import json
import os
import shutil
import subprocess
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
from etude import CIBLE, ICI, lire  # noqa: E402

SORTIE = Path(sys.argv[1]).expanduser()
AVANT = sys.argv[2] if len(sys.argv) > 2 else "ac841cb"
SORTIE.mkdir(parents=True, exist_ok=True)
tmp = Path(tempfile.mkdtemp(prefix="couleurs-pc-", dir=os.environ["XDG_RUNTIME_DIR"]))
rates = 0

texte = CIBLE.read_text()
bloc = next(n for n in lire(texte, texte.index("==/UserStyle== */") + 17, len(texte)) if n.sorte == "bloc" and "url-prefix" in n.tete)
PAGE = f"""<!doctype html><style>{texte[bloc.ouvre + 1:bloc.fin - 1]}
#a {{ color: var(--sm-accent) }}</style><a id=a>accent</a>
<script>window.debut = getComputedStyle(document.getElementById("a")).color</script>""".encode()


class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE)

    def log_message(self, *a):
        pass


def dire(quoi, vu, voulu):
    global rates
    rates += vu != voulu
    print(f"{'OUI' if vu == voulu else 'NON'}  {quoi} : {vu}" + ("" if vu == voulu else f" au lieu de {voulu}"), flush=True)


def theme(couleur):
    (ext / "theme.css.neuf").write_text(f":root {{ --glime-accent: {couleur}; }}\n")
    (ext / "theme.css.neuf").replace(ext / "theme.css")


LAVANDE, ROUGE, BLEU = "rgb(183, 166, 242)", "rgb(255, 51, 68)", "rgb(76, 141, 255)"
ext = tmp / "couleurs-pc"
shutil.copytree(ICI / "couleurs-pc", ext, ignore=shutil.ignore_patterns("theme.css", "actif"))
serveur = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
threading.Thread(target=serveur.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{serveur.server_port}/"
h = Helium(extensions=[str(ext)], args=["--headless=new"], port=0, profil=str(tmp / "profil"), visible=True)
try:
    nav = h.onglet()

    def ouvrir():
        ident = nav.appel("Target.createTarget", url=url)["targetId"]
        time.sleep(1.5)
        return ident, WS(f"ws://127.0.0.1:{h.port}/devtools/page/{ident}")

    couleur = "getComputedStyle(document.getElementById('a')).color"
    id1, p1 = ouvrir()
    dire("sans theme.css", p1.js(couleur), LAVANDE)
    theme("#ff3344")
    id2, p2 = ouvrir()
    time.sleep(1)
    dire("page déjà ouverte, thème rouge", p1.js(couleur), ROUGE)
    id3, p3 = ouvrir()
    dire("page neuve, dès le début", p3.js("window.debut"), ROUGE)
    theme("#4c8dff")
    nav.appel("Target.activateTarget", targetId=id1)
    time.sleep(1.5)
    dire("rouge puis bleu, sans recharger", p3.js(couleur), BLEU)
    id4, p4 = ouvrir()
    dire("page neuve en bleu, dès le début", p4.js("window.debut"), BLEU)
    (ext / "theme.css").unlink()
    nav.appel("Target.activateTarget", targetId=id2)
    time.sleep(1.5)
    id5, p5 = ouvrir()
    dire("theme.css retiré, page neuve", p5.js("window.debut"), LAVANDE)
finally:
    h.fin()
    serveur.shutdown()

ancien = tmp / "ancien.user.css"
ancien.write_text(subprocess.run(["git", "show", f"{AVANT}:stylus-etude.user.css"], cwd=ICI, capture_output=True, text=True, check=True).stdout)
modele = (palette.ICI / "moteur/modeles/sites.css").read_text()
rouge = palette.remplir(modele, palette.palette("rouge", "oled"))
liens = rouge + ":root { --glime-lien: var(--glime-accent); }"
CAPTURES = Path.home() / "claude/point/captures"
h = Helium(args=["--headless=new", "--hide-scrollbars"], port=0, profil=str(tmp / "profil2"), visible=True)
try:
    p = h.onglet()
    p.appel("Emulation.setDeviceMetricsOverride", width=1280, height=800, deviceScaleFactor=1, mobile=False)
    p.appel("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark"}])

    def capture(css, nom):
        p.js("(c => { const f = new CSSStyleSheet(); f.replaceSync(c); document.adoptedStyleSheets = [f]; })(" + json.dumps(css) + ")")
        time.sleep(1)
        image = base64.b64decode(p.appel("Page.captureScreenshot", format="png")["data"])
        (SORTIE / f"{nom}.png").write_bytes(image)
        return image

    for page, site in (("amazon-accueil", "https://www.amazon.fr/"), ("amazon-recherche-lampe", "https://www.amazon.fr/s?k=lampe"),
                       ("wikipedia", "https://fr.wikipedia.org/wiki/Suite_(math%C3%A9matiques)")):
        p.appel("Page.navigate", url=site if page == "wikipedia" else (CAPTURES / f"{page}.mhtml").as_uri())
        time.sleep(4)
        neuf = css_pour(CIBLE, site)
        a, b = capture(css_pour(ancien, site), page + "-avant"), capture(neuf, page + "-apres")
        fichiers = [SORTIE / f"{page}-{x}.png" for x in ("avant", "apres")]
        r = subprocess.run(["magick", "compare", "-metric", "AE", *fichiers, "null:"], capture_output=True, text=True).stderr.split()
        dire(f"{page} ({p.js('document.querySelectorAll(`*`).length')} éléments), pixels différents", r[0] if r else "illisible", "0")
        r = capture(neuf + rouge, page + "-rouge")
        dire(f"{page}, le thème rouge change l'image", r != b, True)
        capture(neuf + liens, page + "-rouge-liens")
finally:
    h.fin()
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(rates > 0)
