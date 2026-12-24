#!/usr/bin/env python3
"""Sans les couleurs du PC, les styles donnent-ils exactement les mêmes couleurs qu'avant ?

    python3 tools/meme-aspect.py [COMMIT]     compare à COMMIT (HEAD par défaut), sans navigateur

Chaque var() des couleurs est remplacé par sa valeur, avant et après, puis les règles sont comparées une à une.
Une égalité vaut pour toutes les pages : le navigateur reçoit les mêmes valeurs.
"""

import re
import subprocess
import sys

sys.dont_write_bytecode = True
from etude import ICI, lire, sans_theme, tout  # noqa: E402


def regles(texte):
    texte = sans_theme(texte)
    debut = texte.index("==/UserStyle== */") + 17
    noeuds = [d for d in tout(lire(texte, debut, len(texte))) if d.sorte == "decl"]
    jetons = {d.nom: d.valeur for d in noeuds if d.nom.startswith("--sm-") and d.parent.tete == ":root"}

    def valeur(v):
        while True:
            neuf = re.sub(r"var\((--sm-[\w-]+)(?:,[^()]*)?\)", lambda m: jetons.get(m[1], f"absent {m[1]}"), v)
            if neuf == v:
                return v
            v = neuf

    def chemin(d):
        p, n = [], d.parent
        while n is not None:
            p.append(n.tete)
            n = n.parent
        return " < ".join(p)
    return [(chemin(d), d.nom, valeur(d.valeur), d.important) for d in noeuds]


ref = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
rate = False
for nom in ("magique", "etude", "telephone"):
    f = f"stylus-{nom}.user.css"
    avant = regles(subprocess.run(["git", "show", f"{ref}:{f}"], cwd=ICI, capture_output=True, text=True, check=True).stdout)
    texte = (ICI / f).read_text()
    apres = regles(texte)
    ecarts = [(a, b) for a, b in zip(avant, apres) if a != b]
    pareil = not ecarts and len(avant) == len(apres)
    rate |= not pareil
    print(f"{'PAREIL' if pareil else 'DIFFÉRENT'}  {f} : {len(avant)} puis {len(apres)} déclarations, {len(ecarts)} écart(s), "
          f"{texte.count('var(--glime-')} endroits branchés sur le thème")
    for a, b in ecarts[:10]:
        print("   avant", *a, "\n   après", *b)
sys.exit(rate)
