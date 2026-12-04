"""Bloc 08 — Bâtiment du laboratoire, bas (coupe) : salle propre et ligne de conditionnement (N0), atelier de
production (RDC), aire de livraison devant la façade.

Aucune situation à risque (zone d'ambiance au bas de l'image).
Leurre : un technicien externe (cordon orange) intervient sur la ligne avec l'opérateur.
Humour : une boîte à pizza au milieu des boîtes de médicaments sur le convoyeur.

Raccords : tronc de l'arbre partagé avec le bloc 04 (crown_tree 7930) ; pignons du laboratoire (8055 et 10150).
Emprise dans le master : colonne 3, ligne 1.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(8, 3, 1, "Laboratoire, bas : salle propre, conditionnement, production")
zone, art = B.zone, B.art
XL0, XL1 = 7885, 9935
GW = OX + XL0 - 45
GA = OX + XL1
GB = GA + 45

art.append(landscape(B.x0, GW))
art.append(landscape(GA, B.x0 + BW))
art.append(exterior(B.x0, B.x0 + BW, G_Y, B.y0 + BH))


def suit(seed, **kw):
    """Opérateur en tenue de salle propre : combinaison blanche, capuche, masque."""
    base = dict(hair="hijab", hair_color="#eef2f2", skin=SKIN[seed % len(SKIN)], top="#f4f6f6", outfit="labcoat", bottom="#e6ebeb",
                shoes="#cfd8dc", badge=None, glasses=False, expr="neutral")
    base.update(kw)
    return Person(seed, **base)


def put_suit(r, p, X, Z, facing=1, extra=None):
    put(r, p, X, Z, facing, extra=lambda hds, x, y: cleanroom_gear(p) + (extra(hds, x, y) if extra else ""))


# ==========================================================================================
# ÉTAGE N0 : salle propre, ligne de conditionnement
# ==========================================================================================
R0, g = storey(N0_Y, "#eef3f2", "#cfd9d6", "concrete", X0=XL0, X1=XL1)
art += g
top = N0_Y - 540
# panneaux de salle propre, grilles de soufflage
for X in range(XL0 + 160, XL1, 160):
    art.append(line(*R0.p(X, 400, 0), *R0.p(X, 400, 300), stroke="#d3dedc", sw=1.4))
for X in (8150, 8900, 9600):
    x, y = R0.p(X, 220, 300)
    art.append(rect(x - 40, top + 2, 80, 12, "#dfe7e5", sw=1.4) + "".join(line(x - 34 + k * 10, top + 4, x - 34 + k * 10, top + 12, stroke="#9fb0ad", sw=1) for k in range(8)))
x, y = R0.p(XL0 + 10, 300, 110)
art.append(f'<g transform="translate({x+18},{y-80}) skewY(-67)">' + rect(0, 0, 40, 60, "#cfe3e1", sw=1.6) + "</g>")

# ligne de conditionnement : machine, convoyeur, boîtes
CX, CZ, CW = 8000, 230, 1300
R0.add(CZ + 40, R0.box(CX, CZ + 20, 260, 90, 140, "#c3c9cf"))
x, y = R0.p(CX + 30, CZ + 20, 120)
R0.add(CZ + 39, rect(x, y, 90, 50, "#bcd6d9", sw=1.6, rx=3) + circle(x + 170, y + 20, 7, "#7fa868", sw=1.2) + circle(x + 190, y + 20, 7, "#e9c46a", sw=1.2))
R0.add(CZ, R0.box(CX + 260, CZ, CW - 260, 50, 70, "#9ca3a8") + R0.box(CX + 260, CZ, CW - 260, 50, 4, "#3a3a42", Y=70))
for k in range(26):
    X = CX + 290 + k * 38
    if k == 15:
        continue
    x, y = R0.p(X, CZ + 22, 74)
    R0.add(CZ - 0.2, med_box(x, y - 12, col=("#3d5a80", "#4f8a5a", "#c8553d")[k % 3]))
# HUMOUR : une boîte à pizza au milieu des boîtes de médicaments
x, y = R0.p(CX + 290 + 15 * 38 - 6, CZ + 22, 74)
R0.add(CZ - 0.3, pizza_box(x, y - 8, 34, 8) + path(f"M{x+12},{y-16} q2,-5 0,-9 M{x+20},{y-16} q2,-5 0,-9", stroke="#b9b2a2", sw=1))
zone("h-pizza", "humour", "Une boîte à pizza parmi les boîtes de médicaments", x - 50, y - 60, x + 80, y + 20)
# cartons en bout de ligne
for k in range(3):
    R0.add(CZ + 10, R0.box(CX + CW + 20, CZ + 10 + k * 0, 60, 50, 40 + k * 40, "#c9a06a") if k == 2 else "")
put_suit(R0, suit(801, arms="reach", expr="neutral"), CX + CW + 60, CZ - 40, -1)
# opérateurs le long de la ligne
for i, X in enumerate((CX + 420, CX + 700, CX + 1000)):
    put_suit(R0, suit(802 + i, arms=("type", "point", "hold_doc")[i], expr="neutral"), X, CZ + 90, 1,
             extra=(lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 18, 24)) if i == 2 else None)

# LEURRE : un technicien externe intervient sur la machine avec l'opérateur -------------------
p_tech = suit(806, arms="reach", expr="neutral", badge="#e07a2a")
put_suit(R0, p_tech, CX + 160, CZ - 30, 1, extra=lambda hds, x, y: toolbox(x + 30, y))
put_suit(R0, suit(807, arms="explain", expr="talk", badge="#3d5a80"), CX + 70, CZ - 50, 1)
zone("l-technicien", "leurre", "Un technicien externe intervient sur la ligne", *R0.p(CX + 10, CZ + 20, 260), *R0.p(CX + 250, CZ - 60))

# contrôle qualité au fond
R0.add(370, R0.box(9500, 340, 300, 50, 80, "#dfe7e5"))
x, y = R0.p(9520, 360, 84)
R0.add(369, "".join(med_box(x + 20 + k * 40, y - 12, col="#4f8a5a") for k in range(5)) + magnifier(x + 230, y - 20))
put_suit(R0, suit(808, arms="chin", expr="thinking", glasses=True), 9620, 390, 1)
put_suit(R0, suit(809, arms="write", expr="neutral"), 9740, 390, -1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 18, 24))
put_suit(R0, suit(810, arms="carry", walk=1, expr="neutral"), 9700, 90, -1,
         extra=lambda hds, x, y: rect((hds["L"][0] + hds["R"][0]) / 2 - 16, hds["R"][1] - 14, 32, 14, "#c9a06a", sw=1.2))
art.append(R0.render_items())

# ==========================================================================================
# REZ-DE-CHAUSSÉE : atelier de production
# ==========================================================================================
R1, g = storey(G_Y, "#e3e1da", "#a9aea8", "concrete", X0=XL0, X1=XL1)
art += g
top = G_Y - 540
for X in (8300, 9300):
    x, y = R1.p(X, 400, 150)
    art.append(window(x, y - 120, 240, 120, seed=X + 9))
# cuves de fabrication et tuyauteries
for i, X in enumerate((7980, 8280, 8580)):
    R1.add(340, R1.box(X, 320, 180, 70, 190, "#c3c9cf") + ellipse(R1.p(X + 90, 355, 190)[0], R1.p(X + 90, 355, 190)[1], 98, 24, "#d5dadf", sw=1.6))
    x, y = R1.p(X + 30, 320, 120)
    R1.add(339, circle(x + 30, y, 12, "#f4efe6", sw=1.4) + line(x + 30, y, x + 36, y - 8, sw=1.4) + rect(x + 70, y - 10, 40, 20, "#7fa868", sw=1.2))
art.append(path(" ".join(f"M{R1.p(X + 90, 355, 190)[0]},{R1.p(X + 90, 355, 190)[1] - 24} L{R1.p(X + 90, 355, 190)[0]},{top + 30}" for X in (7980, 8280, 8580))
                + f" M{R1.p(8070, 355, 190)[0]},{top + 30} L{R1.p(8670, 355, 190)[0]},{top + 30}", stroke="#8a8f96", sw=6))
for i, X in enumerate((8060, 8360, 8660)):
    put(R1, rand_person(820 + i, top="#f4f6f6", outfit="labcoat", hat="cap", badge="#3d5a80", arms=("write", "reach", "point")[i], expr="neutral"),
        X, 270, (1, -1, 1)[i], extra=(lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)) if i == 0 else None)

# palettes et chariot élévateur
for k, X in enumerate((9050, 9200)):
    x, y = R1.p(X, 340)
    R1.add(340, pallet(x, y, 120) + "".join(parcel(x + 8 + j * 36, y - 34, 32, 22, "#c9a06a") for j in range(3))
           + "".join(parcel(x + 22 + j * 36, y - 60, 32, 22, "#d8b07a") for j in range(2)))
p_drv = rand_person(823, sit=True, arms="type", vest=True, hat="cap", top="#e9b23a", badge=None, expr="smile")
x, y = R1.p(9560, 150)
R1.add(150, forklift(x, y, -1, 30, driver=p_drv.render(x + 52, y - 34, -1, S * 0.9))
       + pallet(x - 62, y - 24, 60) + parcel(x - 58, y - 52, 46, 28, "#c9a06a"))
put(R1, rand_person(824, vest=True, hat="cap", top="#e9b23a", arms="wave", expr="talk", badge=None), 9300, 90, 1)
put(R1, rand_person(825, top="#f4f6f6", outfit="labcoat", badge="#3d5a80", arms="hold_doc", walk=1), 8800, 60, 1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
put(R1, rand_person(826, top="#f4f6f6", outfit="labcoat", badge="#3d5a80", arms="crossed", expr="smile"), 9800, 300, -1)
# coin pause (distributeur)
x, y = R1.p(9880, 380)
R1.add(380, rect(x - 30, y - 150, 60, 150, "#c8553d", sw=1.8, rx=2) + rect(x - 22, y - 140, 44, 70, "#bcd6d9", sw=1.2)
       + "".join(rect(x - 18 + (k % 3) * 13, y - 134 + (k // 3) * 22, 10, 14, ("#e9c46a", "#4f8a5a", "#3d5a80")[k % 3], sw=0.6) for k in range(9)))
put(R1, rand_person(827, arms="chin", expr="laugh", vest=True, top="#e9b23a", badge=None), 9790, 360, 1,
    extra=lambda hds, x, y: coffee_cup(hds["R"][0] + 2, hds["R"][1] + 4))
art.append(R1.render_items())

# Structure en coupe -------------------------------------------------------------------------
art.append(lower_slabs(GW, GB))
art.append(lower_gable(GW))
art.append(lower_gable(GA))
art.append(lower_facade(GB, col="#d8d2c4"))

# ==========================================================================================
# AIRE DE LIVRAISON
# ==========================================================================================
E = Room(0, G_Y, 0)
E.add(-200, poly([EXT.p(8300, -110), EXT.p(10050, -110), EXT.p(10050, -720), EXT.p(8300, -720)], "#b9b5ac", sw=1.8)
      + "".join(line(*EXT.p(X, -110), *EXT.p(X + 20, -720), stroke="#f4efe6", sw=3) for X in range(8500, 10000, 260)))
x, y = EXT.p(9050, -600)
E.add(-600, f'<g transform="translate({x},{y}) scale(1.7) translate({-x},{-y})">' + truck(x, y, 1, length=320) + "</g>")
E.add(-300, put_ext(rand_person(830, vest=True, hat="cap", top="#e9b23a", arms="hold_doc", expr="neutral", badge="#e07a2a"), 9300, -300, -1,
                    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)))
E.add(-300, put_ext(rand_person(831, top="#f4f6f6", outfit="labcoat", badge="#3d5a80", arms="write", expr="smile"), 9390, -310, 1,
                    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)))
x, y = EXT.p(9800, -560)
E.add(-560, pallet(x, y, 120) + "".join(parcel(x + 8 + j * 36, y - 34, 32, 22, "#c9a06a") for j in range(3)))
E.add(-640, put_ext(rand_person(832, walk=1, arms="carry", vest=True, top="#e9b23a", hat="cap", badge=None), 8500, -640, 1,
                    extra=lambda hds, x, y: parcel((hds["L"][0] + hds["R"][0]) / 2 - 16, hds["R"][1] - 18, 32, 22)))
E.add(-200, shrub(10330, -200, 30, 9))
E.add(-620, street_lamp(10250, -620))
E.add(-600, crown_tree(7930, 3000, 1220, 105, 12))     # tronc de l'arbre de raccord (bloc 04)
promenade_life(E, B.x0, B.x0 + BW)     # réverbères et passants de l'allée principale (raccord avec la ligne 3)
art.append(E.render_items())

B.write()
