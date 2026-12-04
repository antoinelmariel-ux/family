"""Bloc 01 — Bâtiment administratif, aile ouest (coupe) : toit-terrasse, étage Achats, étage Finance.

Situations à risque contenues : 01 (cadeau du fournisseur, Achats), 06 (prestation fictive, Finance).
Dans les deux, le tiers est LE CORRUPTEUR (personnage récurrent, voir kit/campus.py), déguisé.
Leurres : anniversaire avec cadeau, remise d'un échantillon technique, contrôle de documents,
prestataire qui travaille réellement.
Humour : feuille emportée par le vent, trop de cafés, pile de dossiers, chat, sieste, personnage récurrent.

Sortie : bloc01.svg (aperçu), bloc01.frag.svg (pour l'assemblage), bloc01.zones.json (repère global).
Emprise dans le master : colonne 0, ligne 0.
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from toonperson import use_toon

Person = use_toon()   # bloc dessiné avec le nouveau générateur : tous les personnages sont des ToonPerson

B = Block(1, 0, 0, "Bâtiment administratif ouest : toit, Achats, Finance")
zone, art = B.zone, B.art
W, H = BW, BH
ACH_Y, FIN_Y = N2_Y, N1_Y

# Composition
# ------------------------------------------------------------------------------------------

# Ciel, nuages, arbre ---------------------------------------------------------------------
art.append(rect(0, 0, W, H, "#d6e6e0", sw=0))
for cx, cy, s_ in ((380, 70, 1.2), (1250, 40, 0.9), (2150, 85, 1.3), (60, 330, 0.8)):
    art.append(cloud(cx, cy, s_))
art.append(birds(((620, 120), (650, 108), (1700, 60))))

# Arbre côté ouest (masque le bord gauche du bloc, sera repris par le bloc voisin)
art.append(tree(70, 1540, 900, 3))

# Toit-terrasse ---------------------------------------------------------------------------
roof = Room(OX, ROOF_Y, BW)
art += roof_structure(roof, 0, ADMIN_SPLIT_X + 400)
roof.add(330, roof.box(1650, 300, 200, 90, 110, "#c7c3b8") + "".join(
    line(*roof.p(1660 + i * 18, 300, 14), *roof.p(1660 + i * 18, 300, 96), stroke="#8e8a80", sw=1.4) for i in range(11)))   # CTA
x, y = roof.p(1700, 300, 110)
roof.add(330, circle(x + 40, y - 20, 22, "#b9b5aa", sw=1.6) + line(x + 22, y - 20, x + 58, y - 20, sw=1.2) + line(x + 40, y - 38, x + 40, y - 2, sw=1.2))
roof_shared(roof)   # édicule d'escalier + antenne, partagés avec le bloc 02
# panneaux solaires
for i in range(4):
    X = 420 + i * 150
    a, b = roof.p(X, 300, 10), roof.p(X + 120, 300, 10)
    c, d = roof.p(X + 120, 360, 60), roof.p(X, 360, 60)
    roof.add(300, poly([a, b, c, d], "#3d5a80", sw=1.8) + line((a[0]+d[0])/2, (a[1]+d[1])/2, (b[0]+c[0])/2, (b[1]+c[1])/2, stroke="#9cc5c9", sw=1)
             + line((a[0]+b[0])/2, (a[1]+b[1])/2, (c[0]+d[0])/2, (c[1]+d[1])/2, stroke="#9cc5c9", sw=1))
# jardinières
for X, Z in ((60, 200), (1150, 60), (1380, 60)):
    x, y = roof.p(X, Z)
    roof.add(Z, roof.box(X, Z, 120, 40, 34, "#a77b52") + plant(x + 30, y - 30, 0.8, pot="none", seed=X) + plant(x + 85, y - 30, 0.9, pot="none", seed=X + 1))
# banc + pause
x, y = roof.p(1450, 220)
roof.add(220, roof.box(1450, 220, 160, 40, 36, "#a77b52"))
put(roof, Person(31, hair="short", hair_color=HAIR["noir"], skin=SKIN[3], top="#e9c46a", sit=True, arms="chin", expr="laugh"), 1480, 225, 1, key=219)
put(roof, Person(32, hair="bob", hair_color=HAIR["chatain"], skin=SKIN[0], top="#588b8b", legwear="skirt", bottom="#2f4858", sit=True,
                 arms="phone", expr="talk", look=-1), 1560, 225, -1, key=219,
    extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
roof.add(222, coffee_cup(roof.p(1530, 238, 38)[0], roof.p(1530, 238, 38)[1]))
# HUMOUR : la feuille emportée par le vent
fx, fy = roof.p(940, 330, 175)

p_wind = Person(33, hair="spiky", hair_color=HAIR["roux"], skin=SKIN[0], top="#c8553d", jacket=None, arms="reach", walk=1, expr="surprised",
                glasses=True, lean=-6)
put(roof, p_wind, 880, 110, 1)
wx, wy = roof.p(880, 110)
fx, fy = wx + 40, 60
roof.add(5, flying_sheet(wx + 75, 64, 32) + flying_sheet(wx + 190, 34, -18))
zone("h-vent", "humour", "Une feuille emportée par le vent", wx - 50, 10, wx + 230, wy + 10)
# pigeons
for X, Z, fc in ((300, 400, 1), (340, 400, -1), (2000, 100, 1)):
    x, y = roof.p(X, Z, 26 if Z == 400 else 0)
    roof.add(Z - 1, pigeon(x, y, fc))
# fumeur de pipe ? non : une personne qui s'étire
put(roof, Person(34, hair="ponytail", hair_color=HAIR["noir"], skin=SKIN[5], top="#4f6d3a", bottom="#2f3a4a", arms="cheer", expr="smile"), 2060, 150, -1)

# --- densification toit ---
x, y = roof.p(300, 150)
roof.add(150, table(roof, 300, 150, 120, 60, col="#e8d5b0"))
xt, yt = roof.p(300, 150, 66)
roof.add(149.5, coffee_cup(xt + 30, yt - 8) + ellipse(xt + 70, yt - 10, 14, 5, "#f4efe6", sw=1.2) + circle(xt + 70, yt - 13, 5, "#e0a458", sw=1))
put(roof, rand_person(301, sit=True, arms="type", expr="laugh"), 330, 230, 1, key=229)
put(roof, rand_person(302, sit=True, back=True, arms="type"), 400, 110, 1)
put(roof, rand_person(303, arms="offer", expr="smile", top="#4f6d3a", badge=None), 1230, 40, -1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 22, hds["R"][1] - 8, 22, 14, "#588b8b", sw=1.4, rx=3) + line(hds["R"][0] - 22, hds["R"][1] - 6, hds["R"][0] - 36, hds["R"][1] + 4, stroke="#588b8b", sw=3))
put(roof, rand_person(304, top="#e07a2a", badge="#e07a2a", arms="chin", expr="neutral"), 1640, 250, 1)
put(roof, rand_person(305, arms="explain2", expr="talk"), 600, 60, 1)
put(roof, rand_person(306, arms="crossed", expr="thinking"), 680, 70, -1)
art.append(roof.render_items())


# ==========================================================================================
# ÉTAGE ACHATS
# ==========================================================================================
A, g = storey(ACH_Y, "#d9dcc0", "#d6a66e", "wood")
art += g
top = ACH_Y - 540
# mur du fond : fenêtres, tableau blanc, étagère, horloge, guirlande
for X in (180, 980, 1800):
    x, y = A.p(X, 400, 120)
    art.append(window(x, y - 150, 210, 150, seed=X))
    art.append(light_patch(A, X, 210))
x, y = A.p(560, 400, 120)
art.append(whiteboard(x, y - 110, 170, 100))
x, y = A.p(800, 400, 200)
art.append(clock(x, y - 20))
x, y = A.p(1300, 400, 100)
art.append(pinboard(x, y - 90, 130, 80, seed=4))
x0, y0 = A.p(1660, 400, 250)
x1, y1 = A.p(2250, 400, 250)
art.append(bunting(x0, y0, x1, y1, 14))
# mur pignon : porte-manteau
x, y = A.p(0, 220, 0)
art.append(path(f"M{x+12},{y-170} L{x+12},{y-20}", sw=3) + path(f"M{x+2},{y-170} l20,0", sw=3)
           + path(f"M{x+4},{y-166} q-4,30 6,50 l14,0 q8,-22 2,-50 Z", "#8e5572", sw=1.6))
for X in (260, 1100, 1950):
    x, y = A.p(X, 220, 300)
    art.append(lamp(x, top + 0, y + 40))

# coin café / imprimante (fond gauche)
x, y = A.p(90, 360)
A.add(360, cooler(x, y))
x, y = A.p(260, 340)
A.add(340, printer(x, y, jam=True))
put(A, Person(11, hair="bald", hair_color=HAIR["gris"], skin=SKIN[1], top="#9cb8b0", beard=True, age=1, arms="shrug", expr="worried", build=1.1),
    330, 320, -1)
zone("h-imprimante", "ambiance", "Bourrage d'imprimante", *A.p(170, 360, 210), *A.p(380, 300))
put(A, Person(12, hair="long", hair_color=HAIR["blond"], skin=SKIN[0], top="#e0a458", legwear="skirt", bottom="#4f6d3a", arms="phone", expr="talk"),
    120, 300, 1, extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))

# HUMOUR : trop de cafés (avant gauche)
p_cof = Person(13, hair="short", hair_color=HAIR["brun"], skin=SKIN[4], top="#f1e3c8", bottom="#3d5a80", arms="carry", walk=1, expr="worried")
put(A, p_cof, 420, 40, 1, extra=lambda hds, x, y: tray_of_cups((hds["L"][0] + hds["R"][0]) / 2, hds["R"][1] - 2, 9))
zone("h-cafes", "humour", "Beaucoup trop de cafés", *A.p(370, 40, 230), *A.p(500, 30))

# SITUATION 01 — le cadeau du fournisseur -------------------------------------------------
DX1, DZ1 = 700, 150
A.add(DZ1, desk(A, DX1, DZ1, 200, 80))
xd, yd = A.p(DX1, DZ1, 68)
A.add(DZ1 - 0.5,
      doc(xd + 20, yd - 30, 24, 30, ("circle", "#3d5a80"), rot=-8)
      + doc(xd + 52, yd - 33, 24, 30, ("tri", "#4f8a5a"), rot=3)
      + doc(xd + 84, yd - 30, 24, 30, ("sq", "#c8553d"), rot=10)
      + monitor_front(xd + 170, yd - 70, content="three", seed=1)
      + coffee_cup(xd + 138, yd - 12))
px, py = A.p(DX1 + 110, DZ1 + 70)
A.add(DZ1 + 71, chair_back(px - 2, py))
put(A, Person(14, hair="short", hair_color=HAIR["noir"], skin=SKIN[2], top="#f4efe6", jacket=None, tie="#3d5a80", glasses=True,
              badge="#3d5a80", sit=True, arms="write", expr="o", look=-1), DX1 + 110, DZ1 + 70, -1)
# le fournisseur (badge visiteur orange), regard par-dessus l'épaule, cadeau tenu bas
p_sup = corrupter("fournisseur", arms="offer_low", expr="sly", look=-1)   # le corrupteur, déguisé en fournisseur
put(A, p_sup, DX1 - 40, DZ1 - 10, 1,
    extra=lambda hds, x, y: gift(hds["R"][0] - 4, hds["R"][1] - 12, 24, 17, "#b5323a", "#e9c46a"))
x, y = A.p(DX1 - 95, DZ1 - 20)
A.add(DZ1 - 21, briefcase(x - 14, y - 20, "#4a3426", logo="#4f8a5a"))
zone("s01", "risque", "Le cadeau du fournisseur", *A.p(DX1 - 110, DZ1 - 10, 200), *A.p(DX1 + 205, DZ1 - 10))

# voisin de bureau, de dos (casque)
A.add(170, desk(A, 1000, 170, 180, 80))
xd, yd = A.p(1000, 170, 68)
A.add(169.5, monitor_front(xd + 70, yd - 70, content="table") + monitor_front(xd + 125, yd - 70, content="chart", seed=3) + plant(xd + 20, yd - 4, 0.45, seed=5))
put(A, Person(16, hair="afro", hair_color=HAIR["noir"], skin=SKIN[6], top="#c8553d", back=True, sit=True, arms="type"), 1080, 130, 1,
    extra=lambda hds, x, y: path(f"M{x-16},{y-142} C{x-18},{y-168} {x+18},{y-168} {x+16},{y-142}", sw=3.2))
A.add(129, office_chair(*A.p(1080, 120)))

# LEURRE : remise d'un échantillon technique (avec bordereau)
DX2 = 1300
A.add(250, table(A, DX2, 250, 170, 70))
xt, yt = A.p(DX2, 250, 66)
A.add(249.5, doc(xt + 30, yt - 26, 26, 22, ("sq", "#588b8b"), lines=3) + rect(xt + 90, yt - 22, 30, 18, "#dfe9ea", sw=1.4, rx=2)
      + "".join(rect(xt + 94 + i * 7, yt - 34, 5, 14, "#9cc5c9", sw=1) for i in range(3)))
put(A, Person(17, hair="hijab", hair_color="#3d5a80", skin=SKIN[2], top="#f4efe6", badge="#3d5a80", arms="hold_doc", expr="smile",
              legwear="skirt", bottom="#2f4858"), DX2 + 40, 210, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 8, hds["R"][1] - 22, 18, 24, "#e6d9bf", sw=1.4) + doc(hds["R"][0] - 6, hds["R"][1] - 19, 14, 18, lines=3))
put(A, Person(18, hair="short", hair_color=HAIR["gris"], skin=SKIN[3], top="#9cb8b0", jacket="#2f4858", badge="#e07a2a", arms="offer",
              expr="talk", age=1), DX2 + 160, 200, -1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 11, hds["R"][1] - 12, 22, 14, "#dfe9ea", sw=1.4, rx=2)
    + "".join(rect(hds["R"][0] - 8 + i * 6, hds["R"][1] - 22, 4, 11, "#9cc5c9", sw=0.9) for i in range(3)))
zone("l-echantillon", "leurre", "Remise d'un échantillon technique", *A.p(DX2 - 10, 200, 210), *A.p(DX2 + 200, 200))

# LEURRE : anniversaire (cadeau entre collègues)
DX3 = 1820
A.add(220, table(A, DX3, 220, 260, 80, col="#f1e3c8"))
xt, yt = A.p(DX3, 220, 66)
A.add(219.5, cake(xt + 120, yt - 10) + coffee_cup(xt + 40, yt - 6, "#bfe0d8") + coffee_cup(xt + 200, yt - 8, "#e9c46a")
      + path(f"M{xt+70},{yt-8} l14,-3 l2,4 Z", "#f4e3c1", sw=1))
for X, c in ((1880, "#c8553d"), (1920, "#e9c46a"), (2210, "#588b8b")):
    x, y = A.p(X, 330, 160)
    A.add(331, balloon(x, y, c, 70))
put(A, Person(19, hair="bun", hair_color=HAIR["blanc"], skin=SKIN[1], top="#8e5572", hat="party", arms="cheer", expr="laugh", age=1),
    DX3 + 140, 320, -1)
put(A, Person(20, hair="short", hair_color=HAIR["noir"], skin=SKIN[5], top="#e0a458", arms="give2", expr="smile"), DX3 + 30, 300, 1,
    extra=lambda hds, x, y: gift(hds["R"][0] - 14, hds["R"][1] - 14, 24, 17, "#b5323a", "#e9c46a"))
put(A, Person(21, hair="curly" if False else "ponytail", hair_color=HAIR["roux"], skin=SKIN[0], top="#4f6d3a", hat="party", arms="hips",
              expr="smile"), DX3 + 245, 300, -1)
put(A, Person(22, hair="short", hair_color=HAIR["brun"], skin=SKIN[3], top="#3d5a80", back=True, arms="down"), DX3 + 90, 150, 1)
put(A, Person(23, hair="long", hair_color=HAIR["noir"], skin=SKIN[4], top="#b56576", back=True, arms="cheer", legwear="skirt",
              bottom="#3b3b3b"), DX3 + 190, 160, 1)
zone("l-anniversaire", "leurre", "Anniversaire entre collègues", *A.p(DX3 - 20, 330, 250), *A.p(DX3 + 280, 150))

# PERSONNAGE RÉCURRENT : cherche son badge (sous une plante)
p_rec = Person(24, hair="afro", hair_color=HAIR["roux"], skin=SKIN[1], top="#d9a032", bottom="#2f6b6b", scarf="#e2552b", hat="beret",
               arms={"L": [(-10, -70), (8, -50)], "R": [(18, -74), (34, -52)]}, expr="worried", lean=28)
x, y = A.p(1560, 40)
A.add(40, plant(x + 56, y, 1.2, pot="#588b8b", seed=9))
put(A, p_rec, 1530, 30, 1)
zone("r-recurrent-1", "recurrent", "Le personnage récurrent cherche son badge", *A.p(1480, 40, 170), *A.p(1640, 20))

# passant avec dossier
put(A, Person(25, hair="bob", hair_color=HAIR["brun"], skin=SKIN[2], top="#3d5a80", legwear="skirt", bottom="#d9b48f", arms="hold_doc",
              walk=1, expr="neutral"), 2250, 70, -1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 14, hds["R"][1] - 16, 20, 26))
x, y = A.p(2300, 360)
A.add(360, plant(x, y, 1.4, pot="#e0a458", seed=12))

workstation(A, 470, 300, 101)
workstation(A, 960, 300, 102, arms="phone", expr="talk")
workstation(A, 2120, 120, 103, facing_viewer=False, content="table")
workstation(A, 160, 150, 104, facing_viewer=False, content="call")
# le manager félicite un collaborateur (leurre)
put(A, rand_person(105, hair="short", jacket="#2f4858", tie="#e0a458", arms="handshake", expr="grin", age=1), 1150, 50, 1)
put(A, rand_person(106, hair="bun", arms="handshake", expr="laugh"), 1235, 50, -1)
zone("l-felicitations", "leurre", "Un manager félicite un collaborateur", *A.p(1100, 50, 200), *A.p(1290, 40))
# discussion à deux près de la fenêtre
put(A, rand_person(107, arms="explain", expr="talk"), 1660, 360, 1)
put(A, rand_person(108, arms="hold_doc", expr="smile"), 1735, 350, -1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
# agent d'entretien
put(A, rand_person(109, top="#5c8a8a", bottom="#5c8a8a", badge=None, arms="carry", expr="neutral"), 1900, 40, -1,
    extra=lambda hds, x, y: line(hds["L"][0], hds["L"][1], hds["L"][0] + 40, y - 2, stroke="#8a6a4a", sw=3) + ellipse(hds["L"][0] + 44, y - 2, 14, 4, "#d9cdb8", sw=1.4))
x, y = A.p(1990, 30)
A.add(31, rect(x, y - 40, 36, 40, "#e9c46a", sw=1.6, rx=3) + rect(x + 4, y - 50, 28, 10, "#5c6b73", sw=1.2))
# jeune stagiaire avec une pile de chemises colorées
put(A, rand_person(110, hair="ponytail", age=0, arms="carry", walk=1, expr="smile"), 560, 30, -1,
    extra=lambda hds, x, y: "".join(rect((hds["L"][0] + hds["R"][0]) / 2 - 14, hds["R"][1] - 4 - i * 5, 28, 5, c, sw=1, rx=1) for i, c in enumerate(["#c8553d", "#3d5a80", "#e9c46a"])))
put(A, rand_person(111, arms="hips", expr="talk"), 610, 330, 1)
art.append(A.render_items())

# ==========================================================================================
# ÉTAGE FINANCE
# ==========================================================================================
F, g = storey(FIN_Y, "#ecd2b4", "#a9b8ad", "carpet")
art += g
top = FIN_Y - 540
for X in (560, 1460, 2070):
    x, y = F.p(X, 400, 120)
    art.append(window(x, y - 150, 200, 150, seed=X + 7))
    art.append(light_patch(F, X, 200))
x, y = F.p(950, 400, 130)
art.append(frame_art(x, y - 100, 130, 95, 2))
x, y = F.p(1800, 400, 120)
art.append(frame_art(x, y - 90, 110, 85, 1))
x, y = F.p(0, 250, 120)
art.append(f'<g transform="translate({x+30},{y-120}) skewY(-67)">' + frame_art(0, 0, 60, 80, 0) + "</g>")
for X in (420, 1250, 2050):
    x, y = F.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#9cb8b0"))

# HUMOUR : le chat sur l'armoire + armoires et étagère
F.add(380, cabinet(F, 80, 360, 70, 40, 150) + cabinet(F, 150, 360, 70, 40, 150))
x, y = F.p(150, 380, 150)
F.add(379, cat(x + 10, y + 2, 1.15, pose="sleep"))
zone("h-chat", "humour", "Un chat endormi sur une armoire", x - 30, y - 30, x + 50, y + 10)
F.add(370, shelf(F, 250, 360, 160, 170, seed=7))

# HUMOUR : la pile de dossiers qui penche
p_pile = Person(41, hair="short", hair_color=HAIR["noir"], skin=SKIN[3], top="#c8553d", bottom="#2f3a4a", arms="carry", walk=1, expr="worried")
def pile(hds, x, y):
    cx, cy = (hds["L"][0] + hds["R"][0]) / 2, hds["R"][1] + 2
    o = ""
    cols = ["#3d5a80", "#e0a458", "#588b8b", "#c8553d", "#8e5572", "#e9c46a", "#4f6d3a", "#3d5a80", "#b56576", "#588b8b", "#e0a458"]
    for i, c in enumerate(cols):
        dx = (i ** 1.6) * 0.9
        o += f'<g transform="rotate({i*1.6:.1f} {cx+dx:.1f} {cy-i*9:.1f})">' + rect(cx - 22 + dx, cy - 9 - i * 9, 44, 9, c, sw=1.3, rx=1) + "</g>"
    return o + path(f"M{cx+60},{cy-90} l8,-4 M{cx+62},{cy-76} l9,0 M{cx+58},{cy-104} l6,-7", sw=1.6)
put(F, p_pile, 330, 60, 1, extra=pile)
zone("h-pile", "humour", "Une pile de dossiers qui menace de tomber", *F.p(270, 60, 270), *F.p(450, 40))

# SITUATION 06 — la prestation fictive -------------------------------------------------------
DX6, DZ6 = 640, 170
F.add(DZ6, desk(F, DX6, DZ6, 210, 80, col="#b48a62"))
xd, yd = F.p(DX6, DZ6, 68)
F.add(DZ6 - 0.5, monitor_front(xd + 35, yd - 72, content="table", seed=6)
      + doc(xd + 82, yd - 30, 30, 34, ("tri", "#7d4a8a"), lines=2)                  # la facture
      + f'<text x="{f(xd+101)}" y="{f(yd-8)}" font-family="Georgia,serif" font-size="13" font-weight="bold" fill="{INK}">€</text>'
      + rect(xd + 86, yd - 11, 12, 3, "#c8553d", sw=0)
      + rect(xd + 150, yd - 14, 26, 8, "#7a6a55", sw=1.2, rx=1))                   # encreur
px, py = F.p(DX6 + 120, DZ6 + 70)
F.add(DZ6 + 71, chair_back(px, py, "#5a4a3a"))
put(F, Person(42, hair="bun", hair_color=HAIR["brun"], skin=SKIN[1], top="#f4efe6", jacket="#355c4b", badge="#3d5a80", glasses="#7a3b2e",
              sit=True, arms="stamp", expr="neutral"), DX6 + 120, DZ6 + 70, 1,
    extra=lambda hds, x, y: stamp(hds["R"][0], hds["R"][1] + 6))
# le prestataire : présente un rapport ouvert… aux pages blanches ; carton « livrables » vide à ses pieds
p_pre = corrupter("consultant", arms="present", expr="smile")   # le corrupteur, déguisé en consultant
def blank_report(hds, x, y):
    cx, cy = hds["R"][0] - 2, hds["R"][1] - 8
    return (path(f"M{cx-34},{cy-14} L{cx-2},{cy-18} L{cx-2},{cy+16} L{cx-34},{cy+20} Z", "#fbfaf6", sw=1.4)
            + path(f"M{cx-2},{cy-18} L{cx+30},{cy-14} L{cx+30},{cy+20} L{cx-2},{cy+16} Z", "#fbfaf6", sw=1.4)
            + path(f"M{cx-36},{cy-15} L{cx-36},{cy+22} L{cx-2},{cy+18} L{cx+32},{cy+22} L{cx+32},{cy-15}", stroke="#6b4e71", sw=2.2))
put(F, p_pre, DX6 + 270, DZ6 - 10, -1, extra=blank_report)
x, y = F.p(DX6 + 300, DZ6 - 40)
F.add(DZ6 - 41, path(f"M{x},{y-28} L{x+10},{y-36} L{x+54},{y-36} L{x+44},{y-28} Z", "#4a3a2a", sw=1.4)
      + path(f"M{x},{y} L{x+44},{y} L{x+44},{y-28} L{x},{y-28} Z", "#c9a06a", sw=1.6)
      + path(f"M{x+44},{y} L{x+54},{y-8} L{x+54},{y-36} L{x+44},{y-28} Z", "#a37a45", sw=1.4)
      + path(f"M{x},{y-28} L{x-12},{y-40} L{x-2},{y-46} L{x+10},{y-36} Z", "#d8b07a", sw=1.2)
      + path(f"M{x+44},{y-28} L{x+58},{y-22} L{x+66},{y-30} L{x+54},{y-36} Z", "#d8b07a", sw=1.2)
      + path(f"M{x+12},{y-34} q6,-3 10,0", stroke="#8a7a6a", sw=0.8))
zone("s06", "risque", "La prestation fictive", *F.p(DX6 - 10, DZ6 - 10, 200), *F.p(DX6 + 360, DZ6 - 40))

# LEURRE : contrôle et validation de documents
DX7 = 1120
F.add(230, table(F, DX7, 230, 240, 80, col="#e8d5b0"))
xt, yt = F.p(DX7, 230, 66)
F.add(229.5, doc(xt + 30, yt - 30, 26, 32, ("circle", "#4f8a5a"), rot=-4)
      + doc(xt + 70, yt - 28, 26, 32, ("circle", "#4f8a5a"), rot=5)
      + path(f"M{xt+76},{yt-10} l4,4 l8,-9", stroke="#2f8a4a", sw=2.4)
      + path(f"M{xt+36},{yt-12} l4,4 l8,-9", stroke="#2f8a4a", sw=2.4)
      + rect(xt + 150, yt - 20, 40, 14, "#e9c46a", sw=1.2))
put(F, Person(44, hair="short", hair_color=HAIR["blanc"], skin=SKIN[2], top="#9cb8b0", glasses=True, age=1, arms="chin",
              expr="neutral"), DX7 + 60, 330, 1, extra=lambda hds, x, y: magnifier(hds["L"][0] + 6, hds["L"][1] - 4))
put(F, Person(45, hair="long", hair_color=HAIR["noir"], skin=SKIN[5], top="#e0a458", legwear="skirt", bottom="#5c6b73",
              arms="point", expr="talk"), DX7 + 190, 320, -1)
zone("l-controle", "leurre", "Des documents contrôlés et validés", *F.p(DX7, 330, 220), *F.p(DX7 + 250, 230))

# collègue en fauteuil roulant, au poste de travail
F.add(110, desk(F, 1180, 110, 170, 70, col="#b48a62", panel=False))
xd, yd = F.p(1180, 110, 68)
F.add(109.5, monitor_back(xd + 85, yd - 66))
put(F, Person(46, hair="spiky", hair_color=HAIR["brun"], skin=SKIN[3], top="#3d5a80", sit=True, wheelchair=True, arms="type",
              expr="smile", beard=True), 1220, 60, 1, key=60)

# LEURRE : un prestataire qui réalise réellement la prestation (maintenance éclairage)
x, y = F.p(1780, 250)
F.add(250, ladder(x, y, 150))
p_tech = Person(47, hair="short", hair_color=HAIR["chatain"], skin=SKIN[0], top="#e07a2a", bottom="#355c4b", badge="#e07a2a",
                arms="reach", expr="neutral")
F.add(249, p_tech.render(x + 2, y - 120, 1, S))
F.add(248, toolbox(x + 40, y + 6))
zone("l-maintenance", "leurre", "Un prestataire réalise effectivement une prestation", x - 40, y - 330, x + 100, y + 10)

# HUMOUR : la sieste dans le fauteuil
x, y = F.p(2180, 150)
F.add(151, armchair(x, y))
p_nap = Person(48, hair="receding", hair_color=HAIR["gris"], skin=SKIN[4], top="#f1e3c8", jacket="#5c6b73", sit=True, sleep=True,
               arms="down", head_tilt=22, age=1, build=1.12)
F.add(150, p_nap.render(x - 6, y - 4, 1, S) + zzz(x + 26, y - 150))
F.add(149, doc(x + 50, y - 4, 26, 20, ("sq", "#c8553d"), rot=-20))
zone("h-sieste", "humour", "Une sieste dans un fauteuil", x - 60, y - 190, x + 90, y + 10)
put(F, Person(49, hair="ponytail", hair_color=HAIR["blond"], skin=SKIN[1], top="#355c4b", arms="phone", expr="talk"), 2250, 320, -1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
x, y = F.p(2010, 360)
F.add(360, plant(x, y, 1.3, pot="#8e5572", seed=21))
x, y = F.p(900, 330)
F.add(330, plant(x, y, 1.1, pot="#c8553d", seed=22))
put(F, Person(50, hair="short", hair_color=HAIR["noir"], skin=SKIN[6], top="#e9c46a", bottom="#2f3a4a", arms="hold_doc", walk=1),
    1580, 40, 1, extra=lambda hds, x, y: doc(hds["R"][0] - 6, hds["R"][1] - 18, 20, 26))

# --- densification Finance ---
workstation(F, 450, 260, 201, col="#b48a62")
workstation(F, 1460, 290, 202, col="#b48a62", arms="write")
workstation(F, 1880, 90, 203, facing_viewer=False, col="#b48a62", content="table")
workstation(F, 1000, 300, 204, col="#b48a62", arms="chin", expr="neutral")
put(F, rand_person(205, arms="hold_doc", expr="talk"), 2010, 110, -1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
# pause café à deux
put(F, rand_person(206, arms="chin", expr="laugh"), 560, 40, 1, extra=lambda hds, x, y: coffee_cup(hds["R"][0] + 2, hds["R"][1] + 4))
put(F, rand_person(207, arms="offer", expr="talk"), 640, 30, -1, extra=lambda hds, x, y: coffee_cup(hds["R"][0], hds["R"][1] + 2, "#bfe0d8"))
put(F, rand_person(208, arms="phone", walk=1, expr="talk"), 1080, 30, 1, extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
put(F, rand_person(209, arms="thumbsup", expr="wink"), 1660, 120, 1)
x, y = F.p(2290, 60)
F.add(60, rect(x - 14, y - 34, 28, 34, "#5c6b73", sw=1.6, rx=2) + doc(x - 10, y - 44, 18, 14, rot=-20, lines=1))
art.append(F.render_items())

# Structure en coupe : dalles et pignon ouest ---------------------------------------------
art += slabs(OX - 45, BW + 20)
art.append(wall_section(OX - 45, ROOF_Y - 30, BH + 20, 45))
B.write()
