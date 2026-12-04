"""Bloc 06 — Bâtiment administratif, aile est, bas (coupe) : étage N0 (sélection des fournisseurs, open space),
rez-de-chaussée (hall d'accueil des partenaires), parvis devant la façade.

Situation à risque : 07 (don intéressé à l'accueil des partenaires) : un collaborateur tient un chèque géant de
soutien ; le corrupteur, déguisé en responsable associatif, lui montre sur sa tablette la prise de parole en faveur
du laboratoire qu'il vient de faire.
Leurres : réunion normale de sélection des fournisseurs (jumelle de la situation 05) ; un manager remet un
trophée à une collaboratrice (jumelle de la situation 07).
Humour : un livreur derrière une pile de colis plus haute que lui ; un écran couvert de notes repositionnables.

Raccords : la cloison entre les blocs 05 et 06 (x 2600–2640) est dessinée ici ; parvis partagé avec le bloc 10.
Emprise dans le master : colonne 1, ligne 1.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(6, 1, 1, "Bâtiment administratif est, bas : sélection des fournisseurs, hall d'accueil")
zone, art = B.zone, B.art
XP, XE = ADMIN_SPLIT_X, ADMIN_EAST_X
GA = OX + XE
GB = GA + 45

# Fond -----------------------------------------------------------------------------------------
art.append(landscape(GA, B.x0 + BW))
art.append(exterior(B.x0, B.x0 + BW, G_Y, B.y0 + BH))
art.append(parvis())

# ==========================================================================================
# ÉTAGE N0 : sélection des fournisseurs, open space
# ==========================================================================================
R0, g = storey(N0_Y, "#dfe3d6", "#c7b08a", "wood", X0=XP, X1=XE)
art += g
top = N0_Y - 540
for X in (2700, 3500, 4300):
    x, y = R0.p(X, 400, 120)
    art.append(window(x, y - 150, 200, 150, seed=X + 50))
    art.append(light_patch(R0, X, 200))
for X in (2900, 3700, 4350):
    x, y = R0.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#cfd8c8"))

# LEURRE : une réunion normale de sélection des fournisseurs ---------------------------------
x, y = R0.p(2700, 400, 130)
art.append(screen_slide(x, y - 115, 210, 112, logo="#4f8a5a"))
R0.add(170, table(R0, 2640, 170, 520, 110, col="#e8d5b0"))
xt, yt = R0.p(2640, 170, 66)
R0.add(169.5, "".join(doc(xt + 40 + k * 120, yt - 28, 24, 28, ("circle", "#4f8a5a"), rot=(-5, 3, 6, -3)[k]) for k in range(4))
       + coffee_cup(xt + 100, yt - 8) + coffee_cup(xt + 330, yt - 8, "#e9c46a"))
for i, (X, kw) in enumerate(((2740, dict(hair="bun", hair_color=HAIR["gris"], skin=SKIN[1], top="#6b4e71", age=1, arms="write", expr="neutral")),
                             (2900, dict(hair="short", hair_color=HAIR["noir"], skin=SKIN[5], top="#f4efe6", jacket="#355c4b", arms="chin",
                                         expr="thinking")),
                             (3060, dict(hair="long", hair_color=HAIR["auburn"], skin=SKIN[0], top="#588b8b", arms="write", expr="smile",
                                         glasses=True)))):
    px, py = R0.p(X, 300)
    R0.add(301, chair_back(px, py, "#3c4a5a"))
    put(R0, Person(610 + i, badge="#3d5a80", sit=True, bottom="#2f3a4a", **kw), X, 300, 1)
put(R0, rand_person(613, hair="short", jacket="#5c6b73", tie="#3d5a80", badge="#e07a2a", arms="explain", expr="talk"), 3240, 220, -1)
x, y = R0.p(3280, 200)
R0.add(199, briefcase(x - 10, y - 20, "#5a3a26", logo="#4f8a5a"))
zone("l-selection", "leurre", "Une réunion normale de sélection des fournisseurs", *R0.p(2640, 300, 250), *R0.p(3320, 160))

# HUMOUR : l'écran entièrement couvert de notes repositionnables ------------------------------
DXp, DZp = 3500, 160
R0.add(DZp, desk(R0, DXp, DZp, 180, 70))
xd, yd = R0.p(DXp, DZp, 68)
notes = monitor_front(xd + 90, yd - 72, w=56, h=36, content="chart", seed=4)
for k in range(18):
    nx, ny = xd + 64 + (k % 6) * 9 - (k // 6) * 2, yd - 90 + (k // 6) * 11 + (k % 2) * 2
    notes += f'<g transform="rotate({(k * 37) % 30 - 15} {f(nx + 5)} {f(ny + 5)})">' + rect(nx, ny, 10, 10, ("#f4e285", "#f7b2b7", "#bfe0d8")[k % 3], sw=0.8) + "</g>"
notes += rect(xd + 20, yd - 6, 24, 6, "#5c6b73", sw=1, rx=1)
R0.add(DZp - 0.5, notes)
put(R0, Person(614, hair="spiky", hair_color=HAIR["blond"], skin=SKIN[0], top="#c8553d", sit=True, back=True, arms="shrug"), DXp + 90, DZp - 40, 1)
R0.add(DZp - 41, office_chair(*R0.p(DXp + 90, DZp - 50)))
zone("h-postit", "humour", "Un écran couvert de notes repositionnables", *R0.p(DXp - 10, DZp, 220), *R0.p(DXp + 200, DZp - 60))

# open space
workstation(R0, 3800, 300, 620)
workstation(R0, 4170, 300, 621, arms="phone", expr="talk")
workstation(R0, 3950, 120, 622, facing_viewer=False, content="table")
workstation(R0, 4380, 110, 623, facing_viewer=False, content="chart")
put(R0, rand_person(624, arms="hold_doc", expr="talk"), 3420, 340, 1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
put(R0, rand_person(625, arms="crossed", expr="smile"), 3500, 330, -1)
put(R0, rand_person(626, arms="carry", walk=1, expr="neutral"), 3770, 50, 1,
    extra=lambda hds, x, y: rect((hds["L"][0] + hds["R"][0]) / 2 - 15, hds["R"][1] - 12, 30, 14, "#e0a458", sw=1.2, rx=2))
x, y = R0.p(4560, 360)
R0.add(360, plant(x, y, 1.4, pot="#588b8b", seed=61))
x, y = R0.p(4560, 200)
R0.add(200, printer(x, y))
put(R0, rand_person(627, arms="reach", expr="worried"), 4520, 160, 1)
art.append(R0.render_items())

# ==========================================================================================
# REZ-DE-CHAUSSÉE : hall d'accueil des partenaires
# ==========================================================================================
R1, g = storey(G_Y, "#e9e2d2", "#d9d2c0", "herringbone", X0=XP, X1=XE)
art += g
top = G_Y - 540
for X in (3250, 4250):
    x, y = R1.p(X, 400, 110)
    art.append(window(x, y - 170, 240, 170, seed=X + 70))
    art.append(light_patch(R1, X, 240))
# mur du logo de l'entreprise (emblème sans texte)
x, y = R1.p(2800, 400, 150)
art.append(rect(x - 10, y - 130, 220, 130, "#3d5a80", sw=2) + circle(x + 100, y - 66, 40, "#f4efe6", sw=1.8)
           + path(f"M{x+80},{y-50} q20,-50 44,-34 q-6,30 -44,34 Z", "#4f8a5a", sw=1.6) + line(x + 80, y - 50, x + 112, y - 80, stroke="#f4efe6", sw=1.4))
for X in (2950, 3850):
    x, y = R1.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#e9c46a"))

# accueil
R1.add(300, R1.box(2560, 260, 280, 60, 100, "#a77b52") + R1.box(2560, 260, 280, 64, 8, "#e8d5b0", Y=100))
put(R1, rand_person(630, hair="bob", top="#3d5a80", badge="#3d5a80", arms="type", expr="smile"), 2700, 340, 1, key=340)
x, y = R1.p(2600, 300, 108)
R1.add(299, monitor_back(x + 40, y - 30) + plant(x + 210, y + 2, 0.5, seed=62))
put(R1, rand_person(631, arms="hold_doc", expr="talk", badge="#e07a2a"), 2760, 200, -1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))

# HUMOUR : le livreur derrière sa pile de colis -----------------------------------------------
def tower(hds, x, y):
    cx, cy = (hds["L"][0] + hds["R"][0]) / 2, hds["R"][1] + 4
    o = ""
    for i in range(9):
        w = (34, 30, 38, 26, 32, 28, 36, 24, 30)[i]
        o += parcel(cx - w / 2 + (i % 3 - 1) * 3, cy - 20 * (i + 1), w, 20, ("#c9a06a", "#d8b07a", "#b8905a")[i % 3])
    return o


put(R1, Person(632, hair="short", hair_color=HAIR["brun"], skin=SKIN[4], top="#e9b23a", bottom="#5c4a36", hat="cap", vest=True,
               arms="carry", walk=1, expr="worried", badge=None), 3020, 70, 1, extra=tower)
zone("h-colis", "humour", "Un livreur derrière une pile de colis plus haute que lui", *R1.p(2960, 70, 320), *R1.p(3120, 50))

# salon d'attente
for X in (3200, 3300):
    x, y = R1.p(X, 330)
    R1.add(330, armchair(x, y, "#588b8b"))
put(R1, rand_person(633, sit=True, arms="phone", expr="neutral", badge="#e07a2a"), 3196, 326, 1, key=329,
    extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10))
R1.add(320, R1.box(3240, 290, 50, 30, 36, "#e8d5b0"))

# SITUATION 07 — le don intéressé ---------------------------------------------------------------
SX, SZ = 3560, 200


def cheque(hds, x, y):
    cx = (hds["L"][0] + hds["R"][0]) / 2
    cy = min(hds["L"][1], hds["R"][1])
    return big_cheque(cx - 50, cy - 40, 112, 50)


# le collaborateur tient le chèque géant de soutien
p_mgr = Person(634, hair="receding", hair_color=HAIR["gris"], skin=SKIN[1], top="#f4efe6", jacket="#2f4858", tie="#e0a458", badge="#3d5a80",
               age=1, build=1.12, arms="give2", expr="grin", look=1)
put(R1, p_mgr, SX, SZ, 1, extra=cheque)
# le responsable de l'association (le corrupteur) lui montre sa prise de parole en faveur du laboratoire
p07 = corrupter("associatif", arms="hold_doc", expr="sly", look=-1)
put(R1, p07, SX + 210, SZ - 10, -1, extra=lambda hds, x, y: tablet_speech(hds["R"][0] - 30, hds["R"][1] - 30, 46, 34))
x, y = R1.p(SX + 260, SZ - 30)
R1.add(SZ - 31, envelope(x - 6, y - 18, 30, 18, rot=-6, thick=True))
zone("s07", "risque", "Le don intéressé", *R1.p(SX - 70, SZ, 250), *R1.p(SX + 300, SZ - 40))

# LEURRE : un manager remet un trophée ------------------------------------------------------------
TXr, TZr = 4080, 290
put(R1, Person(635, hair="short", hair_color=HAIR["noir"], skin=SKIN[5], top="#f1e3c8", jacket="#6b4e71", badge="#3d5a80", arms="give2",
               expr="smile"), TXr, TZr, 1, extra=lambda hds, x, y: trophy((hds["L"][0] + hds["R"][0]) / 2 + 4, min(hds["L"][1], hds["R"][1]) + 4, 1.1))
put(R1, Person(636, hair="ponytail", hair_color=HAIR["roux"], skin=SKIN[0], top="#4f6d3a", badge="#3d5a80", arms="cheer", expr="laugh",
               legwear="skirt", bottom="#2f4858"), TXr + 100, TZr - 10, -1)
put(R1, rand_person(637, arms="cheer", expr="laugh", badge="#3d5a80"), TXr + 200, TZr + 50, -1)
put(R1, rand_person(638, arms="thumbsup", expr="smile", badge="#3d5a80"), TXr - 70, TZr + 60, 1)
zone("l-trophee", "leurre", "Un manager remet un trophée à une collaboratrice", *R1.p(TXr - 110, TZr + 60, 240), *R1.p(TXr + 240, TZr - 20))

# ambiance du hall
put(R1, rand_person(640, arms="carry", walk=1, expr="neutral", badge="#e07a2a"), 3330, 60, 1,
    extra=lambda hds, x, y: briefcase((hds["L"][0] + hds["R"][0]) / 2 - 14, hds["R"][1] - 4, "#4a3426"))
put(R1, rand_person(641, arms="phone", walk=1, expr="talk", badge="#3d5a80"), 3950, 60, -1,
    extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10))
put(R1, rand_person(642, top="#2f3a4a", bottom="#2f3a4a", badge="#3d5a80", arms="crossed", expr="neutral", hat="cap"), 4560, 300, -1)
for X in (3420, 4500):
    x, y = R1.p(X, 380)
    R1.add(380, plant(x, y, 1.6, pot="#a77b52", seed=X))
art.append(R1.render_items())

# Structure en coupe : cloison de la couture, dalles, pignon est et façade ------------------------
art.append(lower_slabs(B.x0 - 20, GB))
for oy in (N0_Y, G_Y):
    art.append(wall_section(OX + XP - 40, oy - 540, oy + 1, 40))
art.append(lower_facade(GB))
art.append(lower_gable(GA))

# ==========================================================================================
# PARVIS
# ==========================================================================================
E = Room(0, G_Y, 0)
for i, (X, c) in enumerate(((3150, "#3d5a80"), (3230, "#4f8a5a"), (3310, "#e9c46a"))):
    x, y = EXT.p(X, -640)
    E.add(-640, line(x, y, x, y - 280, stroke="#8a8f96", sw=4) + path(f"M{x},{y-276} q30,-10 56,4 q-26,14 0,30 q-28,-14 -56,-4 Z", c, sw=1.6))
E.add(-600, shrub(2950, -600, 34, 4))
E.add(-200, shrub(4800, -200, 30, 5))
E.add(-650, street_lamp(4700, -650))
E.add(-300, put_ext(rand_person(650, walk=1, arms="carry", expr="smile"), 3150, -300, 1,
                    extra=lambda hds, x, y: briefcase((hds["L"][0] + hds["R"][0]) / 2 - 14, hds["R"][1] - 4, "#5a3a26")))
E.add(-450, put_ext(rand_person(651, arms="explain", expr="talk"), 3700, -450, 1))
E.add(-450, put_ext(rand_person(652, arms="hold_doc", expr="smile"), 3790, -460, -1,
                    extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)))
E.add(-620, put_ext(rand_person(653, walk=1, arms="phone", expr="talk"), 4300, -620, -1,
                    extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10)))
E.add(-250, put_ext(rand_person(654, walk=1, arms="down", expr="neutral", outfit="tshirt"), 4200, -250, 1))
promenade_life(E, B.x0, B.x0 + BW)     # réverbères et passants de l'allée principale (raccord avec la ligne 3)
art.append(E.render_items())

B.write()
