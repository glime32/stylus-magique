#!/usr/bin/env python3
"""Mesures avec le vrai Stylus et Stylus étude, dans un Helium jetable et un écran invisible.

    essai.sh ~/Projets/stylus-magique/tools/mesures.py flash URL…      images claires pendant le chargement
    essai.sh ~/Projets/stylus-magique/tools/mesures.py ouverture URL SELECTEUR [TOURS]   temps avec et sans le style

essai.sh est dans ~/pdfjs-custom/tools/banc-essai.
"""
import base64
import glob
import io
import os
import sys
import time

sys.path.insert(0, os.path.expanduser("~/pdfjs-custom/tools/banc-essai"))
from cdp import WS, Helium, json, shutil, tempfile, urllib  # noqa: E402

STYLUS = "clngdbkpkpeebahjckkjfobafhncgmne"
ETUDE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stylus-etude.user.css")
dossier = max(glob.glob(os.path.expanduser(f"~/.config/net.imput.helium/Default/Extensions/{STYLUS}/*/")), key=os.path.getmtime)
quoi, args = sys.argv[1], sys.argv[2:]
tmp = tempfile.mkdtemp(prefix="stylus-", dir=os.environ["XDG_RUNTIME_DIR"])
h = Helium(extensions=[dossier.rstrip("/")], port=9581, profil=tmp + "/profil",
           args=["--blink-settings=forceDarkModeEnabled=true", "--enable-features=WebContentsForceDark"])


def neuf(url):
    r = urllib.request.Request(f"http://127.0.0.1:9581/json/new?{url}", method="PUT")
    return WS(json.loads(urllib.request.urlopen(r).read())["webSocketDebuggerUrl"])


def activer(oui):
    return gestion.js(f"API.styles.getAll().then(l => Promise.all(l.map(s => API.styles.toggle ? API.styles.toggle(s.id, {str(oui).lower()}) : API.styles.save({{id: s.id, enabled: {str(oui).lower()}}})))).then(l => l.length)", True)


try:
    time.sleep(3)
    ident = next(t["url"].split("/")[2] for t in h.cibles() if t["url"].startswith("chrome-extension:") and "blockjmk" not in t["url"])
    gestion = neuf(f"chrome-extension://{ident}/manage.html")
    time.sleep(2)
    with open(ETUDE) as f:
        source = f.read()
    r = gestion.js(f"API.usercss.install({{sourceCode: {json.dumps(source)}}}).then(s => (s.style || s).name + ' ' + (s.style || s).enabled, e => 'RATÉ ' + e)", True)
    print("style posé :", r, flush=True)
    page = h.onglet()
    page = neuf("about:blank")
    page.appel("Page.enable")
    page.appel("Page.bringToFront")
    if quoi == "flash":
        from PIL import Image
        for oui in (False, True):
            activer(oui)
            for url in args:
                page.appel("Page.navigate", url="about:blank")
                time.sleep(0.5)
                page.evenements.clear()
                page.appel("Page.startScreencast", format="jpeg", quality=40, maxWidth=320, maxHeight=200, everyNthFrame=1)
                page.appel("Page.navigate", url=url)
                fin, images, t0 = time.time() + 6, [], time.time()
                while time.time() < fin:
                    page.js("1")
                    for e in [e for e in page.evenements if e.get("method") == "Page.screencastFrame"]:
                        page.evenements.remove(e)
                        page.appel("Page.screencastFrameAck", sessionId=e["params"]["sessionId"])
                        im = Image.open(io.BytesIO(base64.b64decode(e["params"]["data"]))).convert("L")
                        octets = im.tobytes()
                        images.append((e["params"]["metadata"]["timestamp"], sum(octets) / len(octets), sum(o > 200 for o in octets) / len(octets)))
                    time.sleep(0.02)
                page.appel("Page.stopScreencast")
                claires = [i for i in images if i[2] > 0.5]
                duree = 0
                for a, b in zip(images, images[1:]):
                    duree += (b[0] - a[0]) if a[2] > 0.5 else 0
                print(f"{'avec' if oui else 'sans'}  {url[:48]:48} {len(images):3} images, {len(claires):2} blanches, {duree * 1000:5.0f} ms, clarté max {max((i[1] for i in images), default=0):.0f}/255, fin {images[-1][1] if images else 0:.0f}", flush=True)
    else:
        url, sel, tours = args[0], args[1], int(args[2]) if len(args) > 2 else 3
        page.appel("Page.addScriptToEvaluateOnNewDocument", source="""window.gel = []; try { new PerformanceObserver(l => l.getEntries().forEach(e => gel.push(e.duration))).observe({type: 'long-animation-frame', buffered: true}) } catch {}""")
        for tour in range(tours):
            for oui in ((False, True), (True, False))[tour % 2]:
                activer(oui)
                page.appel("Page.navigate", url="about:blank")
                time.sleep(0.6)
                page.appel("Page.navigate", url=url)
                t0, vu = time.time(), None
                while time.time() - t0 < 30:
                    n = page.js(f"document.querySelectorAll({json.dumps(sel)}).length")
                    if n:
                        vu = time.time() - t0
                        break
                    time.sleep(0.02)
                time.sleep(2.5)
                e = page.js(f"[document.querySelectorAll({json.dumps(sel)}).length, gel.length, Math.round(gel.reduce((a, b) => a + b, 0)), Math.round(Math.max(0, ...gel)), Math.round(performance.getEntriesByType('navigation')[0].responseEnd)]")
                print(f"tour {tour + 1} {'avec' if oui else 'sans'} : premiers éléments {vu and round(vu, 2)} s, {e[0]} éléments, page figée {e[2]} ms en {e[1]} fois (pire {e[3]}), réponse du serveur {e[4]} ms", flush=True)
finally:
    h.fin()
    shutil.rmtree(tmp, ignore_errors=True)
