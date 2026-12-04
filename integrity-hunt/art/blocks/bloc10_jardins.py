"""Bloc 10 — Jardins : bas du parvis, fontaine, bancs, pelouses, route de service.

Aucune situation à risque.
Personnage récurrent : il retrouve enfin son badge… dans le bec d'un canard de la fontaine (fin du fil rouge).
Leurre : pot de départ en plein air, un cadeau collectif remis à une collègue qui part à la retraite.
Humour : un jardinier taille une haie en forme de molécule.

Raccord : bas du parvis (partagé avec le bloc 06).
Emprise dans le master : colonne 1, ligne 2.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(10, 1, 2, "Jardins : fontaine, bancs, pelouses")
zone, art = B.zone, B.art
X0, X1 = B.x0, B.x0 + BW

art.append(exterior(X0, X1, B.y0, B.y0 + BH))
art.append(parvis())
E = Room(0, G_Y, 0)
promenade_life(E, X0, X1)
art.append(road_trees(X0, X1))

# allées du jardin : de l'allée principale à la fontaine, puis à la route
FX, FZ = 4300, -1560                     # centre de la fontaine (sol extérieur)
fx, fy = EXT.p(FX, FZ)
for Za, Zb in ((-900, FZ + 150), (FZ - 150, -2700)):
    art.append(poly([EXT.p(FX - 70, Za), EXT.p(FX + 70, Za), EXT.p(FX + 70, Zb), EXT.p(FX - 70, Zb)], STONE, sw=1.6))
art.append(ellipse(fx, fy, 330, 150, STONE, sw=1.6))

# Fontaine -----------------------------------------------------------------------------------------
E.add(FZ + 100, ellipse(fx, fy - 6, 250, 100, "#bfb39a", sw=2.2) + ellipse(fx, fy - 14, 232, 88, "#8fc3d6", sw=1.6)
      + "".join(path(f"M{fx + dx - 20},{fy + dy} q20,-6 40,0", stroke="#c9e4ee", sw=1.4) for dx, dy in ((-120, 10), (90, 30), (-40, 50), (140, -20), (-150, -40))))
E.add(FZ, rect(fx - 26, fy - 120, 52, 110, "#d8cbb4", sw=2) + rect(fx - 34, fy - 128, 68, 12, "#cdbfa8", sw=1.8)
      + line(fx, fy - 128, fx, fy - 200, stroke="#8a8f96", sw=3)
      + "".join(circle(fx + dx, fy - 200 + dy, 14, c, sw=1.6) + line(fx, fy - 200, fx + dx, fy - 200 + dy, stroke="#8a8f96", sw=3)
                for dx, dy, c in ((-36, -20, "#3d5a80"), (36, -26, "#4f8a5a"), (0, -54, "#c8553d")))
      + circle(fx, fy - 200, 18, "#e9c46a", sw=1.6)
      + "".join(path(f"M{fx + k * 10},{fy - 128} q{k * 30},-50 {k * 60},{20}", stroke="#8fc3d6", sw=2) for k in (-2, -1, 1, 2)))
# canards ; l'un tient le badge dans son bec
for dx, dy, fc, b in ((-150, 0, 1, False), (-110, 26, 1, False), (130, 20, -1, True)):
    E.add(FZ + 50 - dy, duck(fx + dx, fy + dy, fc, 1.3, badge=b))
# PERSONNAGE RÉCURRENT : il retrouve enfin son badge
xr = fx + 260
E.add(FZ - 120, put_ext(recurrent(arms={"L": [(16, -96), (34, -110)], "R": [(26, -96), (48, -108)]}, expr="laugh", lean=14, look=-1),
                        xr - DX * (FZ - 120), FZ - 120, -1))
zone("r-recurrent-6", "recurrent", "Le personnage récurrent retrouve enfin son badge, dans le bec d'un canard", fx + 80, fy - 230, xr + 70, zy(FZ - 120) + 10)

# HUMOUR : le jardinier taille une haie en forme de molécule ---------------------------------------
TX, TZ = 3150, -1650
tx, ty = EXT.p(TX, TZ)
E.add(TZ + 10, line(tx, ty, tx, ty - 60, stroke="#7a5a3a", sw=6)
      + "".join(line(tx, ty - 110, tx + dx, ty - 110 + dy, stroke="#4f7a3e", sw=12) for dx, dy in ((-70, -40), (70, -50), (0, 70)))
      + "".join(circle(tx + dx, ty - 110 + dy, r, "#5f8a4a", sw=1.8) for dx, dy, r in ((0, 0, 44), (-70, -40, 30), (70, -50, 32), (0, 70, 0.1)))
      + circle(tx + 70, ty - 160, 4, "#7fa868", sw=0) + path(f"M{tx-20},{ty-140} q8,-6 16,0 M{tx+10},{ty-100} q8,-6 16,0", stroke="#7fa868", sw=1.4))
p_g = Person(1001, hair="short", hair_color=HAIR["gris"], skin=SKIN[3], top="#4f6d3a", bottom="#5c4a36", hat="cap", vest=False, age=1,
             arms="reach", expr="grin", beard=True, badge=None)
E.add(TZ - 40, put_ext(p_g, TX + 150, TZ - 40, -1,
                       extra=lambda hds, x, y: line(hds["R"][0], hds["R"][1], hds["R"][0] - 26, hds["R"][1] - 18, stroke="#8a8f96", sw=3)
                       + line(hds["L"][0], hds["L"][1], hds["R"][0] - 24, hds["R"][1] - 8, stroke="#8a8f96", sw=3)))
E.add(TZ - 39, "".join(path(f"M{tx + 40 + k * 9},{zy(TZ - 40) - 4} l4,-6 l3,6", stroke="#5f8a4a", sw=1.6) for k in range(5)))
zone("h-jardinier", "humour", "Un jardinier taille une haie en forme de molécule", tx - 120, ty - 210, tx + 200, zy(TZ - 40) + 10)

# LEURRE : pot de départ en plein air, cadeau collectif -------------------------------------------
DXd, DZd = 3700, -1960
xd, yd = EXT.p(DXd, DZd)
E.add(DZd + 60, rect(xd - 90, yd - 110, 180, 10, "#f4efe6", sw=1.6) + line(xd - 80, yd - 100, xd - 80, yd - 60, sw=2.4)
      + line(xd + 80, yd - 100, xd + 80, yd - 60, sw=2.4) + cake(xd, yd - 112) + coffee_cup(xd - 60, yd - 112) + coffee_cup(xd + 60, yd - 112, "#bfe0d8"))
for dx, c in ((-110, "#c8553d"), (-90, "#e9c46a"), (110, "#588b8b")):
    E.add(DZd + 61, balloon(xd + dx, yd - 180, c, 110))
E.add(DZd, put_ext(Person(1002, hair="bun", hair_color=HAIR["blanc"], skin=SKIN[2], top="#8e5572", bottom="#3b3b3b", legwear="skirt", age=1,
                          arms="cheer", expr="laugh", badge="#3d5a80"), DXd - 30, DZd, 1))
E.add(DZd, put_ext(rand_person(1003, arms="give2", expr="smile", badge="#3d5a80"), DXd + 70, DZd - 10, -1,
                   extra=lambda hds, x, y: gift((hds["L"][0] + hds["R"][0]) / 2 - 16, min(hds["L"][1], hds["R"][1]) - 16, 30, 22, "#3d5a80", "#e9c46a")))
for k, (dx, dz, fc, kw) in enumerate(((150, 30, -1, dict(arms="cheer", expr="laugh")), (-130, 20, 1, dict(arms="thumbsup", expr="smile")),
                                      (200, -40, -1, dict(arms="crossed", expr="smile")))):
    E.add(DZd + dz, put_ext(rand_person(1004 + k, badge="#3d5a80", **kw), DXd + dx, DZd + dz, fc))
zone("l-depart", "leurre", "Pot de départ : un cadeau collectif pour une collègue", xd - 190, yd - 300, xd + 280, yd + 40)

# Bancs et promeneurs -------------------------------------------------------------------------------
for X, Z, people in ((4950, -1450, ((4920, 1, dict(arms="hold_doc", expr="neutral")), (4990, -1, dict(arms="chin", expr="smile")))),
                     (4900, -2150, ((4900, 1, dict(arms="phone", expr="talk")),))):
    E.add(Z, bench_ext(X - DX * Z, Z))
    for k, (Xp, fc, kw) in enumerate(people):
        ex = (lambda hds, x, y: doc(hds["R"][0] - 14, hds["R"][1] - 22, 26, 20, lines=3)) if kw["arms"] == "hold_doc" else \
             (lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10)) if kw["arms"] == "phone" else None
        E.add(Z - 1, put_ext(rand_person(1010 + Z % 97 + k, sit=True, **kw), Xp - DX * Z, Z - 1, fc, extra=ex))
E.add(-1250, put_ext(rand_person(1020, walk=1, arms="down", expr="smile", outfit="tshirt", badge=None), 3600 + 312, -1250, 1))
E.add(-1950, put_ext(rand_person(1021, walk=1, arms="hold_doc", expr="neutral"), 4300 + 490, -1950, -1,
                     extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)))
E.add(-1300, put_ext(rand_person(1022, arms="explain", expr="talk", stetho=True, badge="#4f8a5a"), 4500 + 325, -1300, -1))
for X, Z, sd in ((2700, -2300, 22), (5100, -1900, 23), (3400, -1350, 24)):
    E.add(Z, shrub(X - DX * Z, Z, 34, sd))
# massif de fleurs
xm, ym = EXT.p(3150, -1330)
E.add(-1330, ellipse(xm, ym, 120, 36, "#7a5a3a", sw=1.6) + "".join(
    circle(xm + (k * 37) % 200 - 100, ym - 6 + (k * 13) % 20 - 10, 7, ("#c8553d", "#e9c46a", "#8e5572", "#f4efe6")[k % 4], sw=1) for k in range(22)))
x, y = EXT.p(3800, -2850)
E.add(-2850, car(x, y, "#e9c46a", -1, 1.3))
art.append(E.render_items())

B.write()
