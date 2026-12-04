"""Bloc 04 — Laboratoire R&D (coupe) : toit (serre de recherche, cheminées des sorbonnes), laboratoire de
biologie avec son coin repas, laboratoire d'analyse avec vestiaire et chambre froide.

Aucune situation à risque : zone riche et « innocente », entrée du regard (plan, §4.1).
Leurres : déjeuner entre collègues (coin repas) ; un auditeur qualité contrôle et valide les cahiers de
laboratoire (documents contrôlés et validés).
Humour : chercheur emmitouflé, givré, qui sort de la chambre froide ; file d'attente au micro-ondes ;
plante de la serre qui a beaucoup trop poussé.
Personnage récurrent : fouille les poches des blouses du vestiaire, à la recherche de son badge.

Emprise dans le master : colonne 3, ligne 0 (repère global). Bord droit du master.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from toonperson import use_toon

Person = use_toon()   # bloc dessiné avec le nouveau générateur : tous les personnages sont des ToonPerson

B = Block(4, 3, 0, "Laboratoire R&D : serre, laboratoire de biologie, laboratoire d'analyse")
zone, art = B.zone, B.art
XL0, XL1 = 7885, 9935          # murs intérieurs ouest et est du laboratoire (X pièce, repère commun)
GW = OX + XL0 - 45             # x écran du nu extérieur du pignon ouest
GA = OX + XL1                  # x écran du nu intérieur du pignon est
GB = GA + 45
STAFF = "#3d5a80"
LIQ = ["#9cc5c9", "#e9c46a", "#c8553d", "#7fb069", "#b56576"]


# ------------------------------------------------------------------------------------------
# Objets propres au bloc
# ------------------------------------------------------------------------------------------
def flask(x, y, col, s=1.0):
    """Erlenmeyer (y = fond)."""
    o = path(f"M{x-4*s},{y-24*s} L{x-4*s},{y-14*s} L{x-11*s},{y} L{x+11*s},{y} L{x+4*s},{y-14*s} L{x+4*s},{y-24*s} Z", "#eef5f4", sw=1.2)
    o += path(f"M{x-7.5*s},{y-6*s} L{x-11*s},{y} L{x+11*s},{y} L{x+7.5*s},{y-6*s} Z", col, sw=0)
    return o + path(f"M{x-4*s},{y-24*s} L{x-4*s},{y-14*s} L{x-11*s},{y} L{x+11*s},{y} L{x+4*s},{y-14*s} L{x+4*s},{y-24*s}", sw=1.2)


def beaker(x, y, col, s=1.0):
    return (rect(x - 7 * s, y - 18 * s, 14 * s, 18 * s, "#eef5f4", sw=1.1) + rect(x - 7 * s, y - 9 * s, 14 * s, 9 * s, col, sw=0)
            + rect(x - 7 * s, y - 18 * s, 14 * s, 18 * s, "none", sw=1.1))


def tube_rack(x, y, n=6, seed=0):
    rr = random.Random(seed)
    o = rect(x, y - 6, n * 6 + 4, 6, "#e0a458", sw=1)
    for k in range(n):
        o += rect(x + 3 + k * 6, y - 20, 4, 16, "#eef5f4", sw=0.8) + rect(x + 3 + k * 6, y - 12, 4, 8, rr.choice(LIQ), sw=0)
    return o


def microscope(x, y):
    return (rect(x - 12, y - 5, 26, 5, "#4a4a52", sw=1.2) + path(f"M{x+8},{y-5} L{x+8},{y-30} Q{x+8},{y-38} {x},{y-40}", stroke="#4a4a52", sw=4)
            + f'<g transform="rotate(-25 {x} {y-40})">' + rect(x - 4, y - 56, 8, 22, "#e6e2da", sw=1.2) + "</g>"
            + rect(x - 10, y - 18, 16, 3, "#9a9a9a", sw=0.8))


def bench(r, X, Z, w, d=70, shelf_top=True, seed=0):
    """Paillasse : caisson, plan de travail sombre, étagère à réactifs au-dessus."""
    rr = random.Random(seed)
    o = r.box(X, Z, w, d, 84, "#e6e2da") + r.box(X - 4, Z - 2, w + 8, d + 4, 6, "#3a3f46", Y=84)
    x, y = r.p(X, Z)
    for k in range(int(w // 60)):
        o += rect(x + 8 + k * 60, y - 76, 50, 60, "#d9d4ca", sw=1.1) + rect(x + 28 + k * 60, y - 70, 10, 3, "#6d675e", sw=0.6)
    if shelf_top:
        for px in (X + 10, X + w - 16):
            o += r.box(px, Z + d / 2 - 3, 6, 6, 70, "#9a9a9a", Y=90)
        o += r.box(X, Z + d / 2 - 12, w, 24, 5, "#cfc8bb", Y=160)
        xs, ys = r.p(X, Z + d / 2 - 12, 165)
        bx = xs + 8
        while bx < xs + w - 14:
            col = rr.choice(["#7a5a3a", "#eef5f4", "#3d5a80", "#e6e2da"])
            hh = rr.uniform(14, 24)
            o += rect(bx, ys - hh, 9, hh, col, sw=0.9) + rect(bx + 2, ys - hh - 4, 5, 4, "#2e2e36", sw=0.6)
            bx += rr.uniform(11, 17)
    return o


def bench_top(r, X, Z, w, d, items):
    """Verrerie et petits appareils posés sur une paillasse : items = [(dx, kind, couleur)]."""
    x, y = r.p(X, Z + d * 0.45, 90)
    o = ""
    for dx, kind, col in items:
        if kind == "flask":
            o += flask(x + dx, y, col)
        elif kind == "beaker":
            o += beaker(x + dx, y, col)
        elif kind == "rack":
            o += tube_rack(x + dx, y, seed=int(dx))
        elif kind == "micro":
            o += microscope(x + dx, y)
        elif kind == "screen":
            o += monitor_front(x + dx, y - 4, content="chart", seed=int(dx))
    return o


def fume_hood(r, X, Z, w=150):
    """Sorbonne contre le mur du fond : caisson, vitre relevée, gaine vers le plafond."""
    o = r.box(X, Z, w, 70, 84, "#d9d4ca") + r.box(X, Z, w, 70, 130, "#e6e2da", Y=84) + r.box(X, Z, w, 70, 26, "#cfc8bb", Y=214)
    x, y = r.p(X, Z, 214)
    o += rect(x + 8, y + 16, w - 16, 70, "#cfe3e1", sw=1.6, extra='fill-opacity="0.8"') + rect(x + 8, y + 80, w - 16, 8, "#9a9a9a", sw=1.2)
    o += flask(x + 40, y + 126, "#7fb069") + beaker(x + 80, y + 126, "#e9c46a") + rect(x + 100, y + 108, 26, 18, "#4a4a52", sw=1)
    xt, yt = r.p(X + w / 2 - 16, Z + 35, 240)
    o += rect(xt, yt - 80, 32, 80, "#b7b0a2", sw=1.6)
    return o


def safety_signs(x, y):
    """Douche de sécurité et lave-œil : pictogrammes verts, sans texte."""
    o = rect(x, y, 34, 34, "#4f8a5a", sw=1.4, rx=2) + circle(x + 17, y + 12, 5, "#f4f4f0", sw=0)
    o += path(f"M{x+8},{y+30} q9,-12 18,0", "#f4f4f0", stroke="#f4f4f0", sw=1)
    o += rect(x + 44, y, 34, 34, "#4f8a5a", sw=1.4, rx=2) + ellipse(x + 61, y + 17, 11, 6, "#f4f4f0", sw=0) + circle(x + 61, y + 17, 3, "#4f8a5a", sw=0)
    return o


def shower(x, y_ceiling, y):
    return (line(x, y_ceiling, x, y - 190, stroke="#4f8a5a", sw=3) + path(f"M{x-14},{y-190} Q{x},{y-206} {x+14},{y-190} Z", "#4f8a5a", sw=1.4)
            + line(x + 10, y - 150, x + 10, y - 110, stroke="#4f8a5a", sw=2) + circle(x + 10, y - 104, 4, "#e9c46a", sw=1))


def hplc(r, X, Z):
    """Chaîne d'analyse : colonne de modules empilés, petit écran."""
    o = r.box(X, Z, 70, 60, 70, "#e6e2da")
    for k in range(3):
        o += r.box(X + 4, Z + 4, 62, 52, 34, ["#d9d4ca", "#cfc8bb", "#e6e2da"][k], Y=70 + k * 34)
    x, y = r.p(X + 4, Z + 4, 172)
    o += rect(x + 8, y + 8, 30, 18, "#9cc5c9", sw=1) + path(f"M{x+10},{y+22} l6,-8 l4,4 l6,-10 l4,6", stroke="#c8553d", sw=1)
    o += "".join(rect(x + 44, y + 40 + k * 34, 10, 8, "#7fb069" if k != 1 else "#e9c46a", sw=0.8) for k in range(3))
    return o


