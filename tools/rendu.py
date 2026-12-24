#!/usr/bin/env python3
"""Coût et rendu des styles dans un Helium jetable sans écran, sur des pages fabriquées. PC fixe.

    python3 -I tools/rendu.py temps  EXT_AVANT EXT_APRES [HOTE...]    temps de style : chargement de 8000 éléments, puis 200 changements
    python3 -I tools/rendu.py pareil EXT_AVANT EXT_APRES [HOTE...]    même aspect ? styles calculés comparés un à un, sur des arbres au hasard
    python3 -I tools/rendu.py regles EXT HOTE SEUIL_MS                les règles les plus chères, seules, pour 20 changements

EXT : extension faite par ~/claude/helium-maison/tools/styles-rapides.py. HOTE : exemple.test (règles de tous les sites) par défaut.
« pareil » ne connaît que les classes de VOCABULAIRE : en ajouter pour un autre site.

À retenir : `[class*=x] *` ou `[class*=x] > *` fait recalculer toute la page à chaque changement de classe, même si rien ne
correspond. Une variable héritée et `@container style(--x: 1)` donnent le même résultat pour environ rien.
"""
import concurrent.futures, json, os, random, re, shutil, signal, statistics, subprocess, sys, tempfile, time

sys.path.insert(0, os.path.expanduser("~/pdfjs-custom/tools/banc-essai"))
from cdp import WS  # noqa: E402

HELIUM = os.environ.get("HELIUM", "/opt/helium-browser-bin/helium")
VOCABULAIRE = {'www.ameli.fr':(['div','span','p','button','a','svg','ul','input','progress','h2'],['','','a','b','Progress-x','my-meter','btn-x','a-Button','timeline','spinner','toolbar','icon'],[['role','progressbar'],['role','button'],['role','img'],['type','submit'],['role','tab']]),
'discord.com':(['div','li','a','h2','span'],['','a','privateChannels_1','name_2','name_3 b','linkTop_1','iconContainer_4','children_9','containerDefault_1','modeUnread_2','spin'],[['aria-label','Vocal x'],['aria-label','Voice'],['aria-label','Texte'],['role','progressbar']]),
'www.amazon.fr':(['div','span','img','a','p'],['','a','asin-1','x-Badge','dm-img','s-image','b','a-button','circular'],[['role','button'],['role','progressbar']]),
'www.startpage.com':(['div','a','span','button','p'],['','a','categories','vertical-link-web','vertical-link-video','vertical-link-news b','vertical-link-images','b'],[['role','progressbar'],['data-x','1']]),
'exemple.test':(['div','span','p','mat-spinner','mat-progress-bar','tp-yt-paper-spinner','x-ombre','svg'],['','','a','Spinner','loading-spin x','circular','b','SPIN'],[['role','progressbar']])}
PAGE = "<!doctype html><title>p</title><style>.on{color:red}</style><body>" + "".join(
    f"<div class='c{k%50} bloc'><h3>t</h3><a href=#{k}>lien</a><button class=btn>b</button><p class=t{k%9}><span>mot</span><input></p></div>" for k in range(1000))
CHANGER = """(async()=>{const d=[...document.querySelectorAll('.bloc')];for(let i=0;i<200;i++){const e=d[(i*37)%d.length];
 if(i%4==0)e.classList.toggle('on');else if(i%4==1)e.append(document.createElement('span'));else if(i%4==2)e.querySelector('span')?.remove();else document.body.classList.toggle('x'+i%3);
 getComputedStyle(e).color;document.body.offsetHeight}return 1})()"""
