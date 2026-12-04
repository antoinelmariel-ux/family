"""Fiche personnage du corrupteur : invariants + 10 déguisements (document de travail, pas l'illustration)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa

LABELS = {"fournisseur": "01 Fournisseur", "partenaire": "02 Partenaire", "transitaire": "03 Transitaire",
          "delegue": "04 Délégué", "candidat": "05 Prestataire candidat", "consultant": "06 Consultant",
          "associatif": "07 Associatif", "intermediaire": "08 Intermédiaire", "vendeur": "09 Vendeur",
          "incognito": "10 Incognito"}
W, H = 1500, 640
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', defs(seed=5),
     f'<rect width="{W}" height="{H}" fill="#f4ead8"/>']
art = []
# portrait de référence agrandi
ref = corrupter("fournisseur", arms="hips", badge=None)
art.append(ref.render(130, 590, 1, 2.4))
for i, d in enumerate(DISGUISES):
    col, row = i % 5, i // 5
    x, y = 360 + col * 230, 320 + row * 270
    art.append(corrupter(d, arms="down" if i % 3 else "hips").render(x, y, 1 if i % 2 == 0 else -1, 1.25))
o.append('<g filter="url(#ink)">' + "".join(art) + "</g>")
txt = 'font-family="Georgia, serif" fill="#2a211c"'
o.append(f'<text x="30" y="40" {txt} font-size="24" font-weight="bold">Le corrupteur : toujours le même, parfois déguisé</text>')
o.append(f'<text x="30" y="66" {txt} font-size="14">Invariants : grand et mince · nez pointu · moustache en guidon · cheveux noirs gominés et mèche argentée · pin\'s renard doré</text>')
for i, d in enumerate(DISGUISES):
    col, row = i % 5, i // 5
    o.append(f'<text x="{360 + col*230}" y="{342 + row*270}" {txt} font-size="14" text-anchor="middle">{LABELS[d]}</text>')
o.append(paper_overlay(W, H) + "</svg>")
open(os.path.join(HERE, "fiche_corrupteur.svg"), "w").write("".join(o))