def robot_arm(x, y):
    """Bras robot de pipetage dans sa vitrine."""
    return (rect(x - 50, y - 120, 100, 120, "#cfe3e1", sw=1.8, extra='fill-opacity="0.55"') + rect(x - 50, y - 10, 100, 10, "#4a4a52", sw=1.2)
            + path(f"M{x-30},{y-10} L{x-30},{y-70} L{x+10},{y-90} L{x+18},{y-60}", stroke="#e0a458", sw=7)
            + circle(x - 30, y - 70, 5, "#4a4a52", sw=1) + circle(x + 10, y - 90, 5, "#4a4a52", sw=1)
            + line(x + 18, y - 60, x + 18, y - 44, stroke="#9a9a9a", sw=2) + tube_rack(x + 4, y - 10, 5, seed=9))


def coat_rack(x, y, n=5, seed=0):
    rr = random.Random(seed)
    o = line(x - 10, y - 170, x + n * 34 + 10, y - 170, sw=3)
    for k in range(n):
        cx = x + 14 + k * 34
        o += path(f"M{cx-14},{y-160} L{cx-18},{y-80} L{cx+18},{y-80} L{cx+14},{y-160} Q{cx},{y-176} {cx-14},{y-160} Z", "#f4f2ec", sw=1.5)
        o += line(cx, y - 166, cx, y - 82, stroke="#c9c4b8", sw=1) + rect(cx + 4, y - 128, 9, 8, "#e6e2da", sw=0.8)
        if rr.random() < 0.5:
            o += line(cx + 6, y - 130, cx + 8, y - 140, stroke=rr.choice(["#3d5a80", "#c8553d"]), sw=1.6)
    return o


