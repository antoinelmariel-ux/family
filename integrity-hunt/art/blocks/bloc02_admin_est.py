"""Bloc 02 — Bâtiment administratif, aile est (coupe) : toit-terrasse, Direction commerciale
internationale, Ressources humaines, pignon est.

Situations à risque contenues : 08 (l'intermédiaire douteux), 02 (le recrutement de complaisance).
Dans les deux, le tiers est LE CORRUPTEUR, déguisé ; le « proche » candidat a son air de famille.
Leurres : visioconférence avec un partenaire étranger, candidats en attente d'entretien,
accueil d'un nouvel arrivant avec son kit.
Humour : voyageur en décalage horaire, avion en papier, plante trop arrosée, apiculteur sur le toit,
personnage récurrent qui cherche son badge dans une corbeille.

Emprise dans le master : colonne 1, ligne 0 (repère global).
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from toonperson import use_toon

Person = use_toon()   # bloc dessiné avec le nouveau générateur : tous les personnages sont des ToonPerson

B = Block(2, 1, 0, "Bâtiment administratif est : toit, Direction commerciale internationale, RH")
zone, art = B.zone, B.art
XP, XE = ADMIN_SPLIT_X, ADMIN_EAST_X
GA = OX + XE                       # x écran du nu extérieur avant du pignon est
GB = GA + 45


# ------------------------------------------------------------------------------------------
# Objets propres au bloc
# ------------------------------------------------------------------------------------------
def percent_doc(x, y, w=30, h=38):
    return (rect(x, y, w, h, "#fbf7ee", sw=1.4, rx=1) + poly([(x + 4, y + 9), (x + 12, y + 9), (x + 8, y + 3)], "#7d4a8a", sw=0.8)
            + circle(x + w * 0.38, y + h * 0.45, 3.4, "none", sw=1.8) + circle(x + w * 0.66, y + h * 0.72, 3.4, "none", sw=1.8)
            + line(x + w * 0.7, y + h * 0.36, x + w * 0.32, y + h * 0.82, sw=2)
            + line(x + 4, y + h - 5, x + w - 8, y + h - 5, stroke="#9c8f7c", sw=1))


def tablet_photo(x, y):
    """Tablette montrant une photo : l'intermédiaire serrant la main d'un officiel devant un bâtiment à colonnes."""
    o = rect(x - 20, y - 15, 40, 30, "#2e2e36", sw=1.6, rx=3) + rect(x - 17, y - 12, 34, 24, "#cfe3e1", sw=0)
    o += poly([(x - 14, y - 2), (x + 14, y - 2), (x, y - 10)], "#e8dcc6", sw=0.9)
    o += "".join(rect(x - 12 + i * 7, y - 2, 3, 10, "#e8dcc6", sw=0.7) for i in range(4))
    o += circle(x - 8, y + 2, 3, "#c48c5f", sw=0.6) + rect(x - 10, y + 5, 4, 6, "#2b3a55", sw=0)
    o += circle(x + 8, y + 2, 3, "#eebf98", sw=0.6) + rect(x + 6, y + 5, 4, 6, "#a44a3f", sw=0)
    o += line(x - 6, y + 7, x + 6, y + 7, sw=1.2)
    return o


def world_map(x, y, w, h):
    o = rect(x - 6, y - 6, w + 12, h + 12, "#7a5a3a", sw=2) + rect(x, y, w, h, "#bcd6d9", sw=1.4)
    blobs = [(0.18, 0.3, 0.12, 0.16), (0.27, 0.68, 0.06, 0.16), (0.48, 0.3, 0.07, 0.1), (0.52, 0.6, 0.08, 0.18),
             (0.72, 0.32, 0.17, 0.15), (0.84, 0.74, 0.07, 0.07)]
    for bx, by, rx, ry in blobs:
        o += ellipse(x + bx * w, y + by * h, rx * w, ry * h, "#d9c89c", sw=1.2)
    pins = [(0.2, 0.32), (0.5, 0.28), (0.55, 0.62), (0.76, 0.36), (0.84, 0.74)]
    for i in range(len(pins) - 1):
        o += line(x + pins[0][0] * w, y + pins[0][1] * h, x + pins[i + 1][0] * w, y + pins[i + 1][1] * h, stroke="#c8553d", sw=1, extra='stroke-dasharray="4 3"')
    for px, py in pins:
        o += circle(x + px * w, y + py * h, 3.4, "#c8553d", sw=1)
    return o


def wall_screen(x, y, w=170, h=100):
    o = rect(x, y, w, h, "#2e2e36", sw=2, rx=3) + rect(x + 5, y + 5, w / 2 - 7, h - 10, "#d8e4c8", sw=0) + rect(x + w / 2 + 2, y + 5, w / 2 - 7, h - 10, "#e8d6c8", sw=0)
    for k, (cx, sk, hc) in enumerate(((x + w * 0.27, "#7c4b2c", "#2b1d14"), (x + w * 0.73, "#eebf98", "#9b958c"))):
        o += path(f"M{cx-24},{y+h-5} Q{cx},{y+h-40} {cx+24},{y+h-5} Z", ["#3d5a80", "#8e5572"][k], sw=1.2)
        o += circle(cx, y + h * 0.42, 15, sk, sw=1.3) + path(f"M{cx-15},{y+h*0.4} Q{cx},{y+h*0.42-24} {cx+15},{y+h*0.4}", hc, sw=1.2)
        o += circle(cx - 5, y + h * 0.42, 1.5, INK, sw=0) + circle(cx + 5, y + h * 0.42, 1.5, INK, sw=0)
        o += path(f"M{cx-4},{y+h*0.42+7} q4,3 8,0", sw=1.2)
    return o + rect(x + w / 2 - 20, y + h, 40, 6, "#4a4a52", sw=1.2)


def suitcase(x, y):
    o = rect(x, y - 50, 40, 50, "#3d5a80", sw=1.8, rx=5) + path(f"M{x+10},{y-50} L{x+10},{y-64} L{x+30},{y-64} L{x+30},{y-50}", sw=2.4)
    for i, (sx, sy, c) in enumerate(((6, -42, "#e9c46a"), (22, -36, "#c8553d"), (10, -20, "#9cc5c9"), (26, -16, "#f4efe6"), (16, -30, "#8e5572"))):
        o += circle(x + sx + 3, y + sy + 3, 5, c, sw=1) if i % 2 else rect(x + sx, y + sy, 10, 8, c, sw=1, rx=1)
    return o + circle(x + 6, y + 2, 3.5, "#333", sw=1) + circle(x + 34, y + 2, 3.5, "#333", sw=1)


def paper_plane(x, y, rot=-12):
    g = poly([(0, 0), (34, 8), (6, 12)], "#fbfaf6", sw=1.4) + poly([(6, 12), (34, 8), (12, 18)], "#e6e0d2", sw=1.2)
    return (f'<g transform="translate({x},{y}) rotate({rot})">{g}</g>'
            + path(f"M{x+40},{y+14} q30,10 54,-4 q20,-12 40,2", stroke="#9a9a9a", sw=1.2, extra='stroke-dasharray="5 5"'))


def hive(x, y):
    o = ""
    for i, c in enumerate(("#e9c46a", "#e0a458", "#e9c46a")):
        o += rect(x - 24, y - 22 - i * 22, 48, 22, c, sw=1.6)
    o += path(f"M{x-30},{y-66} L{x+30},{y-66} L{x+26},{y-76} L{x-26},{y-76} Z", "#9cb8b0", sw=1.6) + rect(x - 8, y - 6, 16, 4, INK, sw=0)
    return o


def bees(x, y, n=7, seed=0):
    rr = random.Random(seed)
    o = ""
    for i in range(n):
        bx, by = x + rr.uniform(-60, 60), y + rr.uniform(-50, 30)
        o += ellipse(bx, by, 3.2, 2.2, "#e9c46a", sw=0.8) + path(f"M{bx-2},{by-2} q-3,-4 -5,-1 M{bx+1},{by-2} q2,-5 5,-2", "#ffffff", sw=0.6)
    return o


def veil_hat(x, y, s=S):
    hx, hy = x + 2 * s, y - 131 * s
    return (ellipse(hx, hy - 14 * s, 26 * s, 6 * s, "#f4efe6", sw=1.6)
            + path(f"M{hx-14*s},{hy-16*s} Q{hx},{hy-34*s} {hx+14*s},{hy-16*s} Z", "#f4efe6", sw=1.4)
            + path(f"M{hx-22*s},{hy-12*s} L{hx-20*s},{hy+18*s} L{hx+20*s},{hy+18*s} L{hx+22*s},{hy-12*s} Z", "#4a4a4a", sw=1, extra='fill-opacity="0.35"'))


def mat(r, X, Z, col):
    return poly([r.p(X, Z), r.p(X + 70, Z), r.p(X + 70, Z + 120), r.p(X, Z + 120)], col, sw=1.4)


def dish(x, y):
    return (line(x, y, x, y - 50, sw=3) + f'<g transform="rotate(-30 {x} {y-60})">' + ellipse(x, y - 60, 30, 14, "#e6e2da", sw=1.8)
            + line(x, y - 60, x, y - 84, sw=1.6) + circle(x, y - 86, 3, "#9a9a9a", sw=1) + "</g>")


def chair_row(x, y, n, col="#588b8b"):
    o = ""
    for i in range(n):
        cx = x + i * 84
        o += rect(cx - 22, y - 112, 44, 56, col, sw=1.6, rx=8)
    return o


def cv_doc(x, y, hair="#c99a45"):
    return (rect(x, y, 24, 30, "#fbf7ee", sw=1.3, rx=1) + rect(x + 3, y + 3, 9, 11, "#cfe3e1", sw=0.8)
            + circle(x + 7.5, y + 9, 2.6, "#f6d5bd", sw=0.5) + path(f"M{x+4.5},{y+8} q3,-5 6,0", hair, sw=0.9)
            + line(x + 14, y + 6, x + 21, y + 6, stroke="#9c8f7c", sw=1) + line(x + 14, y + 10, x + 20, y + 10, stroke="#9c8f7c", sw=1)
            + "".join(line(x + 3, y + 18 + k * 4, x + 21 - (k % 2) * 4, y + 18 + k * 4, stroke="#9c8f7c", sw=1) for k in range(3)))


def contract_doc(x, y):
    return (rect(x, y, 26, 32, "#fbf7ee", sw=1.3, rx=1) + poly([(x + 3, y + 10), (x + 11, y + 10), (x + 7, y + 3)], "#7d4a8a", sw=0.8)
            + circle(x + 11, y + 18, 4.5, "none", stroke="#3d5a80", sw=1.6) + circle(x + 16, y + 18, 4.5, "none", stroke="#7d4a8a", sw=1.6)
            + line(x + 4, y + 27, x + 22, y + 27, stroke="#9c8f7c", sw=1))


def kit_box(x, y):
    return (rect(x, y, 30, 22, "#f1e3c8", sw=1.5, rx=1) + path(f"M{x+15},{y+4} q-7,6 0,14 q7,-8 0,-14 Z", "#4f8a5a", sw=0.9)
            + line(x, y + 6, x + 30, y + 6, stroke="#c9b48f", sw=1))


def watering_can(x, y):
    return (path(f"M{x-12},{y-14} L{x+8},{y-14} L{x+6},{y+4} L{x-10},{y+4} Z", "#588b8b", sw=1.5)
            + line(x + 6, y - 8, x + 26, y - 20, stroke="#588b8b", sw=3.4) + path(f"M{x-10},{y-14} q-10,-10 0,-16", sw=1.6))


def waste_bin(x, y):
    return path(f"M{x-18},{y} L{x+18},{y} L{x+22},{y-44} L{x-22},{y-44} Z", "#9cb8b0", sw=1.8) + ellipse(x, y - 44, 22, 5, "#5c6b73", sw=1.6)


# ------------------------------------------------------------------------------------------
# Ciel, extérieur est
# ------------------------------------------------------------------------------------------
art.append(rect(B.x0, 0, BW, BH, "#d6e6e0", sw=0))
for cx, cy, s_ in ((3050, 55, 1.0), (3950, 30, 1.2), (4750, 90, 1.1), (5120, 420, 0.9), (5110, 760, 0.7)):
    art.append(cloud(cx, cy, s_))
art.append(birds(((3600, 110), (3626, 98), (4900, 210), (4928, 222))))

# ------------------------------------------------------------------------------------------
# Toit-terrasse
# ------------------------------------------------------------------------------------------
roof = Room(OX, ROOF_Y, XE)
art += roof_structure(roof, XP - 300, XE)
roof_shared(roof)
# ruches + apiculteur (humour discret, la biodiversité du site)
for X in (2950, 3030, 3110):
    x, y = roof.p(X, 330)
    roof.add(330, hive(x, y))
p_bee = Person(501, hair="short", hair_color=HAIR["brun"], skin=SKIN[5], top="#f4efe6", bottom="#f4efe6", shoes="#e6dfd2",
               arms="hold_doc", expr="smile")
x, y = roof.p(3060, 150)
roof.add(150, p_bee.render(x, y, 1, S) + veil_hat(x, y) + bees(x + 60, y - 170, 9, 2))
zone("h-ruches", "humour", "Un apiculteur sur le toit", x - 70, y - 225, x + 160, y + 10)
# séance d'étirements
for i, (X, c) in enumerate(((3500, "#b56576"), (3600, "#588b8b"), (3700, "#e9c46a"))):
    roof.add(230, mat(roof, X, 100, c))
    put(roof, rand_person(510 + i, arms="reach" if i != 1 else "cheer", expr="smile", jacket=None, tie=None, badge=None), X + 35, 150, 1)
put(roof, rand_person(513, arms="shrug", expr="talk", top="#4f6d3a", badge=None), 3880, 170, -1)
# déjeuner sur un banc
roof.add(250, roof.box(4060, 250, 160, 40, 36, "#a77b52"))
put(roof, rand_person(514, sit=True, arms="type", expr="laugh"), 4090, 255, 1, key=249)
put(roof, rand_person(515, sit=True, arms="chin", expr="talk"), 4170, 255, -1, key=249)
# technique : CTA, parabole
roof.add(330, roof.box(3600, 310, 180, 80, 90, "#c7c3b8") + "".join(
    line(*roof.p(3610 + i * 18, 310, 12), *roof.p(3610 + i * 18, 310, 80), stroke="#8e8a80", sw=1.4) for i in range(10)))
x, y = roof.p(4380, 330)
roof.add(331, dish(x, y))
# photo de la vue
put(roof, rand_person(516, arms="wave", expr="smile"), 4480, 90, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 6, hds["R"][1] - 6, 14, 10, "#2e2e36", sw=1))
for X, Z, fc in ((2780, 400, -1), (4250, 30, 1)):
    x, y = roof.p(X, Z, 26 if Z == 400 else 0)
    roof.add(Z - 1, pigeon(x, y, fc))
put(roof, rand_person(517, arms="phone", walk=1, expr="talk"), 2760, 80, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
for X, Z in ((3250, 60), (4580, 280)):
    x, y = roof.p(X, Z)
    roof.add(Z, roof.box(X, Z, 100, 40, 34, "#a77b52") + plant(x + 28, y - 30, 0.8, pot="none", seed=X) + plant(x + 72, y - 30, 0.9, pot="none", seed=X + 3))
art.append(roof.render_items())

# ==========================================================================================
# DIRECTION COMMERCIALE INTERNATIONALE
# ==========================================================================================
C, g = storey(N2_Y, "#d3dbdf", "#b98a5a", "herringbone", X0=XP, X1=XE)
art += g
top = N2_Y - 540
art.append(doorway(C, XP, 150, 250))
x, y = C.p(2780, 400, 100)
art.append(world_map(x, y - 120, 300, 150))
for i, X in enumerate((3180, 3240, 3300)):
    x, y = C.p(X, 400, 230)
    art.append(circle(x, y, 15, "#fbfaf6", sw=2)
               + line(x, y, x + 9 * math.cos(math.radians(-90 + i * 120)), y + 9 * math.sin(math.radians(-90 + i * 120)), sw=1.8)
               + line(x, y, x + 6 * math.cos(math.radians(30 + i * 75)), y + 6 * math.sin(math.radians(30 + i * 75)), sw=1.8))
for X in (3380, 4130):
    x, y = C.p(X, 400, 120)
    art.append(window(x, y - 150, 210, 150, seed=X))
    art.append(light_patch(C, X, 210))
x, y = C.p(3730, 400, 110)
art.append(wall_screen(x, y - 120, 190, 110))
for X in (2800, 3600, 4300):
    x, y = C.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#c8553d"))

# sortie par la porte
put(C, rand_person(520, arms="hold_doc", walk=1, expr="neutral"), XP + 50, 200, 1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
workstation(C, 2560, 290, 521, col="#a77b52")
workstation(C, 3480, 300, 522, col="#a77b52", arms="phone", expr="talk")
workstation(C, 4250, 110, 523, facing_viewer=False, col="#a77b52", content="call")
workstation(C, 4130, 300, 524, col="#a77b52", arms="cheer", expr="laugh")
x, y = C.p(4060, 300, 170)
C.add(10, paper_plane(x - 130, y - 40))
zone("h-avion", "humour", "Un avion en papier traverse le bureau", x - 140, y - 70, x + 40, y)

# HUMOUR : le voyageur en décalage horaire
p_jet = rand_person(525, hair="receding", jacket="#2f4858", tie="#a44a3f", arms={"L": [(-17, -84), (-18, -63)], "R": [(24, -80), (34, -64)]},
                    walk=0.6, expr="o", sleep=False)


def sleep_mask(p):
    """Masque de nuit remonté sur le front (posé sur la tête, quelle que soit sa pose)."""
    (ax, ay), (mx, my), (bx, by) = p.head_at(18, 33), p.head_at(44, 25), p.head_at(70, 31)
    return path(f"M{ax:.1f},{ay:.1f} Q{2 * mx - (ax + bx) / 2:.1f},{2 * my - (ay + by) / 2:.1f} {bx:.1f},{by:.1f}", "none", stroke="#c8553d", sw=4.5)


put(C, p_jet, 2830, 50, 1, extra=lambda hds, x, y: suitcase(hds["R"][0] + 2, y) + sleep_mask(p_jet) + zzz(x + 26, y - 190, 0.7))
zone("h-voyageur", "humour", "Un voyageur en plein décalage horaire", *C.p(2780, 50, 240), *C.p(2930, 30))

# SITUATION 08 — l'intermédiaire douteux --------------------------------------------------
TX, TZ = 3060, 170
C.add(TZ, table(C, TX, TZ, 170, 70, col="#e8d5b0"))
xt, yt = C.p(TX, TZ, 66)
C.add(TZ - 0.5, percent_doc(xt + 40, yt - 40) + doc(xt + 82, yt - 32, 22, 28, rot=8) + coffee_cup(xt + 26, yt - 6) + coffee_cup(xt + 140, yt - 8))
px, py = C.p(TX + 70, TZ + 60)
C.add(TZ + 61, chair_back(px, py, "#2f4858"))
put(C, rand_person(530, hair="bun", hair_color=HAIR["noir"], skin=SKIN[3], jacket="#2f4858", top="#f4efe6", badge="#3d5a80", glasses=True,
                   sit=True, arms="chin", expr="o", legwear="pants", age=0), TX + 70, TZ + 60, 1)
p_int = corrupter("intermediaire", arms={"L": [(-10, -86), (14, -82)], "R": [(24, -96), (40, -104)]}, expr="sly", lean=6)
put(C, p_int, TX + 230, TZ - 20, -1, extra=lambda hds, x, y: tablet_photo(hds["R"][0] - 4, hds["R"][1] - 6)
    + rect(hds["L"][0] - 3, hds["L"][1] - 2, 6, 4, "#e9c46a", sw=0.6))
x, y = C.p(TX + 260, TZ - 50)
C.add(TZ - 51, rect(x - 14, y - 18, 30, 18, "#6b2f2a", sw=1.6, rx=3) + line(x - 10, y - 12, x + 12, y - 12, stroke="#c8a04a", sw=1.4))
zone("s08", "risque", "L'intermédiaire douteux", *C.p(TX - 10, TZ - 20, 210), *C.p(TX + 290, TZ - 50))

# LEURRE : visioconférence avec un partenaire étranger
VX, VZ = 3700, 270
C.add(VZ, table(C, VX, VZ, 230, 60, col="#e8d5b0"))
xt, yt = C.p(VX, VZ, 66)
C.add(VZ - 0.5, doc(xt + 40, yt - 24, 22, 24, rot=-6) + rect(xt + 120, yt - 16, 36, 12, "#3a3a42", sw=1.2, rx=2) + coffee_cup(xt + 190, yt - 8))
for i, X in enumerate((3740, 3820, 3900)):
    put(C, rand_person(540 + i, sit=True, back=True, arms="type"), X, VZ - 30, 1)
    C.add(VZ - 41, office_chair(*C.p(X, VZ - 40)))
zone("l-visio", "leurre", "Visioconférence avec un partenaire étranger", *C.p(VX, 400, 240), *C.p(VX + 240, VZ - 40))

# passants et ambiance
put(C, rand_person(545, arms="explain", expr="talk"), 3560, 60, 1)
put(C, rand_person(546, arms="hold_doc", expr="smile"), 3640, 55, -1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
put(C, rand_person(547, arms="carry", walk=1, expr="neutral"), 4000, 40, 1,
    extra=lambda hds, x, y: coffee_cup(hds["R"][0], hds["R"][1] + 2) + coffee_cup(hds["L"][0] + 6, hds["L"][1] + 2, "#e9c46a"))
put(C, rand_person(548, arms="point", expr="talk", hair="hijab"), 2700, 180, 1)
put(C, rand_person(549, arms="chin", expr="neutral"), 4420, 70, -1)
x, y = C.p(2920, 360)
C.add(360, plant(x, y, 1.3, pot="#3d5a80", seed=31))
C.add(380, cabinet(C, 4400, 360, 70, 30, 110, col="#a77b52", drawers=2))
x, y = C.p(4435, 375, 110)
C.add(379, line(x, y, x, y - 14, sw=3) + circle(x, y - 34, 20, "#9cc5c9", sw=1.8) + path(f"M{x-12},{y-44} q8,6 4,14 q10,0 12,8", "#d9c89c", sw=1.2)
      + path(f"M{x-22},{y-34} Q{x},{y-10} {x+22},{y-34}", "none", sw=1.4))
art.append(C.render_items())

# ==========================================================================================
# RESSOURCES HUMAINES
# ==========================================================================================
R, g = storey(N1_Y, "#ead7c7", "#d8b583", "wood", X0=XP, X1=XE)
art += g
top = N1_Y - 540
art.append(doorway(R, XP, 150, 250))
for X in (2980, 3740):
    x, y = R.p(X, 400, 120)
    art.append(window(x, y - 150, 200, 150, seed=X + 3))
    art.append(light_patch(R, X, 200))
x, y = R.p(3300, 400, 120)
art.append(pinboard(x, y - 90, 130, 80, seed=9))
x, y = R.p(4250, 400, 120)
art.append(frame_art(x, y - 100, 120, 95, 0))
x, y = R.p(2560, 400, 140)
art.append(frame_art(x, y - 80, 100, 80, 1))
for X in (2900, 3700, 4350):
    x, y = R.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#e0a458"))

# LEURRE : candidats en attente d'entretien (+ un « proche » discret, indice de la situation 02)
x, y = R.p(2520, 330)
R.add(331, chair_row(x + 20, y, 4))
cands = [dict(arms="write", expr="nervous"), dict(arms="type", expr="neutral"), dict(arms="chin", expr="smile")]
for i, kw in enumerate(cands):
    put(R, rand_person(560 + i, sit=True, jacket="#2f4858" if i == 0 else None, badge=None, **kw), 2540 + i * 84, 330, 1,
        extra=None if kw["arms"] == "chin" else (lambda hds, x, y: doc(hds["R"][0] - 10, hds["R"][1] - 10, 18, 14, lines=2)))
p_rel = Person(563, hair="slick", hair_color=FOX_HAIR, skin=FOX_SKIN, streak=True, nose="pointy", top="#9cb8b0", sit=True,
               arms="phone", expr="neutral", badge=None, build=0.92)
put(R, p_rel, 2540 + 3 * 84, 330, -1, extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
zone("l-candidats", "leurre", "Des candidats attendent leur entretien", *R.p(2500, 330, 210), *R.p(2860, 320))
put(R, rand_person(564, hair="hijab", arms="hold_doc", expr="smile", badge="#3d5a80"), 2480, 190, 1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
workstation(R, 2860, 120, 565, facing_viewer=False, col="#c9a27a", content="table")

# SITUATION 02 — le recrutement de complaisance -----------------------------------------------
MX, MZ = 3160, 170
R.add(MZ, desk(R, MX, MZ, 200, 80, col="#a77b52"))
xd, yd = R.p(MX, MZ, 68)
R.add(MZ - 0.5, monitor_front(xd + 160, yd - 70, content="table", seed=8) + doc(xd + 70, yd - 30, 24, 30, rot=-6) + plant(xd + 20, yd - 4, 0.45, seed=14))
px, py = R.p(MX + 100, MZ + 70)
R.add(MZ + 71, chair_back(px, py, "#8e5572"))
put(R, rand_person(570, hair="short", hair_color=HAIR["gris"], skin=SKIN[4], jacket="#355c4b", top="#f4efe6", badge="#3d5a80", sit=True,
                   arms="write", expr="neutral", age=1, beard=True), MX + 100, MZ + 70, -1)
p_par = corrupter("partenaire", arms={"L": [(-6, -88), (14, -94)], "R": [(22, -86), (38, -84)]}, expr="smile")
put(R, p_par, MX - 50, MZ - 10, 1, extra=lambda hds, x, y: cv_doc(hds["R"][0] - 4, hds["R"][1] - 14, hair=FOX_HAIR) + contract_doc(hds["L"][0] - 6, hds["L"][1] - 16))
zone("s02", "risque", "Le recrutement de complaisance", *R.p(MX - 110, MZ - 10, 210), *R.p(MX + 205, MZ - 10))

# LEURRE : accueil d'un nouvel arrivant (kit d'accueil)
put(R, rand_person(575, hair="bob", jacket="#6b4e71", badge="#3d5a80", arms="give2", expr="smile"), 3800, 130, 1,
    extra=lambda hds, x, y: kit_box(hds["R"][0] - 18, hds["R"][1] - 16))
put(R, rand_person(576, hair="afro", hair_color=HAIR["noir"], badge="#3d5a80", arms="offer", expr="laugh", age=0), 3890, 120, -1,
    extra=lambda hds, x, y: rect(hds["L"][0] - 18, hds["L"][1] - 6, 26, 18, "#5c6b73", sw=1.4, rx=2))
zone("l-accueil", "leurre", "Accueil d'un nouvel arrivant avec son kit", *R.p(3740, 130, 210), *R.p(3950, 110))

# HUMOUR : la plante trop arrosée
x, y = R.p(4330, 320)
R.add(321, plant(x, y, 1.2, pot="#c8553d", seed=41) + ellipse(x + 6, y + 4, 40, 7, "#9cc5c9", sw=1.2)
      + path(f"M{x+10},{y-22} q4,10 2,22 M{x-8},{y-22} q-6,10 -4,22", stroke="#7fb0c9", sw=2))
put(R, rand_person(580, arms="offer", expr="worried"), 4250, 330, 1, extra=lambda hds, x, y: watering_can(hds["R"][0] + 6, hds["R"][1] + 6))
zone("h-arrosage", "humour", "Une plante beaucoup trop arrosée", *R.p(4200, 330, 220), *R.p(4400, 310))

# PERSONNAGE RÉCURRENT : cherche son badge dans une corbeille
p_rec = Person(24, hair="afro", hair_color=HAIR["roux"], skin=SKIN[1], top="#d9a032", bottom="#2f6b6b", scarf="#e2552b", hat="beret",
               arms={"L": [(4, -70), (22, -46)], "R": [(22, -72), (36, -48)]}, expr="surprised", lean=24)
put(R, p_rec, 4380, 60, 1)
x, y = R.p(4430, 55)
R.add(55, waste_bin(x, y) + doc(x - 44, y - 6, 16, 12, rot=-30, lines=1) + doc(x + 22, y - 4, 14, 12, rot=25, lines=1))
zone("r-recurrent-2", "recurrent", "Le personnage récurrent cherche son badge dans une corbeille", *R.p(4340, 60, 170), *R.p(4470, 40))

# postes, ballon d'assise, passants
workstation(R, 3400, 300, 585, col="#c9a27a", arms="type")
workstation(R, 3990, 300, 586, col="#c9a27a", arms="phone", expr="talk")
x, y = R.p(3480, 360)
R.add(355, circle(x - 4, y - 30, 32, "#c8553d", sw=1.8) + path(f"M{x-24},{y-48} q14,-8 30,0", stroke="#f4efe6", sw=2))
put(R, rand_person(587, arms="crossed", expr="talk"), 3560, 60, 1)
put(R, rand_person(588, arms="hips", expr="laugh"), 3640, 50, -1)
put(R, rand_person(589, arms="hold_doc", walk=1, expr="neutral"), 2980, 40, 1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
x, y = R.p(4150, 360)
R.add(360, printer(x, y))
put(R, rand_person(590, arms="crossed", expr="tired"), 4230, 320, -1)
art.append(R.render_items())

# ------------------------------------------------------------------------------------------
# Structure : cloison ouest (raccord bloc 01), dalles, pignon est et façade
# ------------------------------------------------------------------------------------------
art += slabs(B.x0 - 20, GB)
for oy in (N2_Y, N1_Y):
    art.append(wall_section(OX + XP - 40, oy - 540, oy + 1, 40))
# façade est (face extérieure, vue en biais) + fenêtres
art.append(poly([(GB, ROOF_Y - 40), (GB + 100, ROOF_Y - 280), (GB + 100, BH + 400), (GB, BH + 400)], "#e2cfae", sw=2.2))
for oy in (N2_Y, N1_Y):
    for z0, z1 in ((60, 170), (230, 340)):
        pts_ = [(GB + DX * z0, oy - DY * z0 - 150), (GB + DX * z1, oy - DY * z1 - 150),
                (GB + DX * z1, oy - DY * z1 - 380), (GB + DX * z0, oy - DY * z0 - 380)]
        art.append(poly(pts_, "#bcd6d9", sw=2) + line((pts_[0][0] + pts_[1][0]) / 2, (pts_[0][1] + pts_[1][1]) / 2,
                                                      (pts_[2][0] + pts_[3][0]) / 2, (pts_[2][1] + pts_[3][1]) / 2, sw=1.6))
    art.append(line(GB, oy + 18, GB + 100, oy + 18 - 240, stroke="#b8a586", sw=3))
art.append(wall_section(GA, ROOF_Y - 40, BH + 20, 45))
art.append("".join(footbridge()))                  # objet de raccord avec le bloc 03
art.append(crown_tree(5260, 3000, 1180, 230, 8))   # objet de raccord avec le bloc 03

B.write()
