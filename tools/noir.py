#!/usr/bin/env python3
"""Part de noir, de gris et de clair des sites avec Stylus téléphone, sur un écran de Galaxy A54.

    uv run --with playwright --with pillow --with numpy tools/noir.py SITES.txt SORTIE.tsv [--style FICHIER] [--part I/N] [--pages P] [--photos DOSSIER]

SITES.txt : une adresse publique par ligne. Les images restent en mémoire, sauf --photos.
Colonnes : adresse, puis sans style et avec style : noir (0,0,0), presque noir (≤ 24), gris (≤ 96), clair, coût (0 à 100, 100 = écran blanc).
"""
import argparse
import asyncio
import io
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from apercu import A54, HELIUM, POLICES_TEL, css_pour, nom  # noqa: E402

# part de chaque sous-pixel dans la consommation d'un écran blanc, à remplacer par la mesure sur le téléphone
POIDS = np.array([0.29, 0.27, 0.44])
FONDS = """() => {
  const vus = new Map();
  for (const e of document.querySelectorAll('html, body, body *')) {
    const r = e.getBoundingClientRect();
    const l = Math.min(r.right, innerWidth) - Math.max(r.left, 0), h = Math.min(r.bottom, innerHeight) - Math.max(r.top, 0);
    if (l * h < innerWidth * innerHeight * 0.04 || l <= 0 || h <= 0) continue;
    const s = getComputedStyle(e), m = s.backgroundColor.match(/[\\d.]+/g);
    if (!m || (m.length > 3 && +m[3] < 0.3) || Math.max(+m[0], +m[1], +m[2]) <= 24) continue;
    const cle = e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + [...e.classList].slice(0, 2).map(c => '.' + c).join('') + ' ' + s.backgroundColor;
    vus.set(cle, Math.max(vus.get(cle) || 0, Math.round(100 * l * h / innerWidth / innerHeight)));
  }
  return [...vus].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([c, p]) => c + ' ' + p + ' %').join(' | ');
}"""


def parts(png):
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB").resize((206, 400), Image.NEAREST), dtype=float)
    m = a.max(axis=2)
    cout = 100 * float((((a / 255) ** 2.2) @ POIDS).mean())
    return [round(100 * float(x), 1) for x in ((m == 0).mean(), ((m > 0) & (m <= 24)).mean(), ((m > 24) & (m <= 96)).mean(), (m > 96).mean())] + [round(cout, 1)]


async def une(contexte, url, style, photos, attente):
    page = await contexte.new_page()
    try:
        r = await page.goto(url, wait_until="commit", timeout=20000)
        await page.wait_for_timeout(attente)
        sans = await page.screenshot(timeout=15000)
        await page.add_style_tag(content=css_pour(style, page.url) + POLICES_TEL)
        await page.wait_for_timeout(1200)
        avec = await page.screenshot(timeout=10000)
        texte = await page.evaluate("document.body ? document.body.innerText.length : 0")
        if photos:
            Image.open(io.BytesIO(avec)).convert("RGB").resize((412, 800)).save(photos / f"{nom(url)}.jpg", quality=70)
        return [url, r.status if r else 0, texte, *parts(sans), *parts(avec), await page.evaluate(FONDS)]
    except Exception as e:
        return [url, "RATÉ", re.sub(r"\s+", " ", str(e))[:90]]
    finally:
        await page.close()


async def main():
    a = argparse.ArgumentParser()
    a.add_argument("sites")
    a.add_argument("sortie")
    a.add_argument("--style", default=str(Path(__file__).resolve().parent.parent / "stylus-telephone.user.css"))
    a.add_argument("--part", default="0/1")
    a.add_argument("--pages", type=int, default=5)
    a.add_argument("--photos")
    a.add_argument("--attente", type=int, default=4000, help="millisecondes avant la première image")
    a.add_argument("--force",action="store_true", help="avec « Thème sombre pour les sites » du navigateur")
    args = a.parse_args()
    i, n = map(int, args.part.split("/"))
    urls = [u for u in Path(args.sites).read_text().split() if u.startswith("http")][i::n]
    photos = Path(args.photos) if args.photos else None
    if photos:
        photos.mkdir(parents=True, exist_ok=True)
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        force = ["--blink-settings=forceDarkModeEnabled=true", "--enable-features=WebContentsForceDark"] if args.force else []
        # sans carte graphique : sinon la capture attend les rendus Blender du PC fixe
        nav = await p.chromium.launch(executable_path=HELIUM, headless=True, args=["--disable-gpu", *force])
        contexte = await nav.new_context(**A54, color_scheme="dark", locale="fr-FR", bypass_csp=True)
        verrou = asyncio.Semaphore(args.pages)

        async def garde(u):
            async with verrou:
                return await une(contexte, u, args.style, photos, args.attente)
        with open(args.sortie, "w") as f:
            for t in asyncio.as_completed([garde(u) for u in urls]):
                f.write("\t".join(map(str, await t)) + "\n")
                f.flush()
        await nav.close()


if __name__ == "__main__":
    asyncio.run(main())