def cold_door(r, X, Z0, Z1, h=220):
    """Porte de chambre froide (mur gauche de la pièce, en X) : épaisse, poignée, givre, pictogramme flocon."""
    a, b, c, d = r.p(X, Z0), r.p(X, Z1), r.p(X, Z1, h), r.p(X, Z0, h)
    o = poly([a, b, c, d], "#e8eef0", sw=2.2)
    mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
    o += rect(mx + 12, my - 4, 6, 24, "#9a9a9a", sw=1)
    for k in range(3):   # flocon
        ang = math.radians(k * 60)
        o += line(mx - 8 * math.cos(ang), my - 40 - 8 * math.sin(ang), mx + 8 * math.cos(ang), my - 40 + 8 * math.sin(ang), stroke="#3d5a80", sw=1.6)
    return o


def frost_cloud(x, y):
    return "".join(circle(x + dx, y + dy, rr_, "#f4f8fa", sw=1, extra='fill-opacity="0.85"')
                   for dx, dy, rr_ in ((-10, 0, 14), (8, -8, 12), (22, 2, 10), (-24, 8, 9)))


def microwave(x, y):
    return (rect(x - 30, y - 34, 60, 34, "#e6e2da", sw=1.6, rx=3) + rect(x - 25, y - 29, 34, 24, "#2e2e36", sw=1)
            + rect(x + 14, y - 28, 10, 6, "#7fb069", sw=0.6) + circle(x + 19, y - 14, 3, "#9a9a9a", sw=0.6))


def lunch_plate(x, y, col):
    return ellipse(x, y, 13, 4, "#fbfaf6", sw=1.1) + ellipse(x, y - 1.5, 7, 2.4, col, sw=0)


