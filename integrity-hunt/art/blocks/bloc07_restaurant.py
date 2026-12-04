"""Bloc 07 — Centre de congrès, bas (coupe) : restaurant d'entreprise (N0), self-service et cuisine (RDC), terrasse.

Zone « innocente » au centre de l'image (PLAN §4.1) : aucune situation à risque.
Leurre : un déjeuner de travail modeste (sandwichs, eau, documents).
Humour : un pigeon chipe une frite en terrasse ; un client empile cinq desserts sur son plateau.
Personnage récurrent : cherche son badge sous une table.

Raccords : tronc de l'arbre partagé avec les blocs 02 | 03 (crown_tree 5260) ; pignons du congrès (5515 et 7580).
Emprise dans le master : colonne 2, ligne 1.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(7, 2, 1, "Centre de congrès, bas : restaurant, self-service, terrasse")
zone, art = B.zone, B.art
XC0, XC1 = 5345, 7365
GW = OX + XC0 - 45
GA = OX + XC1
GB = GA + 45

art.append(landscape(B.x0, GW))
art.append(landscape(GA, B.x0 + BW))
art.append(exterior(B.x0, B.x0 + BW, G_Y, B.y0 + BH))


def dining_table(r, X, Z, diners=(), w=150, d=70, col="#e8d5b0", food=("#e0a458", "#7fa868", "#c8553d")):
    """Table de restaurant : convives derrière (face au spectateur) et devant (de dos)."""
    r.add(Z, table(r, X, Z, w, d, col=col))
    xt, yt = r.p(X, Z, 66)
    r.add(Z - 0.5, "".join(plate(xt + 30 + k * 45, yt - 6, food[k % len(food)]) for k in range(3))
          + coffee_cup(xt + w - 18, yt - 6, "#bfe0d8"))
    for k, (dx, back, kw) in enumerate(diners):
        if back:
            put(r, rand_person(kw.pop("seed"), sit=True, back=True, **kw), X + dx, Z - 30, 1)
        else:
            px, py = r.p(X + dx, Z + 75)
            r.add(Z + 76, chair_back(px, py, "#8a6a4a"))
            put(r, rand_person(kw.pop("seed"), sit=True, **kw), X + dx, Z + 75, kw.get("facing", 1) if False else 1)


# ==========================================================================================
# ÉTAGE N0 : restaurant
# ==========================================================================================
R0, g = storey(N0_Y, "#f0e0c8", "#b98a5a", "wood", X0=XC0, X1=XC1)
art += g
top = N0_Y - 540
for X in (5480, 6250, 7000):
    x, y = R0.p(X, 400, 110)
    art.append(window(x, y - 170, 230, 170, seed=X + 50))
    art.append(light_patch(R0, X, 230))
x, y = R0.p(5880, 400, 130)
art.append(menu_board(x, y - 95, 150, 92))
for X in (5650, 6400, 7100):
    x, y = R0.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#e07a2a"))

dining_table(R0, 5420, 260, ((40, False, dict(seed=701, arms="chin", expr="laugh")), (110, False, dict(seed=702, arms="explain", expr="talk"))))
dining_table(R0, 6300, 270, ((40, False, dict(seed=703, arms="type", expr="smile")), (110, False, dict(seed=704, arms="offer", expr="talk")),
                             (75, True, dict(seed=705, arms="type"))))
dining_table(R0, 6950, 260, ((40, False, dict(seed=706, arms="chin", expr="neutral")), (110, False, dict(seed=707, arms="thumbsup", expr="laugh"))))
dining_table(R0, 5560, 70, ((75, True, dict(seed=708, arms="type")), (40, False, dict(seed=709, arms="phone", expr="talk"))))
dining_table(R0, 7120, 80, ((40, False, dict(seed=710, arms="type", expr="smile")), (75, True, dict(seed=711, arms="explain"))))

# LEURRE : un déjeuner de travail modeste ------------------------------------------------------
LX, LZ = 5900, 150
R0.add(LZ, table(R0, LX, LZ, 170, 70, col="#e8d5b0"))
xt, yt = R0.p(LX, LZ, 66)


def sandwich(x, y):
    return path(f"M{x-12},{y} l24,0 l-4,-7 l-16,0 Z", "#e9c88a", sw=1.1) + line(x - 10, y - 3, x + 10, y - 3, stroke="#7fa868", sw=1.6)


R0.add(LZ - 0.5, sandwich(xt + 35, yt - 4) + sandwich(xt + 125, yt - 4)
       + rect(xt + 70, yt - 22, 6, 18, "#bfe0d8", sw=1, rx=2) + rect(xt + 92, yt - 22, 6, 18, "#bfe0d8", sw=1, rx=2)
       + doc(xt + 50, yt - 30, 22, 26, ("sq", "#3d5a80"), rot=-8) + doc(xt + 140, yt - 30, 22, 26, ("sq", "#3d5a80"), rot=6))
for dx, kw in ((50, dict(hair="bun", hair_color=HAIR["noir"], skin=SKIN[3], top="#588b8b", arms="hold_doc", expr="talk")),
               (125, dict(hair="short", hair_color=HAIR["chatain"], skin=SKIN[1], top="#f1e3c8", tie="#3d5a80", arms="chin", expr="smile"))):
    px, py = R0.p(LX + dx, LZ + 75)
    R0.add(LZ + 76, chair_back(px, py, "#8a6a4a"))
    put(R0, Person(712 + dx, badge="#3d5a80", sit=True, bottom="#2f3a4a", **kw), LX + dx, LZ + 75, 1)
zone("l-dejeuner", "leurre", "Un déjeuner de travail modeste", *R0.p(LX - 10, LZ + 80, 230), *R0.p(LX + 190, LZ))

# PERSONNAGE RÉCURRENT : cherche son badge sous une table --------------------------------------
RX, RZ = 6620, 110
R0.add(RZ, table(R0, RX, RZ, 140, 70, col="#e8d5b0"))
xt, yt = R0.p(RX, RZ, 66)
R0.add(RZ - 0.5, plate(xt + 40, yt - 6, "#7fa868") + coffee_cup(xt + 100, yt - 6))
put(R0, recurrent(arms={"L": [(10, -66), (30, -40)], "R": [(22, -70), (42, -44)]}, expr="worried", lean=34), RX + 170, RZ - 30, -1)
zone("r-recurrent-5", "recurrent", "Le personnage récurrent cherche son badge sous une table", *R0.p(RX - 10, RZ, 200), *R0.p(RX + 230, RZ - 40))

# serveur qui débarrasse, passants avec plateaux
put(R0, rand_person(720, top="#2f3a4a", bottom="#2f3a4a", badge=None, arms="carry", walk=1, expr="smile"), 6100, 40, 1,
    extra=lambda hds, x, y: tray((hds["L"][0] + hds["R"][0]) / 2 - 20, hds["R"][1] + 2, items=(plate, coffee_cup)))
put(R0, rand_person(721, arms="carry", walk=1, expr="neutral"), 6900, 30, -1,
    extra=lambda hds, x, y: tray((hds["L"][0] + hds["R"][0]) / 2 - 20, hds["R"][1] + 2, items=(plate,)))
x, y = R0.p(XC1 - 70, 370)
R0.add(370, plant(x, y, 1.5, pot="#a77b52", seed=71))
art.append(R0.render_items())

# ==========================================================================================
# REZ-DE-CHAUSSÉE : self-service et cuisine
# ==========================================================================================
R1, g = storey(G_Y, "#e6ece9", "#c9c3b6", "concrete", X0=XC0, X1=XC1)
art += g
top = G_Y - 540
# carrelage mural
for k in range(1, 14):
    art.append(line(*R1.p(XC0, 400, k * 20), *R1.p(XC1, 400, k * 20), stroke="#d3dcd8", sw=1))
for X in (6000, 7000):
    x, y = R1.p(X, 400, 160)
    art.append(window(x, y - 120, 200, 120, seed=X + 7))
for X in (5650, 6300, 6950):
    x, y = R1.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#cfd8c8"))

# cuisiniers derrière le comptoir (toques)
for i, (X, kw) in enumerate(((5560, dict(arms="offer", expr="smile")), (5800, dict(arms="carry", expr="talk")),
                             (6080, dict(arms="offer", expr="laugh")))):
    p = rand_person(730 + i, top="#fbfaf6", outfit="shirt", jacket=None, tie=None, badge=None, glasses=False, **kw)
    put(R1, p, X, 350, 1, extra=lambda hds, x, y, p=p: toque(p))
# comptoir du self (vitre anti-projections, bacs)
R1.add(300, R1.box(5480, 290, 760, 50, 90, "#b7c4c0") + R1.box(5480, 290, 760, 54, 6, "#d8dfdc", Y=90))
x0, y0 = R1.p(5480, 315, 96)
x1, y1 = R1.p(6240, 315, 96)
R1.add(299, poly([(x0, y0), (x1, y1), (x1, y1 - 46), (x0, y0 - 46)], "#cfe3e1", sw=1.6, extra='opacity="0.55"')
       + "".join(rect(x0 + 30 + k * 95, y0 - 8, 70, 8, c, sw=1) for k, c in enumerate(("#e0a458", "#7fa868", "#c8553d", "#e9c46a", "#f3d6a8", "#9cc5c9", "#7fa868"))))
# file d'attente avec plateaux
for i, X in enumerate((5560, 5700, 5840, 5980)):
    put(R1, rand_person(740 + i, arms="carry", expr=("neutral", "smile", "talk", "neutral")[i]), X, 220, 1,
        extra=lambda hds, x, y: tray((hds["L"][0] + hds["R"][0]) / 2 - 20, hds["R"][1] + 2, items=(plate,)))

# HUMOUR : cinq desserts sur un seul plateau ------------------------------------------------------
def desserts(hds, x, y):
    cx, cy = (hds["L"][0] + hds["R"][0]) / 2, hds["R"][1] + 2
    o = tray(cx - 22, cy, 44)
    for k in range(5):
        dx, dy = (k % 3) * 12 - 12, -10 - (k // 3) * 14
        o += path(f"M{cx+dx-5},{cy+dy+6} l10,0 l-2,-8 l-6,0 Z", "#f3d6a8", sw=1) + circle(cx + dx, cy + dy - 4, 3.6, ("#c8553d", "#e9c46a", "#8e5572")[k % 3], sw=0.8)
    return o


put(R1, Person(745, hair="spiky", hair_color=HAIR["noir"], skin=SKIN[2], top="#e07a2a", bottom="#2f3a4a", arms="carry", walk=1, expr="grin",
               badge="#3d5a80"), 6230, 120, 1, extra=desserts)
zone("h-desserts", "humour", "Cinq desserts sur un seul plateau", *R1.p(6170, 120, 230), *R1.p(6310, 100))

# caisse
R1.add(240, R1.box(6420, 220, 120, 50, 90, "#8a6a4a"))
x, y = R1.p(6440, 240, 90)
R1.add(239, rect(x + 20, y - 26, 40, 24, "#3a3a42", sw=1.4, rx=2) + rect(x + 26, y - 22, 28, 10, "#9cc5c9", sw=0))
put(R1, rand_person(746, hair="hijab", arms="type", expr="smile", badge="#3d5a80"), 6480, 300, 1, key=300)

# cuisine : piano, marmites, chef qui goûte la sauce
R1.add(340, R1.box(6760, 320, 360, 70, 86, "#9ca3a8") + R1.box(6760, 320, 360, 74, 6, "#5c6b73", Y=86))
for k in range(3):
    x, y = R1.p(6800 + k * 110, 350, 92)
    R1.add(339, rect(x - 4, y - 40, 56, 40, "#c3c9cf", sw=1.6, rx=3) + ellipse(x + 24, y - 40, 28, 5, "#8a8f96", sw=1.2)
           + path(f"M{x+14},{y-50} q4,-10 0,-18 M{x+30},{y-52} q4,-10 0,-18", stroke="#b9c0c4", sw=1.4))
p_chef = rand_person(750, top="#fbfaf6", outfit="shirt", jacket=None, tie=None, badge=None, glasses=False, arms="chin", expr="o", build=1.16)
put(R1, p_chef, 6900, 260, 1, extra=lambda hds, x, y: toque(p_chef)
    + line(hds["R"][0], hds["R"][1], hds["R"][0] + 10, hds["R"][1] + 50, stroke="#8a8f96", sw=2.4)
    + ellipse(hds["R"][0] + 3, hds["R"][1] - 2, 6, 3, "#c8553d", sw=1))
p_ck = rand_person(751, top="#fbfaf6", outfit="shirt", jacket=None, tie=None, badge=None, glasses=False, arms="carry", walk=1, expr="neutral")
put(R1, p_ck, 7150, 160, -1, extra=lambda hds, x, y: toque(p_ck)
    + rect((hds["L"][0] + hds["R"][0]) / 2 - 18, hds["R"][1] - 14, 36, 14, "#c3c9cf", sw=1.4, rx=2))
# plonge
R1.add(380, R1.box(7200, 340, 140, 50, 80, "#b7c4c0"))
put(R1, rand_person(752, top="#5c8a8a", outfit="tshirt", badge=None, back=True, arms="reach"), 7260, 320, 1)
x, y = R1.p(XC0 + 20, 370)
R1.add(370, rect(x, y - 150, 60, 150, "#c3c9cf", sw=1.8, rx=2) + line(x + 30, y - 150, x + 30, y, sw=1.2) + rect(x + 22, y - 90, 4, 20, "#8a8f96", sw=0.8))
art.append(R1.render_items())

# Structure en coupe -------------------------------------------------------------------------
art.append(lower_slabs(GW, GB))
art.append(lower_gable(GW))
art.append(lower_gable(GA))
art.append(lower_facade(GB, col="#d9d2c2"))

# ==========================================================================================
# TERRASSE DU RESTAURANT
# ==========================================================================================
E = Room(0, G_Y, 0)
E.add(-200, poly([EXT.p(5650, -110), EXT.p(7300, -110), EXT.p(7300, -720), EXT.p(5650, -720)], "#d9c3a2", sw=1.8)
      + "".join(line(*EXT.p(X, -110), *EXT.p(X, -720), stroke="#c2a982", sw=1) for X in range(5700, 7300, 50)))


def terrace_table(X, Z, diners, col="#e07a2a", key_extra=""):
    x, y = EXT.p(X, Z)
    E.add(Z + 1, parasol(x, y, 230, col))
    E.add(Z, rect(x - 50, y - 56, 100, 8, "#f4efe6", sw=1.6) + line(x, y - 48, x, y, sw=3) + line(x - 20, y, x + 20, y, sw=2.4))
    for dx, kw in diners:
        E.add(Z + 3, chair_back(*EXT.p(X + dx, Z + 2), "#7a6a55"))
        E.add(Z + 2, put_ext(rand_person(kw.pop("seed"), sit=True, **kw), X + dx, Z + 2, 1 if dx < 0 else -1))


terrace_table(5900, -330, ((-60, dict(seed=760, arms="chin", expr="laugh")), (60, dict(seed=761, arms="explain", expr="talk"))), "#c8553d")
x, y = EXT.p(5900, -330)
E.add(-331, plate(x - 20, y - 60) + coffee_cup(x + 22, y - 58))
terrace_table(6900, -330, ((-60, dict(seed=762, arms="offer", expr="smile")), (60, dict(seed=763, arms="phone", expr="talk"))), "#3d5a80")
x, y = EXT.p(6900, -330)
E.add(-331, plate(x - 18, y - 60, "#7fa868") + coffee_cup(x + 22, y - 58, "#bfe0d8"))

# HUMOUR : le pigeon chipe une frite ---------------------------------------------------------------
PX, PZ = 6400, -560
x, y = EXT.p(PX, PZ)
E.add(PZ + 1, parasol(x, y, 230, "#4f8a5a"))
E.add(PZ, rect(x - 50, y - 56, 100, 8, "#f4efe6", sw=1.6) + line(x, y - 48, x, y, sw=3) + line(x - 20, y, x + 20, y, sw=2.4))
E.add(PZ - 0.5, fries(x - 18, y - 60) + pigeon(x + 30, y - 58, -1)
      + line(x + 18, y - 66, x + 10, y - 70, stroke="#e9b23a", sw=2.4) + plate(x - 30, y - 58, "#c8553d", 9))
E.add(PZ + 3, chair_back(*EXT.p(PX - 70, PZ + 2), "#7a6a55"))
E.add(PZ + 2, put_ext(Person(764, hair="bob", hair_color=HAIR["blond"], skin=SKIN[0], top="#8e5572", bottom="#2f4858", sit=True, arms="shrug",
                             expr="surprised", badge="#4f8a5a", stetho=True), PX - 70, PZ + 2, 1))
zone("h-pigeon", "humour", "Un pigeon chipe une frite", x - 110, y - 240, x + 90, y + 10)

# passants
E.add(-150, put_ext(rand_person(765, walk=1, arms="carry", expr="neutral"), 5500, -150, 1,
                    extra=lambda hds, x, y: tray((hds["L"][0] + hds["R"][0]) / 2 - 20, hds["R"][1] + 2, items=(coffee_cup,))))
E.add(-640, put_ext(rand_person(766, walk=1, arms="phone", expr="talk", stetho=True, badge="#4f8a5a"), 7450, -640, -1,
                    extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10)))
E.add(-200, shrub(7500, -200, 30, 7))
E.add(-620, street_lamp(5600, -620))
E.add(-600, crown_tree(5260, 3000, 1180, 230, 8))      # tronc de l'arbre de raccord (blocs 02 | 03)
promenade_life(E, B.x0, B.x0 + BW)     # réverbères et passants de l'allée principale (raccord avec la ligne 3)
art.append(E.render_items())

B.write()
