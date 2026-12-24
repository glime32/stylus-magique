#!/usr/bin/env python3
"""Sites habillés par Étude qui ont changé d'adresse : le style ne s'y pose plus.

    python3 tools/adresses.py [SITE...]

Demande seulement les en-têtes de chaque accueil, un site à la fois avec une pause, et suit les redirections. Les adresses
viennent du style, jamais de l'historique. Startpage et DuckDuckGo refusent les robots : jamais demandés. Un site qui refuse
(403, 429) est listé « pas vérifié ». Une redirection faite en JavaScript ne se voit pas.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

STYLE = Path(__file__).resolve().parent.parent / "stylus-etude.user.css"
JAMAIS = ("startpage.com", "duckduckgo.com", "google.com", "google")
texte = STYLE.read_text()
connus = set(re.findall(r'domain\("([^"]+)"\)', texte)) | set(re.findall(r'url-prefix\("https://([^/"]+)', texte))


def dans(hote, domaines):
    return any(hote == d or hote.endswith("." + d) for d in domaines)


def demander(hote):
    r = subprocess.run(["curl", "-sIL", "--max-time", "12", "--max-redirs", "6", "-o", "/dev/null",
                        "-w", "%{http_code} %{url_effective}", f"https://{hote}/"], capture_output=True, text=True)
    code, _, url = r.stdout.partition(" ")
    return r.returncode, int(code or 0), url


sites = sys.argv[1:] or sorted(d for d in connus if not dans(d, JAMAIS))
bons = 0
for site in sites:
    err, code, url = demander(site)
    if err and not site.startswith("www."):
        time.sleep(1.5)
        err, code, url = demander("www." + site)
    hote = re.sub(r"^https?://([^/:?#]+).*", r"\1", url)
    if err or code == 0:
        print(f"sans réponse  {site} (curl {err})", flush=True)
    elif not dans(hote, {site}):
        print(f"{'ailleurs, habillé ' if dans(hote, connus) else 'PERDU'}  {site} -> {hote} ({code})", flush=True)
    elif code in (401, 403, 429, 503):
        print(f"pas vérifié   {site} ({code})", flush=True)
    else:
        bons += 1
    time.sleep(1.5)
print(f"{bons} sites sur {len(sites)} à la même adresse")
