#!/usr/bin/env python3
"""Résume la sortie de noir.py : python3 tools/noir-tri.py tout.tsv [autre.tsv]   (deux fichiers : avant puis après)"""
import sys


def lire(f):
    lignes = {}
    for l in open(f):
        c = l.rstrip("\n").split("\t")
        if len(c) >= 14:
            lignes[c[0]] = {"code": c[1], "texte": int(c[2]), "sans": list(map(float, c[3:8])), "avec": list(map(float, c[8:13])), "fonds": c[13]}
        else:
            lignes[c[0]] = {"code": "RATÉ", "raison": c[-1]}
    return lignes


a = lire(sys.argv[1])
bons = {u: d for u, d in a.items() if d["code"] == "200" and d["texte"] > 40}
print(f"{len(a)} adresses, {len(bons)} pages lues, {sum(d['code'] == 'RATÉ' for d in a.values())} ratées, "
      f"{len(a) - len(bons) - sum(d['code'] == 'RATÉ' for d in a.values())} refusées ou vides")
n = len(bons) or 1
for cle in ("sans", "avec"):
    m = [sum(d[cle][i] for d in bons.values()) / n for i in range(5)]
    print(f"{cle} style : noir {m[0]:.0f} %, presque noir {m[1]:.0f} %, gris {m[2]:.0f} %, clair {m[3]:.0f} %, coût {m[4]:.1f}")
if len(sys.argv) > 2:
    b = lire(sys.argv[2])
    for u, d in sorted(b.items(), key=lambda x: x[0]):
        if u in a and "avec" in d and "avec" in a[u]:
            print(f"{a[u]['avec'][4]:5.1f} -> {d['avec'][4]:5.1f}  noir {a[u]['avec'][0]:3.0f} -> {d['avec'][0]:3.0f} %  {u[:70]}  {d['fonds'][:160]}")
        elif "avec" not in d:
            print("RATÉ", u, d.get("raison", ""))
else:
    print("\ncoût avec le style, noir, presque noir, gris, clair")
    for u, d in sorted(bons.items(), key=lambda x: -x[1]["avec"][4]):
        s = d["avec"]
        if s[4] >= 4 or s[0] + s[1] < 70:
            print(f"{s[4]:5.1f}  {s[0]:3.0f} {s[1]:3.0f} {s[2]:3.0f} {s[3]:3.0f}  {u[:64]:64} {d['fonds'][:170]}")
