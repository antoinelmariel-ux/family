"""Bloc 11 — Quai logistique : cour, quai de chargement, poste de garde, conteneurs, route de service.

Situation à risque : 03 (paiement de facilitation) : un colis bloqué (ruban, pictogramme « douane ») ; le corrupteur,
déguisé en transitaire (gilet, casquette), tend la main ; un collaborateur sort à moitié une liasse de billets
d'une enveloppe pour « accélérer » le dédouanement.
Leurre : au poste de garde, un chauffeur fait contrôler et tamponner ses documents de transport.
Humour : un carton dont les flèches « haut » sont à l'envers.

Emprise dans le master : colonne 2, ligne 2.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(11, 2, 2, "Quai logistique : cour, quai de chargement, poste de garde")
zone, art = B.zone, B.art
X0, X1 = B.x0, B.x0 + BW

art.append(exterior(X0, X1, B.y0, B.y0 + BH))
E = Room(0, G_Y, 0)
promenade_life(E, X0, X1)
YX0, YX1 = 5900, 8000          # cour goudronnée (X du sol extérieur)
art.append(poly([EXT.p(YX0, -950), EXT.p(YX1, -950), EXT.p(YX1, Z_ROAD[0]), EXT.p(YX0, Z_ROAD[0])], "#a3a3a6", sw=1.8)
           + "".join(line(*EXT.p(X, -1500), *EXT.p(X, -2200), stroke="#f4efe6", sw=2.4) for X in range(6300, 7900, 220)))
art.append(road_trees(X0, X1, skip=((5500, 7600),)))


def put_at(p, X, Z, Y, facing=1, extra=None):
    """Personnage posé à la hauteur Y (sur le quai)."""
    x, y = EXT.p(X, Z, Y)
    svg = p.render(x, y, facing, S)
    if extra:
        svg += extra(p.screen_hands, x, y)
    return svg


# Quai de chargement ----------------------------------------------------------------------------------
QZ, QD, QH = -1450, 200, 70
E.add(QZ + QD + 1, poly([EXT.p(6200, QZ + QD, QH), EXT.p(7700, QZ + QD, QH), EXT.p(7700, QZ + QD, 290), EXT.p(6200, QZ + QD, 290)], "#d8d2c4", sw=2)
      + "".join(rect(EXT.p(X, QZ + QD, QH)[0], EXT.p(X, QZ + QD, QH)[1] - 200, 170, 200, "#8a8f96", sw=1.8)
                + "".join(line(EXT.p(X, QZ + QD, QH)[0], EXT.p(X, QZ + QD, QH)[1] - 200 + k * 20, EXT.p(X, QZ + QD, QH)[0] + 170,
                               EXT.p(X, QZ + QD, QH)[1] - 200 + k * 20, stroke="#6b6b70", sw=1) for k in range(1, 10))
                for X in (6320, 6720, 7120)))
E.add(QZ + QD, EXT.box(6200, QZ, 1500, QD, QH, "#cdbfa8"))
E.add(QZ + QD - 1, poly([EXT.p(6150, QZ + QD, 290), EXT.p(7750, QZ + QD, 290), EXT.p(7750, QZ + QD - 60, 300), EXT.p(6150, QZ + QD - 60, 300)], "#5c6b73", sw=2))
for X in range(6260, 7700, 220):
    x, y = EXT.p(X, QZ + 20, QH)
    E.add(QZ + 10, pallet(x, y, 110) + "".join(parcel(x + 8 + j * 34, y - 34, 30, 22, ("#c9a06a", "#d8b07a")[j % 2]) for j in range(3)) if X % 440 == 60 else "")
for k, (X, fc, kw) in enumerate(((6400, 1, dict(arms="carry", walk=1)), (6900, -1, dict(arms="point")), (7350, 1, dict(arms="hold_doc")))):
    p = rand_person(1101 + k, vest=True, top="#e9b23a", hat="cap", badge="#3d5a80", expr="neutral", **kw)
    ex = (lambda hds, x, y: parcel((hds["L"][0] + hds["R"][0]) / 2 - 16, hds["R"][1] - 18, 32, 22)) if kw["arms"] == "carry" else \
         (lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)) if kw["arms"] == "hold_doc" else None
    E.add(QZ + 60, put_at(p, X, QZ + 60, QH, fc, ex))
# camion à quai
x, y = EXT.p(7700, -1620)
E.add(-1620, f'<g transform="translate({x},{y}) scale(1.6) translate({-x},{-y})">' + truck(x, y, 1, col="#e8e2d2", logo="#3d5a80", length=320) + "</g>")

# SITUATION 03 — le paiement de facilitation ---------------------------------------------------------
SX, SZ = 6650, -1780
xs, ys = EXT.p(SX, SZ)
E.add(SZ + 30, EXT.box(SX - 90, SZ + 10, 190, 60, 70, "#a77b52"))
xt, yt = EXT.p(SX - 70, SZ + 30, 70)
E.add(SZ + 29, parcel(xt + 20, yt - 46, 70, 46, "#c9a06a", tape=False)
      + path(f"M{xt+16},{yt-40} L{xt+94},{yt-4} M{xt+16},{yt-6} L{xt+94},{yt-44}", stroke="#c8553d", sw=4)
      + path(f"M{xt+16},{yt-40} L{xt+94},{yt-4} M{xt+16},{yt-6} L{xt+94},{yt-44}", stroke="#f4efe6", sw=1.6, extra='stroke-dasharray="5 5"')
      + customs_stamp_picto(xt + 55, yt - 23, 1.2) + doc(xt + 110, yt - 26, 22, 26, rot=8))
p_emp = Person(1105, hair="short", hair_color=HAIR["noir"], skin=SKIN[3], top="#f1e3c8", jacket="#5c6b73", badge="#3d5a80", glasses=True,
               arms="offer", expr="nervous", look=1)
E.add(SZ - 20, put_ext(p_emp, SX - 140, SZ - 20, 1,
                       extra=lambda hds, x, y: envelope(hds["R"][0] - 22, hds["R"][1] - 12, 30, 19) + banknotes(hds["R"][0] - 4, hds["R"][1] - 16, 3, -20, 0.9)))
p03 = corrupter("transitaire", arms="offer", expr="sly", look=-1, badge="#e07a2a")
E.add(SZ - 20, put_ext(p03, SX + 130, SZ - 30, -1, extra=lambda hds, x, y: stamp(hds["L"][0] + 4, hds["L"][1] + 4, "#a4303a")))
zone("s03", "risque", "Le paiement de facilitation", xs - 230, ys - 250, xs + 200, zy(SZ - 30) + 15)

# HUMOUR : le carton aux flèches à l'envers -----------------------------------------------------------
HX, HZ = 6250, -2100
p_h = Person(1106, hair="bald", hair_color=HAIR["gris"], skin=SKIN[5], top="#e9b23a", vest=True, bottom="#2f3a4a", badge="#3d5a80",
             arms="carry", walk=1, expr="smile")
E.add(HZ, put_ext(p_h, HX, HZ, 1, extra=lambda hds, x, y: parcel((hds["L"][0] + hds["R"][0]) / 2 - 26, hds["R"][1] - 34, 52, 36, "#d8b07a", arrows="down")))
E.add(HZ + 20, put_ext(rand_person(1107, vest=True, top="#e9b23a", hat="cap", badge="#3d5a80", arms="point", expr="surprised"), HX + 140, HZ + 20, -1))
xh, yh = EXT.p(HX, HZ)
zone("h-fleches", "humour", "Un carton dont les flèches « haut » sont à l'envers", xh - 60, yh - 260, xh + 190, yh + 15)

# LEURRE : contrôle et tampon des documents de transport au poste de garde ---------------------------
GX, GZ = 7450, -2420
xg, yg = EXT.p(GX, GZ)
E.add(GZ + 30, guard_booth(xg, yg, 110))
E.add(GZ - 60, barrier(xg - 20, zy(GZ - 60), 200))
E.add(GZ - 10, put_ext(rand_person(1108, top="#2f3a4a", outfit="shirt", hat="cap", badge="#3d5a80", arms="stamp", expr="neutral"), GX - 40, GZ - 10, -1,
                       extra=lambda hds, x, y: stamp(hds["R"][0], hds["R"][1] + 6) + doc(hds["R"][0] - 30, hds["R"][1] - 4, 24, 20, rot=-10)))
E.add(GZ - 20, put_ext(rand_person(1109, top="#c8553d", jacket="#3b3f46", badge="#e07a2a", arms="hold_doc", expr="smile"), GX - 170, GZ - 20, 1,
                       extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26, ("sq", "#4f8a5a"))))
zone("l-garde", "leurre", "Un chauffeur fait contrôler et tamponner ses documents", xg - 260, yg - 260, xg + 120, zy(GZ - 60) + 15)
x, y = EXT.p(6000, Z_ROAD[0] - 120)
E.add(Z_ROAD[0] - 120, f'<g transform="translate({x},{y}) scale(1.5) translate({-x},{-y})">' + truck(x, y, -1, col="#f4efe6", logo="#c8553d", length=300) + "</g>")

# conteneurs, transpalette, passants -------------------------------------------------------------------
x, y = EXT.p(6150, -2550)
E.add(-2550, container(x, y, 300, 120, "#3d5a80") + f'<g transform="translate(0,-124)">' + container(x + 10, y, 280, 110, "#c8553d") + "</g>")
x, y = EXT.p(7300, -1950)
E.add(-1950, pallet(x, y, 120) + "".join(parcel(x + 8 + j * 36, y - 34, 32, 22) for j in range(3)) + "".join(parcel(x + 24 + j * 36, y - 58, 32, 22, "#d8b07a") for j in range(2)))
E.add(-1500, put_ext(rand_person(1110, vest=True, top="#e9b23a", hat="cap", badge="#3d5a80", arms="crossed", expr="talk"), 6000 + 375, -1500, 1))
E.add(-1560, put_ext(rand_person(1111, arms="hold_doc", expr="neutral", badge="#3d5a80"), 6100 + 390, -1560, -1,
                     extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)))
E.add(-2000, put_ext(rand_person(1112, walk=1, arms="phone", expr="talk", badge="#4f8a5a", stetho=True), 7000 + 500, -2000, 1,
                     extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10)))
for X, Z, sd in ((5350, -1300, 31), (5450, -2200, 32)):
    E.add(Z, shrub(X - DX * Z, Z, 34, sd))
art.append(E.render_items())

B.write()