def greenhouse(r, X, Z, w, d, h):
    o = r.box(X, Z, w, d, h, "#cfe3e1", top="#dcebe8", side="#b9d2cf")
    x0, y0 = r.p(X, Z)
    for k in range(1, int(w // 50)):
        o += line(x0 + k * 50, y0, x0 + k * 50, y0 - h, sw=1.2)
    o += line(x0, y0 - h * 0.5, x0 + w, y0 - h * 0.5, sw=1)
    return o


def stack(x, y, h=90):
    return (rect(x - 10, y - h, 20, h, "#b7b0a2", sw=1.6) + ellipse(x, y - h, 10, 3.5, "#8e8a80", sw=1.2)
            + path(f"M{x-2},{y-h-6} q-8,-12 2,-22 q10,-10 0,-24", stroke="#cfd2d4", sw=2.4, extra='opacity="0.8"'))


# ------------------------------------------------------------------------------------------
# Ciel, extérieurs
# ------------------------------------------------------------------------------------------
art.append(rect(B.x0, 0, BW, BH, "#d6e6e0", sw=0))
for cx, cy, s_ in ((7930, 120, 0.9), (8700, 30, 0.8), (9600, 55, 1.0), (10340, 260, 0.7), (7920, 520, 0.6)):
    art.append(cloud(cx, cy, s_))
art.append(birds(((9100, 90), (9124, 78), (10320, 400), (10344, 412))))

# ------------------------------------------------------------------------------------------
# Toit : serre de recherche, cheminées des sorbonnes, station météo
# ------------------------------------------------------------------------------------------
roof = Room(OX, ROOF_Y, XL1)
art += roof_structure(roof, XL0 - 45, XL1 + 45)
GX = XL0 + 120
roof.add(330, greenhouse(roof, GX, 160, 520, 180, 120))
for k in range(5):     # cultures dans la serre
    x, y = roof.p(GX + 50 + k * 95, 250, 0)
    roof.add(251, plant(x, y, 0.55, pot="#c8553d", seed=60 + k))
# HUMOUR : une plante a beaucoup trop poussé et passe par le toit de la serre
x, y = roof.p(GX + 430, 200)
v = 0.68   # la tige perce le toit de la serre sans sortir de l'image
roof.add(199, plant(x, y, 0.8, pot="#c8553d", seed=71)
         + path(f"M{x},{y-40} C{x-10},{y-120*v} {x+30},{y-150*v} {x+12},{y-200*v} S{x+40},{y-250*v} {x+20},{y-262*v}", stroke="#5f8a4a", sw=5)
         + "".join(ellipse(x + dx, y + dy * v, 11, 5, "#7fa868", sw=1.1, extra=f'transform="rotate({a} {x + dx} {y + dy * v})"')
                   for dx, dy, a in ((-6, -110, -30), (24, -150, 25), (8, -200, -20), (34, -236, 30), (14, -258, -10))))
put(roof, rand_person(700, arms="offer", expr="o", outfit="labcoat", badge=STAFF, hair="bun", glasses=True), GX + 330, 90, 1,
    extra=lambda hds, x, y: path(f"M{hds['R'][0]-6},{hds['R'][1]-10} L{hds['R'][0]+14},{hds['R'][1]-10} L{hds['R'][0]+10},{hds['R'][1]+4} L{hds['R'][0]-2},{hds['R'][1]+4} Z", "#588b8b", sw=1.2))
zone("h-serre", "humour", "Une plante de la serre a beaucoup trop poussé", *roof.p(GX + 300, 200, 200), *roof.p(GX + 520, 80))
# cheminées des sorbonnes, station météo, pause thé avec vue
for X in (XL0 + 900, XL0 + 1020, XL0 + 1140):
    x, y = roof.p(X, 320)
    roof.add(320, stack(x, y))
x, y = roof.p(XL0 + 1500, 360)
roof.add(360, line(x, y, x, y - 150, sw=2.4) + path(f"M{x},{y-150} l-20,-4 M{x},{y-150} l20,-4", sw=2)
         + "".join(circle(x + dx, y - 154, 4, "#e6e2da", sw=1) for dx in (-22, 22)) + rect(x - 8, y - 110, 16, 22, "#f4f2ec", sw=1.2))
put(roof, rand_person(701, arms="carry", expr="smile", outfit="labcoat", badge=STAFF, hair="short", age=1), XL0 + 1720, 120, -1,
    extra=lambda hds, x, y: coffee_cup(hds["R"][0], hds["R"][1] + 2))
put(roof, rand_person(702, arms="explain", expr="talk", badge=STAFF, hair="long", jacket="#6b4e71"), XL0 + 1800, 90, -1)
x, y = roof.p(XL0 + 1300, 400, 26)
roof.add(399, pigeon(x, y, 1))
put(roof, rand_person(703, arms="hold_doc", expr="neutral", vest=True, hat="cap", badge=None), XL0 + 1080, 230, -1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26, "#5c6b73", sw=1.2, rx=2))
put(roof, rand_person(704, arms="phone", expr="talk", outfit="labcoat", badge=STAFF, hair="bob"), XL0 + 760, 60, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
put(roof, rand_person(705, arms="cheer", expr="smile", badge=STAFF, hair="afro", outfit="tshirt"), XL0 + 1340, 70, 1)
art.append(roof.render_items())

# ==========================================================================================
# LABORATOIRE DE BIOLOGIE (étage haut) + coin repas
# ==========================================================================================
L, g = storey(N2_Y, "#e4ebe8", "#b8c4c0", "concrete", X0=XL0, X1=XL1)
art += g
top = N2_Y - 540
for X in (XL0 + 40, XL0 + 220, XL0 + 400):
    L.add(400, fume_hood(L, X, 330))
x, y = L.p(XL0 + 610, 400, 140)
art.append(safety_signs(x, y - 40))
x, y = L.p(XL0 + 640, 380)
art.append(shower(x, top + 30, y))
for X in (XL0 + 760, XL0 + 1700):
    x, y = L.p(X, 400, 120)
    art.append(window(x, y - 150, 200, 150, seed=X))
    art.append(light_patch(L, X, 200))
for X in (XL0 + 300, XL0 + 900, XL1 - 300):
    x, y = L.p(X, 220, 300)
    art.append(line(x, top, x, y + 20, sw=1.4) + rect(x - 50, y + 20, 100, 8, "#f4f4f0", sw=1.4))

# chercheur à une sorbonne (de dos)
put(L, rand_person(710, back=True, arms="type", outfit="labcoat", badge=STAFF, hair="ponytail"), XL0 + 300, 300, 1)
# paillasse centrale
BX, BZ = XL0 + 250, 150
L.add(BZ + 70, bench(L, BX, BZ, 620, 70, seed=3))
L.add(BZ - 0.5, bench_top(L, BX, BZ, 620, 70, [(40, "flask", LIQ[3]), (70, "beaker", LIQ[1]), (110, "rack", ""), (190, "micro", ""),
                                               (300, "flask", LIQ[4]), (340, "beaker", LIQ[0]), (420, "screen", ""), (520, "rack", ""),
                                               (580, "flask", LIQ[2])]))
put(L, rand_person(711, arms="write", expr="neutral", outfit="labcoat", badge=STAFF, glasses=True, hair="hijab"), BX + 120, BZ + 110, 1,
    key=BZ + 110)
put(L, rand_person(712, arms="chin", expr="thinking", outfit="labcoat", badge=STAFF, glasses=True, hair="afro"), BX + 450, BZ + 110, -1,
    key=BZ + 110)
put(L, rand_person(713, arms="hold_doc", expr="smile", outfit="labcoat", badge=STAFF, glasses=True, hair="short"), BX + 200, BZ - 60, 1,
    extra=lambda hds, x, y: flask(hds["R"][0] + 4, hds["R"][1] + 6, LIQ[0], 0.9))
put(L, rand_person(714, arms="explain2", expr="talk", outfit="labcoat", badge=STAFF, glasses=True, hair="bob"), BX + 360, BZ - 70, -1)
put(L, rand_person(715, arms="type", sit=True, outfit="labcoat", badge=STAFF, hair="receding", age=1), BX + 560, BZ - 50, -1)
L.add(BZ - 51, office_chair(*L.p(BX + 560, BZ - 50), facing=-1))
put(L, rand_person(716, walk=1, arms="carry", expr="neutral", outfit="labcoat", badge=STAFF, hair="spiky"), XL0 + 140, 40, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 18, hds["R"][1] - 6, 30, 12, "#e6e2da", sw=1.2) + tube_rack(hds["R"][0] - 14, hds["R"][1] - 6, 4, seed=2))

# allée : discussions, chariot d'échantillons
put(L, rand_person(717, arms="explain", expr="talk", outfit="labcoat", badge=STAFF, hair="long"), XL0 + 960, 70, -1)
put(L, rand_person(718, arms="crossed", expr="smile", badge=STAFF, hair="short", hair_color=HAIR["gris"], age=1, jacket="#355c4b"), XL0 + 880, 60, 1)
put(L, rand_person(719, walk=1, arms="hold_doc", expr="neutral", outfit="labcoat", badge=STAFF, hair="bun", glasses=True), XL0 + 1130, 250, -1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))

