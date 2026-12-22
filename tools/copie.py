#!/usr/bin/env python3
"""Capture d'une page enregistrée (.mhtml) avec Stylus étude, comme si elle venait de son site.

    ~/.venvs/pw/bin/python tools/copie.py PAGE.mhtml https://www.site.fr/ SORTIE.png [autre.css…] [--sans] [--bas N] [--info X,Y…]
"""

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from apercu import CIBLE, HELIUM, css_pour  # noqa: E402

SOUS = """([x, y]) => {
  const l = [];
  for (let e = document.elementFromPoint(x, y), i = 0; e && i < 8; i++, e = e.parentElement) {
    const c = getComputedStyle(e);
    l.push(`   ${e.tagName.toLowerCase()}${e.id ? "#" + e.id : ""}.${String(e.className).trim().split(/\\s+/).slice(0, 4).join(".")}  fond ${c.backgroundColor} ${c.backgroundImage.slice(0, 30)}  texte ${c.color}`);
  }
  return `${x},${y}\\n` + l.join("\\n");
}"""

a = argparse.ArgumentParser()
a.add_argument("page")
a.add_argument("url")
a.add_argument("sortie")
a.add_argument("css", nargs="*")
a.add_argument("--sans", action="store_true", help="sans Stylus")
a.add_argument("--force", action="store_true", help="avec le fond sombre forcé d'Helium (enable-force-dark), comme chez lui")
a.add_argument("--clair", action="store_true", help="copie faite en clair : ses images sombres n'y sont pas")
a.add_argument("--bas", type=int, default=0)
a.add_argument("--info", nargs="*", default=[])
args = a.parse_args()

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as p:
    navigateur = p.chromium.launch(executable_path=HELIUM, headless=True, args=["--blink-settings=forceDarkModeEnabled=true"] if args.force else [])
    page = navigateur.new_page(viewport={"width": 1440, "height": 900}, color_scheme="light" if args.clair else "dark")
    page.goto(args.page if args.page.startswith("http") else Path(args.page).resolve().as_uri(), wait_until="commit", timeout=15000)
    page.wait_for_timeout(2000)
    css = "" if args.sans else css_pour(CIBLE, args.url)
    css += "\n".join(Path(f).read_text() for f in args.css)
    page.evaluate("c => { const f = new CSSStyleSheet(); f.replaceSync(c); document.adoptedStyleSheets = [f]; }", css)
    if args.bas:
        page.evaluate("y => scrollTo(0, y)", args.bas)
    page.wait_for_timeout(800)
    page.screenshot(path=args.sortie)
    for point in args.info:
        print(page.evaluate(SOUS, [int(v) for v in point.split(",")]))
    navigateur.close()
