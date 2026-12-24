#!/usr/bin/env python3
"""Dessine une page type avec les vraies couleurs d'Étude et du thème, sans navigateur : une image par choix.

    python3 tools/dessin-liens.py DOSSIER      a.png (liens blancs), b.png (liens colorés), c.png (aujourd'hui)
"""

import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path.home() / "claude/theme-sombre/tools")]
import palette  # noqa: E402

MODELE = (palette.ICI / "moteur/modeles/sites.css").read_text()
ETUDE = {"accent": "#b7a6f2", "lien": "#b7a6f2", "lien-trait": "#5c5379", "bouton": "#490067", "vu": "#8f86b5", "survol": "#17131f"}


def couleurs(ton, liens_colores):
    css = palette.remplir(MODELE, palette.palette(ton, "oled"))
    c = dict(re.findall(r"--glime-([\w-]+): ([^;]+);", css))
    if liens_colores:
        c["lien"] = c["accent"]
    return c


def mot(x, y, t, c, taille=22, plus=""):
    return f'<text x="{x}" y="{y}" font-size="{taille}" fill="{c}" {plus}>{t}</text>'


def page(x, y, titre, c, e=1):
    lien = lambda lx, ly, t, k="lien", l=0: (mot(lx, ly, t, c[k]) + f'<path d="M{lx} {ly + 7}h{l}" stroke="{c["lien-trait"]}" stroke-width="2"/>')  # noqa: E731
    return f"""<g transform="translate({x} {y}) scale({e})">
<rect width="720" height="520" rx="14" fill="#000" stroke="#262626" stroke-width="2"/>
{mot(32, 48, titre, "#8c8c8c", 20)}
{mot(32, 98, "Chapitre 3 : suites et séries", "#ededed", 32, 'font-weight="600"')}
{mot(32, 146, "Une suite croissante et majorée converge. Voir", "#c8c8c8")}
{lien(32, 182, "le cours complet", l=166)}
{mot(212, 182, "et", "#c8c8c8")}
{lien(244, 182, "les exercices corrigés", l=220)}
{lien(32, 218, "déjà ouvert : la fiche", "vu", 202)}
<rect x="32" y="248" width="656" height="54" rx="10" fill="{c['survol']}" stroke="{c['accent']}" stroke-width="2"/>
{mot(52, 283, "Ligne choisie ou survolée", "#c8c8c8")}
<rect x="32" y="326" width="400" height="54" rx="10" fill="#0a0a0c" stroke="{c['accent']}" stroke-width="2"/>
{mot(52, 361, "Champ où tu écris", "#c8c8c8")}<rect x="238" y="340" width="11" height="26" fill="#ff3b3b"/>
<rect x="32" y="410" width="210" height="58" rx="11" fill="{c['bouton']}"/>
{mot(137, 447, "Envoyer", "#fff", 22, 'text-anchor="middle" font-weight="600"')}
<rect x="262" y="410" width="170" height="58" rx="11" fill="#0f0f11" stroke="#3a3a40" stroke-width="2"/>
{mot(347, 447, "Annuler", "#c8c8c8", 22, 'text-anchor="middle"')}
</g>"""


def image(nom, choix):
    if choix == "c":
        corps = page(430, 40, "Tous les thèmes : lavande, comme aujourd'hui", ETUDE)
        petites = [(t, ETUDE) for t in ("rouge", "bleu", "blanc", "silver")]
    else:
        corps = page(430, 40, "Thème rouge", couleurs("rouge", choix == "b"))
        petites = [(t, couleurs(t, choix == "b")) for t in ("bleu", "blanc", "violet", "silver")]
    corps += "".join(page(40 + i * 382, 610, f"Thème {t}", c, .5) for i, (t, c) in enumerate(petites))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1590" height="910" font-family="Inter, sans-serif"><rect width="1590" height="910" fill="#0b0b0c"/>{corps}</svg>'
    subprocess.run(["rsvg-convert", "-o", str(nom)], input=svg.encode(), check=True)


dossier = Path(sys.argv[1]).expanduser()
dossier.mkdir(parents=True, exist_ok=True)
for choix in "abc":
    image(dossier / f"{choix}.png", choix)
