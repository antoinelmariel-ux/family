"""Portraits de l'écran d'accueil du jeu (aucun texte dans l'image, les légendes sont en HTML) :

- suspect.svg : le corrupteur, avec quatre repères numérotés sur ses signes distinctifs
  (1 nez pointu, 2 moustache en guidon, 3 mèche argentée, 4 pin's renard doré) ;
- chercheur.svg : le personnage récurrent qui cherche son badge (bonus).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from toonperson import use_toon

Person = use_toon()
S_ = 3.0


def marker(x, y, n, tx, ty):
    """Repère numéroté : cercle autour du détail, trait, pastille avec le numéro."""
    return (circle(x, y, 13, "none", stroke="#e10943", sw=3)
            + line(x + (tx - x) * 0.25, y + (ty - y) * 0.25, tx, ty, stroke="#e10943", sw=2.4)
            + circle(tx, ty, 17, "#e10943", stroke="#ffffff", sw=2.5)
            + f'<text x="{tx}" y="{ty + 7}" font-family="Georgia,serif" font-size="20" font-weight="bold" fill="#ffffff" '
              f'text-anchor="middle">{n}</text>')


def doc_svg(body, w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="#f5f4f1"/>{body}</svg>')


# Le suspect ---------------------------------------------------------------------------------
p = corrupter("fournisseur", arms="hips", expr="sly")
x0, y0 = 230, 610
body = shadow_ellipse = ellipse(x0 + 10, y0, 120, 14, "#000", sw=0, extra='opacity="0.08"')
svg = p.render(x0, y0, 1, S_)
body += svg
# positions relevées sur le rendu (le portrait est déterministe)
nose, must, streak, pin = (294, 176), (266, 193), (250, 112), (261, 279)
body += marker(*nose, 1, 380, 140)
body += marker(*must, 2, 365, 238)
body += marker(*streak, 3, 330, 52)
body += marker(*pin, 4, 380, 300)
with open(os.path.join(HERE, "suspect.svg"), "w") as fh:
    fh.write(doc_svg(body, 460, 640))

# Le chercheur de badge ------------------------------------------------------------------------
q = recurrent(arms={"L": [(10, -92), (28, -102)], "R": [(26, -94), (44, -106)]}, expr="worried", lean=8)
body = ellipse(200, 600, 110, 14, "#000", sw=0, extra='opacity="0.08"') + q.render(190, 600, 1, S_)
# point d'interrogation dessiné (pas de texte) : crochet et point
body += path("M330,150 q0,-40 36,-40 q36,0 36,34 q0,24 -30,34 q-8,4 -8,24", stroke="#1a61ab", sw=9)
body += circle(364, 232, 7, "#1a61ab", sw=0)
with open(os.path.join(HERE, "chercheur.svg"), "w") as fh:
    fh.write(doc_svg(body, 440, 640))
print("ok")