PAREIL = """(async()=>{
 let g=GRAINE; const PROPS=['animation-iteration-count','color','background-color','border-top-color','box-shadow','mix-blend-mode','order','margin-left','-webkit-text-fill-color','content','height','position','flex-grow'];const h=()=>(g=(g*1103515245+12345)&0x7fffffff)/0x7fffffff, pris=l=>l[Math.floor(h()*l.length)];
 const T=TAGS, C=CLASSES, AT=ATTRS;
 class O extends HTMLElement{constructor(){super();this.attachShadow({mode:'open'}).innerHTML='<div><i class=spin><b></b></i><slot></slot></div>'}}
 customElements.get('x-ombre')||customElements.define('x-ombre',O);
 const neuf=()=>{const e=document.createElement(pris(T));const c=pris(C);if(c)e.className=c;if(h()<.3){const[n,v]=pris(AT);e.setAttribute(n,v)}if(h()<.3)e.append('mot');return e};
 const cadres=[A,B].map(css=>{const f=document.createElement('iframe');document.body.append(f);const s=f.contentDocument.createElement('style');s.textContent=css+'@keyframes k{to{opacity:.5}} *,*::before{animation:k 9s infinite} *::before{content:"x"} .a{color:red!important;background:#123;order:7;mix-blend-mode:multiply} .b{border:1px solid lime;color:#abc} p{box-shadow:0 0 3px red}';f.contentDocument.head.append(s);return f});
 const lire=(f)=>{const w=f.contentWindow,r=[];const aller=n=>{for(const e of n.querySelectorAll('*')){if(e.localName=='style')continue;r.push(['','::before','::after'].map(p=>{const c=w.getComputedStyle(e,p);return PROPS.map(x=>c.getPropertyValue(x)).join('|')}).join('#'));if(e.shadowRoot)aller(e.shadowRoot)}};aller(f.contentDocument.body);return r};
 for(const f of cadres){const w=f.contentWindow;if(!w.customElements.get('x-ombre'))w.eval("class O extends HTMLElement{constructor(){super();this.attachShadow({mode:'open'}).innerHTML='<div><i class=spin><b></b></i><slot></slot></div>'}};customElements.define('x-ombre',O)")}
 const racine=document.createElement('div');racine.id='a-page';const tous=[racine];
 for(let i=0;i<250;i++){const e=neuf();pris(tous).append(e);tous.push(e)}
 for(const f of cadres)f.contentDocument.body.innerHTML=racine.outerHTML;
 const ex=[];let compares=0,ecarts=0;const vus=new Set();
 for(let t=0;t<30;t++){
  const [x,y]=cadres.map(lire);x.forEach((v,i)=>{compares++;if(v!==y[i]){ecarts++;if(ex.length<2){const e=[...cadres[0].contentDocument.body.querySelectorAll('*')].filter(e=>e.localName!='style')[i];const ch=[];for(let p=e;p&&p.localName!='body';p=p.parentElement)ch.push(p.localName+'.'+p.className+[...p.attributes].filter(a=>a.name!='class').map(a=>`[${a.name}=${a.value}]`).join(''));const va=v.split(/[|#]/),vb=y[i].split(/[|#]/);ex.push('t'+t+' '+ch.slice(0,7).join(' < ')+' vide='+(e.childNodes.length==0)+' :: '+va.map((z,k)=>z===vb[k]?'':PROPS[k%13]+(k/13|0)+': '+z+' -> '+vb[k]).filter(Boolean).join('; '))}}vus.add(v)});if(x.length!==y.length)ecarts+=1e6;
  const k=Math.floor(h()*250),j=Math.floor(h()*250),c=pris(C),q=h(),at=pris(AT);
  for(const f of cadres){const l=f.contentDocument.body.querySelectorAll('*');const e=l[k%l.length],u=l[j%l.length];
   if(q<.6)e.className=c;else if(q<.75){const[n,v]=at;e.getAttribute(n)===v?e.removeAttribute(n):e.setAttribute(n,v)}else if(q<.9&&!e.contains(u)&&!u.contains(e))u.append(e);else if(u.children.length==0)u.append('t');else e.textContent=''}
 }
 return [compares,ecarts,vus.size,ex]})()"""
REGLES = """(async()=>{const st=document.head.appendChild(document.createElement('style')),out=[],d=[...document.querySelectorAll('.bloc')];
const plat=(l,av)=>{for(const r of l){if(r.cssRules&&r.cssRules.length&&!r.selectorText)plat(r.cssRules,[av[0]+r.cssText.slice(0,r.cssText.indexOf('{')+1),'}'+av[1]]);else if(r.selectorText){// une partie par sélecteur
 out.push([av[0],r.selectorText,r.cssText.slice(r.cssText.indexOf(r.selectorText)+r.selectorText.length),av[1]])}}};
st.textContent=CSS;plat(st.sheet.cssRules,['','']);
const mes=()=>{getComputedStyle(document.body).color;document.body.offsetHeight;const t=performance.now();for(let i=0;i<20;i++){const e=d[(i*37)%d.length];
 if(i%4==0)e.classList.toggle('on');else if(i%4==1)e.append(document.createElement('span'));else if(i%4==2)e.querySelector('span')?.remove();else document.body.classList.toggle('x'+i%3);document.body.offsetHeight}return performance.now()-t};
const r=[];for(const o of out){st.textContent=o.join('');const m=Math.min(mes(),mes());if(m>SEUIL)r.push([m,o[1]])}st.textContent='';return [out.length,mes(),r]})()"""


def va(p,u):
    x=re.match(r"(\*|https?|file)://([^/]*)(/.*)",p); y=re.match(r"https://([^/]*)(/.*)",u); h=x[2]
    return x[1] in("*","https") and (h in("*",y[1]) or h.startswith("*.") and (y[1]==h[2:] or y[1].endswith(h[1:]))) and re.fullmatch(re.escape(x[3]).replace(r"\*",".*"),y[2])


def css(ext, hote):
    """Le CSS que l'extension pose sur https://HOTE/, dans l'ordre."""
    with open(ext + "/manifest.json") as f:
        entrees = json.load(f)["content_scripts"]
    u, morceaux = f"https://{hote}/", []
    for c in entrees:
        globs = c.get("include_globs")
        if (any(va(p, u) for p in c["matches"]) and not any(va(p, u) for p in c.get("exclude_matches", []))
                and (globs is None or any(re.fullmatch(re.escape(g).replace(r"\*", ".*"), u) for g in globs))):
            for nom in c["css"]:
                with open(f"{ext}/{nom}") as f:
                    morceaux.append(f.read())
    return "\n".join(morceaux)


