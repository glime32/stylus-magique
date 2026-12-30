#!/usr/bin/env python3
"""Même page, même instant, avant et après un morceau de CSS : ce qui change à l'écran, avec le fond sombre forcé d'Helium.

    python3 tools/avant-apres.py EXT MORCEAU.css DOSSIER URL...

EXT : extension faite par ~/claude/helium-maison/tools/styles-rapides.py. Images et animations sont figées. Écrit un montage
avant | après par page qui change, et la part de points changés. Débit : lancer derrière ~/claude/tools/dependances/doucement.
"""
import base64, io, json, os, re, shutil, sys, tempfile, time

sys.path.insert(0, os.path.expanduser("~/pdfjs-custom/tools/banc-essai"))
from cdp import Helium  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

ext, morceau, dossier, *urls = sys.argv[1:]
with open(morceau) as f:
    css = f.read()
os.makedirs(dossier, exist_ok=True)
tmp = tempfile.mkdtemp(prefix="avant-apres-")
relais = os.environ.get("https_proxy")
h = Helium(extensions=[os.path.abspath(ext)], port=0, profil=tmp + "/p", visible=True,
           args=["--headless=new", "--mute-audio", "--blink-settings=forceDarkModeEnabled=true", "--lang=fr-FR", "--accept-lang=fr-FR", "--window-size=1600,1000",
                 *([f"--proxy-server={relais}"] if relais else [])])
try:
    time.sleep(8)
    w = h.onglet()
    w.appel("Page.enable")
    w.appel("Page.setBypassCSP", enabled=True)
    photo = lambda: Image.open(io.BytesIO(base64.b64decode(w.appel("Page.captureScreenshot", format="png")["data"]))).convert("RGB")
    for url in urls:
        for _ in range(4):
            if not w.appel("Page.navigate", url=url).get("errorText"):
                break
            time.sleep(1)
        fin = time.time() + 12
        while time.time() < fin and not w.js("location.href !== 'about:blank' && document.readyState === 'complete' && document.body.innerText.length > 100"):
            time.sleep(.3)
        time.sleep(1.5)
        w.js("(() => { const s = document.createElement('style'); s.textContent = '*,*::before,*::after{animation-play-state:paused!important;transition:none!important}'; document.documentElement.append(s); const e = document.createElement('style'); e.id = 'z-essai'; document.documentElement.append(e) })()")
        for ecran in range(2):
            if ecran:
                w.js("scrollBy(0, innerHeight * .9)")
                time.sleep(1)
            avant = photo()
            w.js(f"document.getElementById('z-essai').textContent = {json.dumps(css)}")
            time.sleep(.3)
            agit = w.js("document.getElementById('z-essai').sheet?.cssRules.length || 0") and w.js("getComputedStyle(document.body).colorScheme")
            apres = photo()
            w.js("document.getElementById('z-essai').textContent = ''")
            time.sleep(.3)
            temoin = photo()
            fait = lambda x, y: ImageChops.difference(x, y).convert("L").point(lambda v: 255 if v > 12 else 0)
            # ce qui bouge tout seul entre deux photos sans le morceau ne compte pas
            seul = ImageChops.subtract(fait(avant, apres), fait(avant, temoin))
            part = sum(v > 0 for v in seul.resize((400, 250)).get_flattened_data()) / 1000
            nom = re.sub(r"[^a-z0-9]+", "-", url.split("//")[1].lower())[:40].strip("-")
            print(f"{part:6.2f} %  écran {ecran + 1}  {url[:70]}  {seul.getbbox() or ''}  corps {agit}  {(w.js('document.title') or '')[:40]}", flush=True)
            if part > .02:
                m = Image.new("RGB", (avant.width * 2 + 8, avant.height), "red")
                m.paste(avant, (0, 0)); m.paste(apres, (avant.width + 8, 0))
                m.save(f"{dossier}/{nom}-{ecran + 1}.webp", quality=80)
finally:
    h.fin()
    shutil.rmtree(tmp, ignore_errors=True)