# cloison vitrée du coin repas
KX = XL0 + 1260
L.add(380.5, L.box(KX, 30, 10, 350, 220, "#cfe3e1", side="#b9d2cf"))
L.add(381, L.box(KX + 30, 330, 360, 60, 90, "#c9a27a") + L.box(KX + 30, 330, 360, 60, 6, "#e8d5b0", Y=90))
x, y = L.p(KX + 60, 360, 96)
L.add(329.5, microwave(x + 40, y) + coffee_cup(x + 110, y) + coffee_cup(x + 130, y) + plant(x + 300, y, 0.5, seed=12))
x, y = L.p(KX + 230, 400, 170)
art.append(frame_art(x, y - 70, 90, 70, 1))
# HUMOUR : la file d'attente au micro-ondes
for k, (dz, ex, hair) in enumerate(((260, "tired", "bun"), (215, "neutral", "short"), (170, "worried", "long"))):
    put(L, rand_person(720 + k, arms="carry", expr=ex, badge=STAFF, hair=hair), KX + 110 + k * 26, dz, 1,
        extra=lambda hds, x, y: rect(hds["R"][0] - 12, hds["R"][1] - 4, 24, 8, "#e6e2da", sw=1.1, rx=3))
put(L, rand_person(724, back=True, arms="type", badge=STAFF, hair="ponytail"), KX + 300, 290, 1)
zone("h-micro-ondes", "humour", "La file d'attente au micro-ondes", *L.p(KX + 80, 330, 230), *L.p(KX + 220, 160))
# LEURRE : déjeuner entre collègues
TX, TZ = KX + 300, 120
L.add(TZ, table(L, TX, TZ, 280, 80, col="#e8d5b0"))
xt, yt = L.p(TX, TZ + 40, 66)
L.add(TZ - 0.5, lunch_plate(xt + 50, yt, "#7fb069") + lunch_plate(xt + 110, yt + 4, "#e0a458") + lunch_plate(xt + 180, yt, "#c8553d")
      + lunch_plate(xt + 240, yt + 4, "#7fb069") + rect(xt + 140, yt - 22, 10, 22, "#9cc5c9", sw=1) + coffee_cup(xt + 80, yt - 2))
