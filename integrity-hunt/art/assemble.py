"""Assemblage des blocs en un master unique.

Pour chaque bloc listé : reprend blocNN.frag.svg (repère global), le découpe à son emprise
(clipPath), applique le tremblé « encre » au décor seulement (ink_wrap : les personnages du nouveau générateur restent nets), puis le grain papier sur l'ensemble.
Produit : master.svg, master.zones.json (toutes les zones, repère global) et previews/master.jpg.

Usage : python3 assemble.py            (régénère les blocs puis assemble)
        python3 assemble.py --no-build (assemble les fragments existants)
"""
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kit"))
from campus import BW, BH  # noqa
from kit import defs, paper_overlay, ink_wrap  # noqa

BLOCKS = os.path.join(HERE, "blocks")

if "--no-build" not in sys.argv:
    for script in sorted(glob.glob(os.path.join(BLOCKS, "bloc[0-9][0-9]_*.py"))):
        subprocess.run([sys.executable, script], check=True)

parts, clips, zones, emprises = [], [], {}, []
for zf in sorted(glob.glob(os.path.join(BLOCKS, "bloc[0-9][0-9].zones.json"))):
    meta = json.load(open(zf, encoding="utf-8"))
    x, y, w, h = meta["emprise"]
    emprises.append((x, y, w, h))
    n = meta["bloc"]
    frag = open(zf.replace(".zones.json", ".frag.svg"), encoding="utf-8").read()
    clips.append(f'<clipPath id="b{n}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
    parts.append(f'<g id="bloc{n}" clip-path="url(#b{n})">{ink_wrap(frag)}</g>')
    zones.update(meta["zones"])

W = max(x + w for x, y, w, h in emprises)
H = max(y + h for x, y, w, h in emprises)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
       + defs(seed=5) + "<defs>" + "".join(clips) + "</defs>"
       + "".join(parts) + paper_overlay(W, H) + "</svg>")
open(os.path.join(HERE, "master.svg"), "w", encoding="utf-8").write(svg)
json.dump({"taille": [W, H], "repere": "global (master)", "zones": zones},
          open(os.path.join(HERE, "master.zones.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"master {W}x{H}, {len(parts)} blocs, {len(zones)} zones, {len(svg)//1024} Ko")
subprocess.run(["node", os.path.join(HERE, "kit", "render.js"), os.path.join(HERE, "master.svg"),
                os.path.join(HERE, "previews", "master.jpg"), "1"], check=True)
