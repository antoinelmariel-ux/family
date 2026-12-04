"""Planche des deux personnages « dessinés » (kit/toon.py) : le corrupteur et l'acheteuse de la situation 01.

Produit characters/duo.svg : têtes en trois expressions, le duo en pied (scène 01), et le duo à la taille
qu'il aurait dans le master, à côté des personnages de l'ancien générateur (kit/kit.py).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from toon import Canvas, corrupter_head, buyer_head, corrupter_full, buyer_full, f  # noqa: E402
import campus  # noqa: E402
import kit  # noqa: E402

W, H = 1900, 1560
FONT = 'font-family="Georgia, serif" fill="#231c19"'
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
     kit.defs(), f'<rect width="{W}" height="{H}" fill="#e9eef2"/>',
     f'<text x="40" y="58" font-size="34" font-weight="bold" {FONT}>Deux personnages dessinés à la main (méthode du pen)</text>',
     f'<text x="40" y="92" font-size="19" {FONT}>Le corrupteur (fournisseur) et l\'acheteuse — situation 01. Aucun filtre de tremblé, contours ouverts, traits à épaisseur variable.</text>']


def put(fn, expr, x, y, s, mirror=False, prefix="p"):
    cv = Canvas(prefix)
    g = fn(cv, expr)
    m = f" translate(100,0) scale(-1,1)" if mirror else ""
    return f'<defs>{"".join(cv.defs)}</defs><g transform="translate({f(x)},{f(y)}) scale({f(s)}){m}">{g}</g>'


# têtes, trois expressions chacune
for i, e in enumerate(["rusé", "sourire", "surpris"]):
    o.append(put(corrupter_head, e, 40 + i * 215, 120, 2.0, prefix=f"hc{i}"))
    o.append(f'<text x="{140 + i * 215}" y="365" font-size="17" text-anchor="middle" {FONT}>{e}</text>')
for i, e in enumerate(["calme", "inquiet", "surpris"]):
    o.append(put(buyer_head, e, 40 + i * 215, 380, 2.0, prefix=f"hb{i}"))
    o.append(f'<text x="{140 + i * 215}" y="625" font-size="17" text-anchor="middle" {FONT}>{e}</text>')

# le duo en pied : il tend le cadeau, elle sursaute
o.append(f'<rect x="700" y="120" width="1160" height="870" rx="18" fill="#d6dee6"/>')
o.append(f'<ellipse cx="960" cy="960" rx="120" ry="12" fill="#000" opacity="0.12"/><ellipse cx="1480" cy="960" rx="110" ry="12" fill="#000" opacity="0.12"/>')
o.append(put(corrupter_full, "rusé", 830, 70, 2.6, prefix="fc"))
o.append(put(buyer_full, "surpris", 1350, 120, 2.6, mirror=True, prefix="fb"))

# à la taille du master : nouveaux à gauche, ancien générateur à droite
o.append(f'<text x="40" y="1060" font-size="24" font-weight="bold" {FONT}>À la taille du master (personnage ≈ 180 px de haut)</text>')
o.append(f'<rect x="40" y="1080" width="1820" height="440" rx="14" fill="#d8b583"/>')
o.append(put(corrupter_full, "rusé", 120, 1180, 0.53, prefix="sc"))
o.append(put(buyer_full, "surpris", 250, 1190, 0.53, mirror=True, prefix="sb"))
o.append(f'<text x="210" y="1500" font-size="18" text-anchor="middle" {FONT}>Méthode du pen</text>')
old_c = campus.corrupter("fournisseur", arms="offer_low", expr="sly")
old_b = kit.Person(15, hair="bun", hair_color=kit.HAIR["noir"], skin=kit.SKIN[3], top="#d9a03f", badge="#3d5a80",
                   arms="shrug", expr="surprised", look=-1, glasses="#c8553d")
o.append('<g filter="url(#ink)">' + old_c.render(560, 1370, 1, 1.2) + old_b.render(690, 1370, -1, 1.2) + "</g>")
o.append(f'<text x="625" y="1500" font-size="18" text-anchor="middle" {FONT}>Ancien générateur (avec tremblé)</text>')
o.append(put(corrupter_full, "rusé", 950, 1110, 1.0, prefix="mc"))
o.append(put(buyer_full, "surpris", 1180, 1120, 1.0, mirror=True, prefix="mb"))
o.append(f'<text x="1180" y="1500" font-size="18" text-anchor="middle" {FONT}>Méthode du pen, zoom × 2 (version web zoomée)</text>')
o.append("</svg>")
open(os.path.join(HERE, "duo.svg"), "w").write("".join(o))