for k, (X, Z, fc, kw) in enumerate(((TX + 60, TZ + 130, 1, dict(arms="type", expr="laugh", hair="afro")),
                                     (TX + 200, TZ + 130, -1, dict(arms="explain", expr="talk", hair="bob")),
                                     (TX + 70, TZ - 30, 1, dict(arms="type", expr="smile", hair="slick", outfit="labcoat")),
                                     (TX + 210, TZ - 30, -1, dict(arms="chin", expr="laugh", hair="hijab")))):
    put(L, rand_person(725 + k, sit=True, badge=STAFF, **kw), X, Z, fc)
    L.add(Z + 0.5, office_chair(*L.p(X, Z), col="#c8553d", facing=fc))
zone("l-dejeuner", "leurre", "Déjeuner entre collègues", *L.p(TX, TZ + 140, 210), *L.p(TX + 280, TZ - 40))
art.append(L.render_items())

# ==========================================================================================
# LABORATOIRE D'ANALYSE (étage bas) : vestiaire, instruments, réunion, audit, chambre froide
# ==========================================================================================
N, g = storey(N1_Y, "#e8e4dc", "#c3cbc7", "concrete", X0=XL0, X1=XL1)
art += g
top = N1_Y - 540
for X in (XL0 + 400, XL0 + 1100, XL0 + 1600):
    x, y = N.p(X, 220, 300)
    art.append(line(x, top, x, y + 20, sw=1.4) + rect(x - 50, y + 20, 100, 8, "#f4f4f0", sw=1.4))
x, y = N.p(XL0 + 820, 400, 130)
art.append(whiteboard(x, y - 110, 180, 100))
x, y = N.p(XL0 + 1080, 400, 220)
art.append(clock(x, y))

# vestiaire
x, y = N.p(XL0 + 60, 390)
N.add(390, coat_rack(x, y, 5, seed=4))
N.add(388, cabinet(N, XL0 + 260, 340, 60, 40, 150, col="#b7b0a2", drawers=3))
# PERSONNAGE RÉCURRENT : fouille les poches des blouses du vestiaire
p_rec = Person(24, hair="afro", hair_color=HAIR["roux"], skin=SKIN[1], top="#d9a032", bottom="#2f6b6b", scarf="#e2552b", hat="beret",
               # de dos, tourné vers les blouses, une main dans une poche (face à nous, les deux mains levées
               # faisaient penser à quelqu'un qu'on braque)
               back=True, arms={"L": [(-17, -84), (-18, -63)], "R": [(22, -104), (30, -120)]}, expr="surprised")
