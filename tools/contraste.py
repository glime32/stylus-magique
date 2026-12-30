#!/usr/bin/env python3
"""Textes illisibles sur de vrais sites, mesurés au pixel dans un Helium jetable sans écran, avec le fond sombre forcé d'Helium.

    python3 tools/contraste.py EXT [--seuil 4.5] [--clairs] [--sans-images] [--photo DOSSIER] [--voir TEXTE] [--css FICHIER] URL...

EXT : extension faite par ~/claude/helium-maison/tools/styles-rapides.py (« rien » : sans style). Les couleurs calculées ne
disent rien du fond forcé : la page est photographiée avec puis sans son texte, et chaque texte est comparé à son propre fond.
--clairs : seulement les fonds clairs. --voir : contraste et ancêtres des textes qui contiennent TEXTE. Une page à la fois, débit bridé.
"""
import argparse, base64, io, json, os, re, shutil, sys, tempfile, time

sys.path.insert(0, os.path.expanduser("~/pdfjs-custom/tools/banc-essai"))
from cdp import Helium  # noqa: E402
from PIL import Image  # noqa: E402

a = argparse.ArgumentParser()
a.add_argument("ext")
a.add_argument("urls", nargs="+")
a.add_argument("--seuil", type=float, default=4.5)
a.add_argument("--clairs", action="store_true")
a.add_argument("--sans-images", action="store_true")
a.add_argument("--photo")
a.add_argument("--voir")
a.add_argument("--css", help="CSS ajouté à la page, pour essayer une correction")
a.add_argument("--ecrans", type=int, default=2)
a.add_argument("--clic", help="sélecteur à cliquer avant de mesurer")
a = a.parse_args()

TEXTES = """(() => { const r = [], m = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n, k = 0;
while ((n = m.nextNode())) { const t = n.data.trim(), e = n.parentElement; if (!t || /^(script|style|noscript)$/i.test(e.localName)) continue;
  const s = getComputedStyle(e); if (s.visibility !== 'visible' || +s.opacity < .1) continue;
  const g = document.createRange(); g.selectNodeContents(n); const b = g.getClientRects()[0]; if (!b || b.width < 6 || b.height < 6 || b.top < 0 || b.left < 0 || b.bottom > innerHeight || b.right > innerWidth) continue;
  const d = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); if (!d || !(d === e || e.contains(d) || d.contains(e) || e.parentElement?.parentElement?.contains(d))) continue;
  const nom = (x) => x.localName + (x.id ? '#' + x.id : '') + [...x.classList].slice(0, 4).map((c) => '.' + c).join('');
  const ch = []; for (let p = e; p && ch.length < 12; p = p.parentElement) { const c = getComputedStyle(p); ch.push(nom(p) + ' [' + c.backgroundColor + (c.backgroundImage === 'none' ? '' : ' ' + c.backgroundImage.slice(0, 90)) + ']'); }
  r.push({ t: t.slice(0, 60), b: [b.x, b.y, b.width, b.height], ch, c: s.color }) }
return r })()"""
CACHER = "(() => { const s = document.createElement('style'); s.id = 'z-cache'; s.textContent = '*, *::before, *::after, *::placeholder { color: transparent !important; -webkit-text-fill-color: transparent !important; text-shadow: none !important; text-decoration-color: transparent !important; transition: none !important; }'; document.documentElement.append(s) })()"


def lum(p):
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return sum(k * f(v / 255) for k, v in zip((.2126, .7152, .0722), p))


def contraste(x, y):
    x, y = sorted((lum(x), lum(y)), reverse=True)
    return (x + .05) / (y + .05)


def photo(w):
    return Image.open(io.BytesIO(base64.b64decode(w.appel("Page.captureScreenshot", format="png")["data"]))).convert("RGB")


tmp = tempfile.mkdtemp(prefix="contraste-")
h = Helium(extensions=[] if a.ext == "rien" else [os.path.abspath(a.ext)], port=0, profil=tmp + "/p", visible=True,
           args=["--headless=new", "--mute-audio", "--blink-settings=forceDarkModeEnabled=true", "--lang=fr-FR", "--accept-lang=fr-FR", "--window-size=1800,1050"])
