#!/usr/bin/env python3
"""Flash blanc à l'ouverture des pages, filmé sur l'écran invisible d'un Helium jetable (fenêtre entière, pas seulement la page).

    python3 tools/flash.py EXT [--garder DOSSIER] [--attente 12] ADRESSE[,ADRESSE_2]...

EXT : extension faite par ~/claude/helium-maison/tools/styles-rapides.py, ou « rien ». Chaque site est ouvert dans un onglet neuf
(froid), puis sur sa deuxième adresse (suite), puis de nouveau dans un onglet neuf (chaud). Une image est blanche quand plus de la
moitié de la page dépasse 200 sur 255, claire au-dessus de 15 %. Débit : lancer derrière ~/claude/tools/dependances/doucement.
"""
import argparse, json, os, re, shutil, signal, subprocess, sys, tempfile, time, urllib.request

sys.path.insert(0, os.path.expanduser("~/pdfjs-custom/tools/banc-essai"))
from cdp import WS, Helium  # noqa: E402

a = argparse.ArgumentParser()
a.add_argument("ext")
a.add_argument("sites", nargs="+")
a.add_argument("--garder", help="dossier où ranger la pire image de chaque ouverture")
a.add_argument("--attente", type=float, default=12)
a.add_argument("--clic", action="append", default=[], help="sélecteur à cliquer une fois la page ouverte, filmé aussi : listes déroulantes, menus")
a.add_argument("--avec", action="append", default=[], help="autre extension à charger dans tous les cas")
a.add_argument("--sans-force", action="store_true", help="sans le fond sombre forcé d'Helium : ce que le style fait seul")
a.add_argument("--pieges", action="store_true", help="les ADRESSES sont des noms de domaine : pages piégées de flash_pages.py servies sous ces noms, sans réseau")
a = a.parse_args()
HAUT = 100
P, Q = 144, 80

tmp = tempfile.mkdtemp(prefix="flash-", dir=os.environ["XDG_RUNTIME_DIR"])
signal.signal(signal.SIGTERM, lambda *x: sys.exit(1))  # coupé par timeout : l'écran invisible se ferme aussi
conf = tmp + "/labwc"
os.makedirs(conf)
with open(conf + "/rc.xml", "w") as f:
    f.write("<labwc_config><core><decoration>client</decoration></core><windowRules><windowRule identifier='*'><action name='Maximize'/></windowRule></windowRules></labwc_config>")
env = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "DISPLAY", "XDG_CURRENT_DESKTOP", "KDE_FULL_SESSION")}
bureau = subprocess.Popen(["dbus-run-session", "--", "labwc", "-C", conf, "-s", f"sh -c 'echo $WAYLAND_DISPLAY > {tmp}/ecran'"], env={**env, "WLR_BACKENDS": "headless", "WLR_RENDERER": "pixman", "WLR_LIBINPUT_NO_DEVICES": "1"},
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
ecran = ""
for _ in range(100):
    time.sleep(.1)
    if os.path.exists(tmp + "/ecran") and (ecran := open(tmp + "/ecran").read().strip()):
        break
if not ecran:
    sys.exit("pas d'écran invisible")
env["WAYLAND_DISPLAY"] = ecran
os.environ.clear()
os.environ.update(env)


def filmer(fichier):
    return subprocess.Popen(["wf-recorder", "-D", "-y", "-f", fichier, "-c", "libx264rgb", "-p", "preset=ultrafast", "-p", "crf=12"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def lire(fichier):
    """[(instant, part de points clairs, moyenne)] ; la hauteur des barres d'Helium est coupée."""
    t = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "frame=pts_time", "-of", "csv=p=0", fichier], capture_output=True, text=True).stdout.split()
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", fichier, "-fps_mode", "passthrough", "-vf", f"crop=iw:ih-{HAUT}:0:{HAUT},scale={P}:{Q}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    r, pareil = [], None
    for i, x in enumerate(t):
        o = d[i * P * Q:(i + 1) * P * Q]
        if len(o) == P * Q and o != pareil:
            pareil = o
            r.append((float(x.strip(",")), sum(v > 200 for v in o) / len(o), sum(o) / len(o)))
    return r


def bilan(nom, fichier, fin):
    im = lire(fichier)
    if not im:
        print(f"  {nom:7} rien de filmé", flush=True)
        return
    durees = [b[0] - x[0] for x, b in zip(im, im[1:])] + [max(0, fin - im[-1][0])]
    dernier = im[-1][1]
    blanc = sum(d for x, d in zip(im, durees) if x[1] > .5)
    clair = sum(d for x, d in zip(im, durees) if x[1] > .15)
    pire = len(im) - 1 if nom.startswith("clic") else max(range(len(im)), key=lambda i: im[i][1])
    print(f"  {nom:7} {len(im):3} images, {sum(x[1] > .5 for x in im):3} blanches {blanc * 1000:5.0f} ms, {sum(x[1] > .15 for x in im):3} claires {clair * 1000:5.0f} ms, "
          f"pire {im[pire][1] * 100:3.0f} % à {im[pire][0]:.2f} s, à la fin {dernier * 100:3.0f} %", flush=True)
    total[0] += sum(x[1] > .5 for x in im); total[1] += blanc; total[2] += sum(x[1] > .15 for x in im); total[3] += clair
    if a.garder:
        os.makedirs(a.garder, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{im[pire][0]:.3f}", "-i", fichier, "-frames:v", "1", f"{a.garder}/{nom_site}-{nom}.webp"])


def ouvrir(url):
    r = urllib.request.Request(f"http://127.0.0.1:{h.port}/json/new?{url}", method="PUT")
    return json.loads(urllib.request.urlopen(r).read())


def attendre_page(onglet, t0):
    """Chargement fini plus une seconde, au plus --attente secondes."""
    time.sleep(1.2)
    try:
        w = WS(onglet["webSocketDebuggerUrl"])
        while time.time() - t0 < a.attente:
            if w.js("location.href !== 'about:blank' && document.readyState === 'complete'"):
                time.sleep(1)
                return
            time.sleep(.25)
    except Exception:
        time.sleep(max(0, a.attente - (time.time() - t0)))


total = [0, 0, 0, 0]
relais = os.environ.get("https_proxy")
plus = [f"--proxy-server={relais}"] if relais else []
if not a.sans_force:
    plus += ["--blink-settings=forceDarkModeEnabled=true", "--enable-features=WebContentsForceDark"]
if a.pieges:
    import flash_pages
    plus += ["--ignore-certificate-errors", f"--host-resolver-rules=MAP * 127.0.0.1:{flash_pages.servir(tmp)}"]
    a.sites = [f"https://{d}/{n}" for d in a.sites for n in flash_pages.CAS if not os.environ.get("CAS") or n in os.environ["CAS"].split()]
h = Helium(extensions=[os.path.abspath(x) for x in [a.ext, *a.avec] if x != "rien"],
           port=0, profil=tmp + "/p", visible=True,
           args=["--ozone-platform=wayland", "--mute-audio", "--force-dark-mode",
                 "--lang=fr-FR", "--accept-lang=fr-FR", "--disable-gpu", *plus])
try:
    time.sleep(8)  # uBlock range ses listes et recharge les onglets d'un profil neuf
    attendre_page(ouvrir("https://example.com/" + ("lent" if a.pieges else "")), time.time() + 20)
    for site in a.sites:
        un, _, deux = site.partition(",")
        nom_site = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^\w+://(www\.)?", "", un).lower())[:36].strip("-")
        print(un[:90], flush=True)
        onglet = None
        for nom, url in (("froid", un), ("suite", deux), ("chaud", "" if a.pieges else un)):
            if not url:
                continue
            f = f"{tmp}/{nom}.mkv"
            film = filmer(f)
            time.sleep(.6)
            t0 = time.time()
            if nom == "suite" and onglet:
                w = WS(onglet["webSocketDebuggerUrl"]); w.appel("Page.navigate", url=url)
            else:
                ancien, onglet = onglet, ouvrir(url)
                if ancien:
                    urllib.request.urlopen(f"http://127.0.0.1:{h.port}/json/close/{ancien['id']}").read()
            attendre_page(onglet, t0)
            film.send_signal(signal.SIGINT); film.wait(8)
            bilan(nom, f, time.time() - t0 + .6)
        for i, sel in enumerate(a.clic):
            w = WS(onglet["webSocketDebuggerUrl"])
            b = w.js(f"(() => {{ const e = document.querySelector({json.dumps(sel)}); if (!e) return null; e.scrollIntoView({{block: 'center'}}); const b = e.getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2] }})()")
            if not b:
                print("  absent :", sel)
                continue
            f = f"{tmp}/clic{i}.mkv"
            film = filmer(f)
            time.sleep(.6)
            for t in ("mousePressed", "mouseReleased"):
                w.appel("Input.dispatchMouseEvent", type=t, x=b[0], y=b[1], button="left", clickCount=1)
            time.sleep(1.5)
            film.send_signal(signal.SIGINT); film.wait(8)
            bilan(f"clic{i}", f, 2)
        try:
            print("  " + str(WS(onglet["webSocketDebuggerUrl"]).js("document.title + ' | ' + getComputedStyle(document.documentElement).getPropertyValue('--sm-texte')"))[:100], flush=True)
        except Exception as e:
            print("  ", repr(e)[:80])
        ouvrir("about:blank")
        urllib.request.urlopen(f"http://127.0.0.1:{h.port}/json/close/{onglet['id']}").read()
    print(f"TOTAL {a.ext} : {total[0]} images blanches, {total[1] * 1000:.0f} ms ; {total[2]} claires, {total[3] * 1000:.0f} ms", flush=True)
finally:
    h.fin()
    os.killpg(bureau.pid, signal.SIGTERM)
    bureau.wait(10)
    shutil.rmtree(tmp, ignore_errors=True)