put(N, p_rec, XL0 + 160, 300, -1)
zone("r-recurrent-4", "recurrent", "Le personnage récurrent fouille les poches des blouses", *N.p(XL0 + 100, 300, 220), *N.p(XL0 + 260, 290))
put(N, rand_person(740, arms="crossed", expr="neutral", outfit="labcoat", badge=STAFF, hair="long", glasses=True), XL0 + 120, 140, 1)

# instruments : chaîne d'analyse, robot de pipetage, poste de traitement
for k, X in enumerate((XL0 + 380, XL0 + 460, XL0 + 540)):
    N.add(330, hplc(N, X, 320))
x, y = N.p(XL0 + 700, 330, 84)
N.add(331, bench(N, XL0 + 640, 300, 200, 60, shelf_top=False, seed=6))
N.add(299, robot_arm(x + 40, y + 8))
put(N, rand_person(741, arms="type", sit=True, outfit="labcoat", badge=STAFF, hair="short", hair_color=HAIR["noir"]), XL0 + 500, 220, 1)
N.add(219, office_chair(*N.p(XL0 + 500, 220)))
N.add(221, desk(N, XL0 + 450, 230, 160, 70, col="#e6e2da"))
x, y = N.p(XL0 + 450, 260, 68)
N.add(229.5, monitor_front(x + 110, y - 2, content="chart", seed=3) + doc(x + 20, y - 20, 18, 22, rot=-5))

# réunion d'équipe au tableau
put(N, rand_person(742, arms="point", expr="talk", outfit="labcoat", badge=STAFF, hair="bun"), XL0 + 900, 320, -1)
put(N, rand_person(743, arms="crossed", expr="neutral", badge=STAFF, hair="receding", jacket="#4a4a52", age=1), XL0 + 820, 230, 1)
put(N, rand_person(744, arms="write", expr="smile", outfit="labcoat", badge=STAFF, hair="ponytail"), XL0 + 990, 220, -1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 10, hds["R"][1] - 10, 18, 14, lines=2))

# LEURRE : un auditeur qualité contrôle et valide les cahiers de laboratoire
AX, AZ = XL0 + 1150, 150
N.add(AZ, table(N, AX, AZ, 220, 70, col="#e8d5b0"))
xt, yt = N.p(AX, AZ + 35, 66)
N.add(AZ - 0.5, binder(xt + 30, yt - 2, "#3d5a80", 10, 30) + binder(xt + 44, yt - 2, "#3d5a80", 10, 30)
      + doc(xt + 80, yt - 26, 24, 28, rot=-4) + stamp(xt + 150, yt) + doc(xt + 170, yt - 24, 22, 26, rot=6)
      + path(f"M{xt+176},{yt-8} l4,5 l9,-11", stroke="#4f8a5a", sw=2.2))
N.add(AZ + 120.5, office_chair(*N.p(AX + 160, AZ + 120), facing=-1) + office_chair(*N.p(AX + 70, AZ + 120)))
put(N, rand_person(750, sit=True, arms="write", expr="smile", jacket="#5c6b73", badge="#3d5a80", glasses=True, hair="short", age=1),
    AX + 160, AZ + 120, -1)
put(N, rand_person(751, sit=True, arms="present", expr="smile", outfit="labcoat", badge=STAFF, hair="bob"), AX + 70, AZ + 120, 1)
zone("l-audit", "leurre", "Un auditeur qualité valide les cahiers de laboratoire", *N.p(AX, AZ + 130, 220), *N.p(AX + 220, AZ - 10))

# chambre froide : porte dans une cloison, givre
CX0 = XL1 - 360
N.add(400.5, N.box(CX0, 220, 360, 180, 300, "#e8eef0", top="#f4f8fa", side="#d9e1e4"))
x, y = N.p(CX0, 220)
N.add(400.4, poly([(x + 120, y), (x + 220, y), (x + 220, y - 220), (x + 120, y - 220)], "#dfe7ea", sw=2.2)
      + rect(x + 196, y - 120, 8, 30, "#9a9a9a", sw=1)
      + "".join(line(x + 170 - 8 * math.cos(math.radians(a)), y - 180 - 8 * math.sin(math.radians(a)),
                     x + 170 + 8 * math.cos(math.radians(a)), y - 180 + 8 * math.sin(math.radians(a)), stroke="#3d5a80", sw=1.6)
                for a in (0, 60, 120))
      + frost_cloud(x + 160, y - 30))