try:
    time.sleep(9)  # uBlock recharge les onglets d'un profil neuf
    w = h.onglet()
    w.appel("Page.enable")
    w.appel("Page.setBypassCSP", enabled=True)  # un site qui refuse notre style faisait compter tous ses textes à 1,00
    w.appel("Network.enable")
    w.appel("Network.emulateNetworkConditions", offline=False, latency=0, downloadThroughput=1_000_000, uploadThroughput=200_000)
    if a.sans_images:
        w.appel("Network.setBlockedURLs", urls=["*.jpg*", "*.jpeg*", "*.png*", "*.webp*", "*.avif*", "*.gif*", "*.mp4*", "*.webm*", "*.woff*", "*.m3u8*"])
    for url in a.urls:
        for _ in range(4):  # uBlock coupe parfois la première ouverture
            time.sleep(.7)
            if not w.appel("Page.navigate", url=url).get("errorText"):
                break
        fin = time.time() + 30
        while time.time() < fin:
            time.sleep(.5)
            try:
                if w.js("location.href !== 'about:blank' && document.readyState === 'complete' && document.body.innerText.length > 100"):
                    break
            except Exception:
                pass
        time.sleep(2.5)
        w.evenements.clear()
        if a.clic:
            w.js(f"document.querySelector({json.dumps(a.clic)})?.click()")
            time.sleep(9)
        if a.css:
            with open(a.css) as f:
                w.js(f"(() => {{ const s = document.createElement('style'); s.textContent = {json.dumps(f.read())}; document.documentElement.append(s) }})()")
        vus, total = {}, 0
        for ecran in range(a.ecrans):
            if a.voir and not ecran:
                w.js(f"[...document.querySelectorAll('body *')].filter(e => !e.children.length && e.textContent.includes({json.dumps(a.voir)}) && e.getClientRects().length)[0]?.scrollIntoView({{block: 'center'}})")
            elif ecran:
                w.js("scrollBy(0, innerHeight * .9)")
            time.sleep(.8)
            l = w.js(TEXTES) or []
            avec = photo(w)
            if a.photo:
                avec.save(f"{a.photo}/{re.sub(r'[^a-z0-9]+', '-', url.split('//')[1].lower())[:40]}-{ecran}.webp", quality=80)
            w.js(CACHER)
            time.sleep(.25)
            sans = photo(w)
            w.js("document.getElementById('z-cache')?.remove()")
            for x in l:
                g, ht, la, ha = (int(v) for v in x["b"])
                cadre = (g, ht, min(g + la + 1, avec.width), min(ht + ha + 1, avec.height))
                p, q = list(avec.crop(cadre).get_flattened_data()), list(sans.crop(cadre).get_flattened_data())
                ecarts = sorted(((sum(abs(i - j) for i, j in zip(m, n)), m, n) for m, n in zip(p, q)), reverse=True)[:max(3, len(p) // 60)]
                total += 1
                if not ecarts or ecarts[0][0] < 12:
                    c, fond, encre = 1.0, sorted(q, key=lum)[len(q) // 2], None
                else:
                    _, encre, fond = ecarts[len(ecarts) // 2]
                    c = contraste(encre, fond)
                if a.voir:
                    if a.voir in x["t"] and x["t"] not in vus:
                        vus[x["t"]] = 1
                        print(f"  {c:5.2f}  texte {encre} sur {fond}  « {x['t']} »  calculé {x['c']}\n        " + "\n        ".join(x["ch"]))
                elif c < a.seuil and not (a.clairs and lum(fond) < .3):
                    cle = x["ch"][0].split(" [")[0]
                    if cle not in vus:
                        vus[cle] = 1
                        print(f"  {c:5.2f}  texte {encre} sur {fond}  « {x['t'][:40]} »  " + " < ".join(x["ch"][:3])[:330])
        print(f"{url[:80]} : {total} textes, {len(vus)} {'trouvés' if a.voir else 'sous ' + str(a.seuil)} | {(w.js('document.title') or '')[:50]}", flush=True)
finally:
    h.fin()
    shutil.rmtree(tmp, ignore_errors=True)