class Helium:
    def __enter__(self):
        self.d = tempfile.mkdtemp(prefix="profil-rendu-")
        self.p = subprocess.Popen(
            ["nice", "-n", "19", HELIUM, "--headless=new", f"--user-data-dir={self.d}/p", "--remote-debugging-port=0", "--no-first-run",
             "--password-store=basic", "--mute-audio", "--disable-background-networking", "--test-type",
             "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        marque = self.d + "/p/DevToolsActivePort"
        while not (os.path.exists(marque) and open(marque).read().count("\n")):
            time.sleep(0.1)
        self.port, chemin = open(marque).read().split()
        self.nav = WS(f"ws://127.0.0.1:{self.port}{chemin}")
        return self

    def onglet(self):
        return WS(f"ws://127.0.0.1:{self.port}/devtools/page/" + self.nav.appel("Target.createTarget", url="about:blank")["targetId"])

    def __exit__(self, *x):
        os.kill(int(os.readlink(self.d + "/p/SingletonLock").rsplit("-", 1)[1]), signal.SIGTERM)
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            self.p.kill()
        shutil.rmtree(self.d, ignore_errors=True)


def js(w, code):
    r = w.appel("Runtime.evaluate", expression=code, returnByValue=True, awaitPromise=True)
    if "exceptionDetails" in r:
        sys.exit(json.dumps(r["exceptionDetails"])[:500])
    return r["result"].get("value")


def temps(style):
    with Helium() as h:
        w = h.onglet()
        w.appel("Performance.enable")
        duree = lambda: next(x["value"] for x in w.appel("Performance.getMetrics")["metrics"] if x["name"] == "RecalcStyleDuration") * 1000
        r = []
        for k in range(5):
            js(w, "document.documentElement.innerHTML='';document.body.offsetHeight")
            a = duree()
            js(w, "document.documentElement.innerHTML=" + json.dumps(f"<head><style>{style}</style></head>" + PAGE.split("<title>p</title>")[1]) + ";document.body.offsetHeight")
            b = duree()
            js(w, CHANGER)
            if k:
                r.append((b - a, duree() - b))
        return [statistics.median(x) for x in zip(*r)]


def pareil(avant, apres, hote):
    total, exemples = [0, 0, 0], []
    balises, classes, attributs = VOCABULAIRE[hote]
    with Helium() as h:
        for g in range(1, 9):
            code = PAREIL.replace("TAGS", json.dumps(balises)).replace("CLASSES", json.dumps(classes)).replace("ATTRS", json.dumps(attributs))
            v = js(h.onglet(), code.replace("GRAINE", str(g * 7919)).replace("[A,B]", json.dumps([css(avant, hote), css(apres, hote)])))
            total = [x + y for x, y in zip(total, v)]
            exemples += v[3]
    print(f"{hote:20} {total[0]} comparés, {total[1]} écart(s), {total[2]} styles différents rencontrés", flush=True)
    for e in exemples[:4]:
        print("   ", e[:500])
    return total[1]


quoi, *reste = sys.argv[1:] or sys.exit(__doc__)
if quoi == "regles":
    with Helium() as h:
        w = h.onglet()
        js(w, "document.documentElement.innerHTML=" + json.dumps(PAGE.split("<title>p</title>")[1]))
        n, nue, cheres = js(w, REGLES.replace("CSS;plat", json.dumps(css(*reste[:2])) + ";plat").replace("SEUIL", reste[2]))
    for ms, selecteur in sorted(cheres, reverse=True):
        print(f"{ms:7.1f} ms  {selecteur[:300]}")
    print(f"{n} règles, sans style {nue:.1f} ms")
    sys.exit()
avant, apres, *hotes = reste
hotes = hotes or ["exemple.test"]
if quoi == "pareil":
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        sys.exit(bool(sum(ex.map(lambda h: pareil(avant, apres, h), hotes))))
jeux = [("sans style", "")] + [(f"{h} {n}", css(e, h)) for h in hotes for n, e in (("avant", avant), ("après", apres))]
ordre = [j for _ in range(4) for j in random.sample(jeux, len(jeux))]
with concurrent.futures.ThreadPoolExecutor(4) as ex:
    mesures = list(ex.map(lambda j: (j[0], *temps(j[1])), ordre))
for nom, _ in jeux:
    c, m = (sorted(x[i] for x in mesures if x[0] == nom) for i in (1, 2))
    print(f"{nom:28} chargement {statistics.median(c):6.1f} ms ({c[0]:.1f} à {c[-1]:.1f}) | 200 changements {statistics.median(m):7.1f} ms ({m[0]:.1f} à {m[-1]:.1f})")
