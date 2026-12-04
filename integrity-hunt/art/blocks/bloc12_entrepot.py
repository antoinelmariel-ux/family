"""Bloc 12 — Entrepôt (coupe, sans toit ni façade avant) : rayonnages, chariots élévateurs, zone d'expédition.

Aucune situation à risque.
Leurre : un livreur remet un colis contre signature (jumelle des remises de la situation 03).
Humour : un chariot élévateur transporte un minuscule colis sur une énorme palette.

Emprise dans le master : colonne 3, ligne 2.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(12, 3, 2, "Entrepôt : rayonnages, chariots élévateurs, expédition")
zone, art = B.zone, B.art
X0, X1 = B.x0, B.x0 + BW

art.append(exterior(X0, X1, B.y0, B.y0 + BH))
E = Room(0, G_Y, 0)
promenade_life(E, X0, X1)
art.append(road_trees(X0, X1, skip=((7900, 10500),)))

WX0, WX1, WZf, WZb, WH = 8450, 10800, -2350, -1350, 320     # entrepôt : X, profondeur (avant, fond), hauteur
# sol, mur du fond, mur latéral en coupe
art.append(poly([EXT.p(WX0, WZf), EXT.p(WX1, WZf), EXT.p(WX1, WZb), EXT.p(WX0, WZb)], "#c9c6be", sw=2))
art.append("".join(line(*EXT.p(WX0, Z), *EXT.p(WX1, Z), stroke="#b7b3aa", sw=1) for Z in range(WZf + 100, WZb, 100)))
art.append(poly([EXT.p(WX0, WZb), EXT.p(WX1, WZb), EXT.p(WX1, WZb, WH), EXT.p(WX0, WZb, WH)], "#d9d4c6", sw=2))
for X in range(WX0 + 150, WX1, 150):
    art.append(line(*EXT.p(X, WZb, 4), *EXT.p(X, WZb, WH - 4), stroke="#c5bfae", sw=1.2))
x, y = EXT.p(10150, WZb)
art.append(rect(x, y - 230, 200, 230, "#8a8f96", sw=2) + "".join(line(x, y - 230 + k * 23, x + 200, y - 230 + k * 23, stroke="#6b6b70", sw=1) for k in range(1, 10)))
art.append(poly([EXT.p(WX0, WZf), EXT.p(WX0, WZb), EXT.p(WX0, WZb, WH), EXT.p(WX0, WZf, 60)], "#cdbfa8", sw=2.2)
           + poly([EXT.p(WX0, WZf), EXT.p(WX0, WZb), EXT.p(WX0, WZb, WH), EXT.p(WX0, WZf, 60)], "url(#hatch)", sw=0))
art.append(rect(EXT.p(WX0, WZf)[0], EXT.p(WX0, WZf)[1], EXT.p(WX1, WZf)[0] - EXT.p(WX0, WZf)[0], 14, "#cdbfa8", sw=2))

# rayonnages du fond et du milieu
for k, X in enumerate(range(WX0 + 80, 10000, 380)):
    E.add(WZb + 70, rack(EXT, X, WZb + 10, 320, 3, 270, seed=k))
for k, X in enumerate((8800, 9250)):
    E.add(-1780, rack(EXT, X, -1800, 360, 3, 250, seed=10 + k))

# HUMOUR : un minuscule colis sur une énorme palette -------------------------------------------------
FX, FZ = 9900, -1950
fx, fy = EXT.p(FX, FZ)
drv = Person(1201, hair="short", hair_color=HAIR["brun"], skin=SKIN[2], top="#e9b23a", vest=True, hat="cap", sit=True, arms="type", expr="grin",
             badge="#3d5a80")
g = forklift(fx, fy, 1, 40, driver=drv.render(fx - 44, fy - 34, 1, S * 0.9))
g += pallet(fx + 4, fy - 40, 150, 14) + parcel(fx + 70, fy - 62, 12, 8, "#d8b07a")
E.add(FZ, f'<g transform="translate({fx},{fy}) scale(1.35) translate({-fx},{-fy})">{g}</g>')
zone("h-palette", "humour", "Un minuscule colis sur une énorme palette", fx - 140, fy - 230, fx + 230, fy + 10)

# LEURRE : un livreur remet un colis contre signature --------------------------------------------------
LX, LZ = 9000, -2200
xl, yl = EXT.p(LX, LZ)
E.add(LZ + 40, EXT.box(LX - 60, LZ + 20, 160, 60, 80, "#a77b52"))
xt, yt = EXT.p(LX - 40, LZ + 40, 80)
E.add(LZ + 39, monitor_back(xt + 60, yt - 34) + doc(xt + 10, yt - 24, 22, 20, rot=-8))
E.add(LZ - 10, put_ext(Person(1202, hair="ponytail", hair_color=HAIR["noir"], skin=SKIN[4], top="#3d5a80", vest=False, badge="#3d5a80",
                              arms="write", expr="smile"), LX - 120, LZ - 10, 1,
                       extra=lambda hds, x, y: doc(hds["R"][0] - 18, hds["R"][1] - 14, 26, 20, ("circle", "#4f8a5a"), lines=3)))
E.add(LZ - 10, put_ext(Person(1203, hair="short", hair_color=HAIR["chatain"], skin=SKIN[1], top="#c8553d", outfit="tshirt", hat="cap",
                              badge="#e07a2a", arms="give2", expr="smile"), LX + 140, LZ - 20, -1,
                       extra=lambda hds, x, y: parcel((hds["L"][0] + hds["R"][0]) / 2 - 22, min(hds["L"][1], hds["R"][1]) - 22, 40, 28, "#c9a06a")))
zone("l-livraison", "leurre", "Un livreur remet un colis contre signature", xl - 210, yl - 250, xl + 220, yl + 20)

# préparateurs, inventaire, transpalette
for k, (X, Z, fc, kw) in enumerate(((8700, -1500, 1, dict(arms="reach", back=True)), (9600, -1520, -1, dict(arms="hold_doc")),
                                    (9150, -1650, 1, dict(arms="point")), (10200, -1700, -1, dict(arms="carry", walk=1)))):
    ex = (lambda hds, x, y: rect(hds["R"][0] - 6, hds["R"][1] - 12, 12, 16, "#3a3a42", sw=1, rx=2)) if kw["arms"] == "hold_doc" else \
         (lambda hds, x, y: parcel((hds["L"][0] + hds["R"][0]) / 2 - 16, hds["R"][1] - 18, 32, 22)) if kw["arms"] == "carry" else None
    E.add(Z, put_ext(rand_person(1204 + k, vest=True, top="#e9b23a", badge="#3d5a80", expr="neutral", **kw), X, Z, fc, extra=ex))
x, y = EXT.p(9500, -2250)
E.add(-2250, pallet(x, y, 120) + "".join(parcel(x + 8 + j * 36, y - 34, 32, 22) for j in range(3))
      + "".join(parcel(x + 22 + j * 36, y - 58, 32, 22, "#d8b07a") for j in range(2)) + parcel(x + 40, y - 82, 32, 22))
p_pt = rand_person(1208, vest=True, top="#e9b23a", hat="cap", badge="#3d5a80", arms="carry", walk=1, expr="smile")
E.add(-2240, put_ext(p_pt, 9500 + 590 - 560 + 120, -2240, -1))

x, y = EXT.p(10250, -2150)
E.add(-2150, pallet(x, y, 120) + "".join(pallet(x, y - 14 * k, 120) for k in range(1, 6)))
E.add(-2100, put_ext(rand_person(1212, vest=True, top="#e9b23a", hat="cap", badge="#3d5a80", arms="hold_doc", expr="talk"), 10150, -2100, 1,
                     extra=lambda hds, x, y: rect(hds["R"][0] - 6, hds["R"][1] - 12, 12, 16, "#3a3a42", sw=1, rx=2)))
# extérieur : camion sur la route, passants, haies
x, y = EXT.p(8350, Z_ROAD[0] - 140)
E.add(Z_ROAD[0] - 140, f'<g transform="translate({x},{y}) scale(1.5) translate({-x},{-y})">' + truck(x, y, 1, col="#e8e2d2", logo="#4f8a5a", length=300) + "</g>")
E.add(-1150, put_ext(rand_person(1209, walk=1, arms="down", expr="smile", outfit="tshirt"), 8300 + 287, -1150, 1))
E.add(-1250, put_ext(rand_person(1210, arms="explain", expr="talk", badge="#3d5a80"), 9700 + 312, -1250, -1))
E.add(-1240, put_ext(rand_person(1211, arms="crossed", expr="smile", badge="#3d5a80"), 9600 + 310, -1240, 1))
E.add(-2600, put_ext(rand_person(1213, walk=1, arms="phone", expr="talk"), 9300 + 650, -2600, -1,
                     extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10)))
for X, Z, sd in ((8100, -1300, 41), (8150, -2500, 42)):
    E.add(Z, shrub(X - DX * Z, Z, 34, sd))
art.append(E.render_items())

B.write()