# HUMOUR : un chercheur sort de la chambre froide, emmitouflé et givré
p_cold = rand_person(760, arms="carry", expr="shocked", top="#c8553d", scarf="#3d5a80", hat="beanie", badge=STAFF, hair="short",
                     outfit="sweater")
put(N, p_cold, CX0 + 150, 160, -1, extra=lambda hds, x, y: rect(hds["R"][0] - 14, hds["R"][1] - 8, 28, 16, "#f4f8fa", sw=1.2)
    + "".join(path(f"M{x + dx},{y - 182} l2,10 l2,-10", "#e8f3f7", stroke="#9cc5c9", sw=0.8) for dx in (-14, -6, 2, 10))
    + frost_cloud(x + 40, y - 30))
put(N, rand_person(761, arms="hips", expr="laugh", outfit="tshirt", badge=STAFF, hair="afro"), CX0 + 20, 120, 1)
zone("h-chambre-froide", "humour", "Un chercheur sort de la chambre froide, givré", *N.p(CX0 - 20, 160, 230), *N.p(CX0 + 230, 110))

# fauteuil roulant au poste de traitement, livraison de colis, relevé de température
put(N, rand_person(767, sit=True, wheelchair=True, arms="type", outfit="labcoat", badge=STAFF, hair="short"), XL0 + 300, 180, 1)
put(N, rand_person(768, walk=1, arms="carry", expr="neutral", badge="#e07a2a", top="#5c6b73", hat="cap"), XL1 - 520, 40, -1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 24, hds["R"][1] - 20, 40, 28, "#c9a27a", sw=1.5) + line(hds["R"][0] - 24, hds["R"][1] - 10, hds["R"][0] + 16, hds["R"][1] - 10, stroke="#a47a52", sw=1.2))
put(N, rand_person(769, arms="write", expr="neutral", outfit="labcoat", badge=STAFF, hair="hijab", glasses=True), CX0 - 60, 290, 1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 10, hds["R"][1] - 10, 18, 14, lines=2))
put(N, rand_person(770, walk=1, arms="carry", expr="smile", outfit="labcoat", badge=STAFF, hair="receding"), XL0 + 220, 60, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 18, hds["R"][1] - 6, 30, 12, "#e6e2da", sw=1.2) + tube_rack(hds["R"][0] - 14, hds["R"][1] - 6, 4, seed=5))

# passants
put(N, rand_person(765, walk=1, arms="hold_doc", expr="neutral", outfit="labcoat", badge=STAFF, hair="hijab"), XL0 + 680, 50, 1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
put(N, rand_person(766, walk=1, arms="carry", expr="smile", badge=STAFF, hair="slick", jacket="#2f4858"), XL0 + 1060, 30, -1,
    extra=lambda hds, x, y: coffee_cup(hds["R"][0], hds["R"][1] + 2))
x, y = N.p(XL0 + 1420, 380)
N.add(380, plant(x, y, 1.2, pot="#588b8b", seed=44) + cooler(x + 70, y))
art.append(N.render_items())

# ------------------------------------------------------------------------------------------
# Structure : dalles, pignons, façade est, arbres
# ------------------------------------------------------------------------------------------
art += slabs(GW, GB)
art.append(wall_section(GW, ROOF_Y - 40, BH + 20, 45))
art.append(poly([(GB, ROOF_Y - 40), (GB + 100, ROOF_Y - 280), (GB + 100, BH + 400), (GB, BH + 400)], "#d8d2c4", sw=2.2))
for oy in (N2_Y, N1_Y):
    for z0, z1 in ((50, 170), (230, 350)):
        pts_ = [(GB + DX * z0, oy - DY * z0 - 140), (GB + DX * z1, oy - DY * z1 - 140),
                (GB + DX * z1, oy - DY * z1 - 380), (GB + DX * z0, oy - DY * z0 - 380)]
        art.append(poly(pts_, "#bcd6d9", sw=2))
    art.append(line(GB, oy + 18, GB + 100, oy + 18 - 240, stroke="#b8a586", sw=3))
art.append(wall_section(GA, ROOF_Y - 40, BH + 20, 45))
art.append(crown_tree(7930, 3000, 1220, 105, 12))     # entre le congrès et le laboratoire (tronc dans le bloc du dessous)

B.write()
