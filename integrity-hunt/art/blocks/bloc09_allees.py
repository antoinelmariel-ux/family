"""Bloc 09 — Extérieurs ouest : allée principale, abri vélos, kiosque à café, route de service.

Situation à risque : 10 (le silence) : un témoin voit le corrupteur, incognito (imperméable, chapeau), remettre une
enveloppe à un collaborateur derrière une haie ; un collègue lui fait « chut », le doigt sur la bouche.
Leurre : des collègues discutent au kiosque à café (jumelle de la situation 10).
Humour : un cycliste retrouve… seulement sa roue, toujours attachée à l'arceau.

Emprise dans le master : colonne 0, ligne 2.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(9, 0, 2, "Extérieurs ouest : allées, abri vélos, kiosque")
zone, art = B.zone, B.art
X0, X1 = B.x0, B.x0 + BW

art.append(exterior(X0, X1, B.y0, B.y0 + BH))
E = Room(0, G_Y, 0)
promenade_life(E, X0, X1)
# allée secondaire vers la route
art.append(poly([EXT.p(1000, -900), EXT.p(1120, -900), EXT.p(1120, -2700), EXT.p(1000, -2700)], STONE, sw=1.6)
           + "".join(line(*EXT.p(1000, Z), *EXT.p(1120, Z), stroke="#c9bca3", sw=1) for Z in range(-960, -2700, -60)))
art.append(road_trees(X0, X1))

# Abri vélos -------------------------------------------------------------------------------------
yb = zy(-1180)
E.add(-1100, poly([(200, yb - 40), (1000, yb - 40), (1000, yb - 250), (200, yb - 250)], "#cfe3e1", sw=1.8, extra='opacity="0.5"'))
E.add(-1179, bike_rack(230, 980, yb))
for i, x in enumerate(range(270, 960, 76)):
    if i == 6:
        continue
    E.add(-1180, bicycle(x + 15, yb, ("#3d5a80", "#c8553d", "#4f8a5a", "#e9b23a", "#6b4e71")[i % 5], 1 if i % 2 else -1, 1.45))
E.add(-1300, line(200, yb + 6, 200, yb - 250, sw=4) + line(1000, yb + 6, 1000, yb - 250, sw=4)
      + poly([(180, yb - 246), (1020, yb - 246), (1040, yb - 222 - 34), (200, yb - 222 - 34)], "#5c6b73", sw=2))
# HUMOUR : la roue seule, toujours cadenassée
xw = 270 + 6 * 76 + 15
E.add(-1180, bicycle(xw, yb, front=True, back=False, s=1.45) + path(f"M{xw+46},{yb-30} q10,-16 20,0 l0,10 l-20,0 Z", "#e9b23a", sw=1.6))
E.add(-1260, put_ext(Person(901, hair="spiky", hair_color=HAIR["chatain"], skin=SKIN[2], top="#4f8a5a", outfit="tshirt", bottom="#2f3a4a",
                            arms="shrug", expr="shocked", badge="#3d5a80"), xw + 110 + 315, -1260, -1,
                     extra=lambda hds, x, y: path(f"M{hds['R'][0]-12},{hds['R'][1]+2} q12,-22 24,0 Z", "#c8553d", sw=1.4)))
zone("h-velo", "humour", "Il ne reste que la roue, toujours attachée", xw + 10, yb - 240, xw + 200, yb + 50)
E.add(-1250, put_ext(rand_person(902, walk=1, arms="carry", outfit="tshirt"), 380 + 312, -1250, 1,
                     extra=lambda hds, x, y: path(f"M{hds['R'][0]-12},{hds['R'][1]+2} q12,-22 24,0 Z", "#3d5a80", sw=1.4)))

# LEURRE : des collègues discutent au kiosque à café ---------------------------------------------
yk = zy(-1360)
E.add(-1360, f'<g transform="translate(1180,{yk}) scale(1.6) translate(-1180,{-yk})">' + kiosk(1180, yk, 160) + "</g>")
E.add(-1350, '<g transform="translate(0,-50)">' + put_ext(rand_person(903, top="#c8553d", outfit="tshirt", badge=None, arms="offer", expr="smile"), 1300 + 338, -1350, 1,
                     extra=lambda hds, x, y: coffee_cup(hds["R"][0], hds["R"][1] + 2)) + "</g>")
for i, (X, fc, kw) in enumerate(((1420, 1, dict(arms="chin", expr="laugh")), (1500, -1, dict(arms="explain", expr="talk")),
                                 (1570, -1, dict(arms="hold_doc", expr="smile")))):
    E.add(-1440, put_ext(rand_person(904 + i, badge="#3d5a80", **kw), X + 120 + 360, -1440, fc,
                         extra=lambda hds, x, y: coffee_cup(hds["R"][0] + 2, hds["R"][1] + 4)))
zone("l-kiosque", "leurre", "Des collègues discutent au kiosque à café", 1150, yk - 330, 1800, zy(-1440) + 10)

# SITUATION 10 — le silence ---------------------------------------------------------------------
SZ = -2080
ys = zy(SZ)
E.add(SZ + 60, hedge(1470, 1820, zy(SZ + 60), 60, seed=4))
E.add(SZ + 61, tree(1800, zy(SZ + 70), 330, 41))
E.add(SZ, put_ext(rand_person(907, hair="short", jacket="#5c6b73", badge="#3d5a80", arms="offer", expr="nervous", look=1), 1580 + 475, SZ, 1))
p10 = corrupter("incognito", arms="give2", expr="sly", look=-1, badge=None)
E.add(SZ, put_ext(p10, 1670 + 475, SZ - 5, -1,
                  extra=lambda hds, x, y: envelope(min(hds["L"][0], hds["R"][0]) - 26, min(hds["L"][1], hds["R"][1]) - 10, 30, 19, thick=True, rot=-8)))
WZ = -1900
E.add(WZ, put_ext(Person(908, hair="bob", hair_color=HAIR["noir"], skin=SKIN[4], top="#e0a458", bottom="#2f4858", legwear="skirt",
                         badge="#3d5a80", arms="chin", expr="surprised", look=1), 1290 + 430, WZ, 1))
E.add(WZ - 5, put_ext(Person(909, hair="receding", hair_color=HAIR["gris"], skin=SKIN[1], top="#9cb8b0", jacket="#355c4b", badge="#3d5a80",
                             age=1, arms="shush", expr="worried"), 1380 + 430, WZ - 10, -1))
zone("s10", "risque", "Le silence", 1190, zy(WZ) - 260, 1780, ys + 20)

# Ambiance -----------------------------------------------------------------------------------------
E.add(-2100, bench_ext(700, -2100))
E.add(-2101, put_ext(rand_person(913, sit=True, arms="hold_doc", expr="neutral", glasses=True), 680, -2101, 1,
                     extra=lambda hds, x, y: doc(hds["R"][0] - 14, hds["R"][1] - 22, 26, 20, lines=3)))
E.add(-2300, put_ext(rand_person(914, walk=1, arms="down", expr="smile"), 1060 + 575, -2300, -1))
E.add(-1600, put_ext(rand_person(915, walk=1, arms="hold_doc", expr="neutral"), 1060 + 400, -1600, 1,
                     extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)))
for X, Z, sd in ((300, -1500, 11), (2350, -1350, 12), (2200, -2350, 13), (120, -2500, 14)):
    E.add(Z, shrub(X, Z, 32, sd))
E.add(-1560, tree(2420 - 390, zy(-1560), 360, 42))
x, y = EXT.p(2050, -2850)
E.add(-2850, car(x, y, "#3d5a80", 1, 1.3))
# pique-nique sur la pelouse
xp, yp = EXT.p(1100, -2250)
E.add(-2250, poly([(xp - 120, yp - 20), (xp + 60, yp - 20), (xp + 90, yp + 30), (xp - 90, yp + 30)], "#e07a2a", sw=1.6)
      + "".join(line(xp - 120 + k * 30, yp - 20, xp - 90 + k * 30, yp + 30, stroke="#f4efe6", sw=2) for k in range(7))
      + plate(xp - 20, yp + 6, "#7fa868") + coffee_cup(xp + 20, yp + 6))
for dx, dz, fc, sd, kw in ((-80, 10, 1, 916, dict(arms="chin", expr="laugh")), (60, 10, -1, 917, dict(arms="explain", expr="talk")),
                           (0, 40, 1, 918, dict(arms="offer", expr="smile"))):
    E.add(-2250 + dz, put_ext(rand_person(sd, sit=True, **kw), 1100 + dx, -2250 + dz, fc))
E.add(-1700, put_ext(rand_person(919, arms="cheer", expr="smile", outfit="tshirt", top="#588b8b", badge=None), 420 + 425, -1700, 1))
art.append(E.render_items())

B.write()
