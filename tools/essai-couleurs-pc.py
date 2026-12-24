#!/usr/bin/env python3
"""L'extension Nouvel onglet (theme-sites.js) donne-t-elle la couleur du thème aux pages, sans recharger ? Puis avant / après sur les pages enregistrées.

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


def attendre(page, code, voulu=None, delai=15):
    """La valeur dès qu'elle est celle voulue (ou présente), sinon la dernière vue : le PC peut être chargé."""
    fin = time.time() + delai
    while True:
        vu = page.js(code)
        if vu == voulu or voulu is None and vu or time.time() > fin:
            return vu
        time.sleep(0.2)


def ouvrir(adresse, pret):
    """Helium sans fenêtre laisse parfois un onglet neuf sur about:blank, même sans extension : on le rouvre."""
    for essai in range(6):
        ident = nav.appel("Target.createTarget", url=adresse)["targetId"]
        fin = time.time() + (4 if essai < 4 else 15)
        while time.time() < fin:
            time.sleep(0.4)
            page = WS(f"ws://127.0.0.1:{h.port}/devtools/page/{ident}")
            if page.js(f"location.href !== 'about:blank' && document.readyState === 'complete' && !!({pret})"):
                return ident, page
            page.s.close()
        nav.appel("Target.closeTarget", targetId=ident)
    sys.exit(f"RATÉ  {adresse} ne s'ouvre pas")


def theme(couleur):
    (ext / "neuf.css").write_text(f":root {{ --glime-accent: {couleur}; }}\n")
    (ext / "neuf.css").replace(ext / "theme-sites.css")


LAVANDE, ROUGE, BLEU = "rgb(183, 166, 242)", "rgb(255, 51, 68)", "rgb(76, 141, 255)"
ext = tmp / "nouvel-onglet"
shutil.copytree(Path(os.environ.get("EXTENSION", "~/extensions/nouvel-onglet")).expanduser(), ext, ignore=shutil.ignore_patterns(".git", "_metadata", "theme-*.css"))
serveur = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
threading.Thread(target=serveur.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{serveur.server_port}/"
h = Helium(extensions=[str(ext)], args=["--headless=new", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"], port=0, profil=str(tmp / "profil"), visible=True)
try:
    nav = h.onglet()

    couleur = "getComputedStyle(document.getElementById('a')).color"
    id1, p1 = ouvrir(url, "window.debut")
    dire("sans theme.css", p1.js(couleur), LAVANDE)
    theme("#ff3344")
    id2, p2 = ouvrir(url, "window.debut")
    dire("page déjà ouverte, thème rouge", attendre(p1, couleur, ROUGE), ROUGE)
    id3, p3 = ouvrir(url, "window.debut")
    dire("page neuve, dès le début", p3.js("window.debut"), ROUGE)
    theme("#4c8dff")
    nav.appel("Target.activateTarget", targetId=id1)
    dire("rouge puis bleu, sans recharger", attendre(p3, couleur, BLEU), BLEU)
    id4, p4 = ouvrir(url, "window.debut")
    dire("page neuve en bleu, dès le début", p4.js("window.debut"), BLEU)
    (ext / "theme-sites.css").unlink()
    nav.appel("Target.activateTarget", targetId=id2)
    time.sleep(3)
    id5, p5 = ouvrir(url, "window.debut")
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
    nav = h.onglet()
    RELEVE = """[...document.querySelectorAll("*")].map(e => { const c = getComputedStyle(e);
      return [c.color, c.backgroundColor, c.backgroundImage, c.borderTopColor, c.borderBottomColor, c.outlineColor, c.fill, c.boxShadow, c.textDecorationColor].join("|"); })"""

    for page, adresse, site in (("amazon-accueil", (CAPTURES / "amazon-accueil.mhtml").as_uri(), "https://www.amazon.fr/"),
                                ("amazon-recherche-lampe", (CAPTURES / "amazon-recherche-lampe.mhtml").as_uri(), "https://www.amazon.fr/s?k=lampe"),
                                *[(n, u, u) for n, u in (("wikipedia", "https://fr.wikipedia.org/wiki/Suite_(math%C3%A9matiques)"), ("python", "https://docs.python.org/fr/3/tutorial/controlflow.html"))]):
        ident, p = ouvrir(adresse, "document.querySelectorAll('a').length > 20")
        p.appel("Emulation.setDeviceMetricsOverride", width=1280, height=800, deviceScaleFactor=1, mobile=False)
        p.appel("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark"}, {"name": "prefers-reduced-motion", "value": "reduce"}])
        neuf = css_pour(CIBLE, site)
        releves = {}
        for nom, css in (("avant", css_pour(ancien, site)), ("apres", neuf), ("rouge", neuf + rouge), ("rouge-liens", neuf + liens)):
            # sans transition : une couleur en route ne doit pas passer pour un écart
            p.js("(c => { const f = new CSSStyleSheet(); f.replaceSync(c); document.adoptedStyleSheets = [f]; })(" + json.dumps(css + "*, *::before, *::after { transition: none !important; }") + ")")
            time.sleep(0.5)
            releves[nom] = p.js(RELEVE)
            (SORTIE / f"{page}-{nom}.png").write_bytes(base64.b64decode(p.appel("Page.captureScreenshot", format="png")["data"]))
        ecarts = lambda a, b: abs(len(releves[a]) - len(releves[b])) + sum(x != y for x, y in zip(releves[a], releves[b]))  # noqa: E731
        dire(f"{page}, {len(releves['apres'])} éléments, couleurs changées sans thème", ecarts("avant", "apres"), 0)
        n = ecarts("apres", "rouge")
        if page.startswith("amazon"):  # Étude n'y met aucun accent (AZ1a)
            print(f"     {page}, éléments qui changent en thème rouge : {n}")
        else:
            dire(f"{page}, des couleurs changent en thème rouge ({n})", n > 0, True)
        nav.appel("Target.closeTarget", targetId=ident)
finally:
    h.fin()
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(rates > 0)
