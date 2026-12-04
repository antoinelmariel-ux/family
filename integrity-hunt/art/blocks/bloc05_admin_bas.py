"""Bloc 05 — Bâtiment administratif, aile ouest, bas (coupe) : étage N0 (salles de réunion), rez-de-chaussée
(bureaux administratifs, courrier), trottoir devant la façade.

Situations à risque : 05 (conflit d'intérêts, salle de réunion), 09 (contournement des contrôles par fractionnement,
bureaux administratifs). Le corrupteur n'y est que le tiers intéressé (prestataire candidat, vendeur).
Leurres : collègues qui se montrent des photos de vacances ; trois copies d'un même document pour une réunion.
Humour : arroser une plante peinte sur une affiche ; un chat devant la caméra pendant une visio.

Emprise dans le master : colonne 0, ligne 1.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from props2 import *  # noqa
from toonperson import use_toon

Person = use_toon()

B = Block(5, 0, 1, "Bâtiment administratif ouest, bas : salles de réunion, bureaux administratifs")
zone, art = B.zone, B.art
XMAX = ADMIN_SPLIT_X - 80          # rien de vivant au-delà : la cloison de la couture est dessinée par le bloc 06

# Fond : ciel et prairie à gauche du pignon, sol extérieur devant ----------------------------
art.append(landscape(B.x0, OX))
art.append(exterior(B.x0, B.x0 + BW, G_Y, B.y0 + BH))
# fin du tronc de l'arbre du bloc 01 (tree(70, 1540, 900, 3)) jusqu'au sol
art.append(path("M56,1530 C54,1900 52,2400 46,2690 q-14,10 -22,14 l34,-4 l6,8 l8,-8 l30,6 q-12,-8 -20,-18 "
                "C80,2400 84,1900 88,1530 Z", "#7a5a3a", sw=2))
art.append(path("M64,1700 q6,30 2,60 M76,2050 q-4,40 0,70 M60,2380 q8,20 4,50", stroke="#5e4329", sw=1.4))

# ==========================================================================================
# ÉTAGE N0 : salles de réunion
# ==========================================================================================
R0, g = storey(N0_Y, "#dfe3d6", "#c7b08a", "wood")
art += g
top = N0_Y - 540
for X in (140, 1260, 1900):
    x, y = R0.p(X, 400, 120)
    art.append(window(x, y - 150, 200, 150, seed=X + 50))
    art.append(light_patch(R0, X, 200))
for X in (420, 1500, 2150):
    x, y = R0.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#cfd8c8"))
# cloison vitrée de la salle de réunion
gx = [R0.p(1180, 0), R0.p(1180, 400), R0.p(1180, 400, 300), R0.p(1180, 0, 300)]
R0.add(401, poly(gx, "#cfe3e1", sw=2, extra='opacity="0.45"') + "".join(
    line(*R0.p(1180, z), *R0.p(1180, z, 300), stroke="#8fa9a6", sw=1.4) for z in (100, 200, 300)))

# SITUATION 05 — conflit d'intérêts ---------------------------------------------------------
x, y = R0.p(520, 400, 130)
art.append(screen_slide(x, y - 115, 210, 112, logo="#a37a45"))     # présentation du prestataire candidat
R0.add(170, table(R0, 420, 170, 520, 110, col="#e8d5b0"))
xt, yt = R0.p(420, 170, 66)
R0.add(169.5, doc(xt + 60, yt - 26, 24, 28, ("tri", "#a37a45"), rot=-6) + doc(xt + 200, yt - 26, 24, 28, ("tri", "#a37a45"), rot=4)
       + coffee_cup(xt + 130, yt - 8) + coffee_cup(xt + 280, yt - 8, "#bfe0d8"))
# membres du jury, derrière la table
for i, (X, kw) in enumerate(((520, dict(hair="short", hair_color=HAIR["gris"], skin=SKIN[3], jacket="#2f4858", tie="#a44a3f", age=1,
                                        arms="write", expr="neutral", look=-1)),
                             (680, dict(hair="hijab", hair_color="#355c4b", skin=SKIN[2], top="#f4efe6", arms="chin", expr="thinking")))):
    px, py = R0.p(X, 300)
    R0.add(301, chair_back(px, py, "#3c4a5a"))
    put(R0, Person(510 + i, badge="#3d5a80", sit=True, bottom="#2f3a4a", **kw), X, 300, 1)
# le membre du jury lié au candidat : clin d'œil, pouce levé, photo de vacances avec lui posée sur son dossier
px, py = R0.p(840, 300)
R0.add(301, chair_back(px, py, "#3c4a5a"))
put(R0, Person(512, hair="bob", hair_color=HAIR["chatain"], skin=SKIN[1], top="#c8553d", badge="#3d5a80", sit=True, arms="wave",
               expr="wink", look=1, legwear="skirt", bottom="#2f3a4a"), 840, 300, 1)
xp, yp = R0.p(800, 172, 66)
R0.add(169.4, rect(xp - 6, yp - 6, 70, 8, "#3d5a80", sw=1.2) + holiday_photo(xp + 4, yp - 56, 52, 50, a=(SKIN[1], HAIR["chatain"])))
# le prestataire candidat (le corrupteur) présente, tourné vers le jury
p05 = corrupter("candidat", arms="explain", expr="smile", look=-1)
put(R0, p05, 1020, 220, -1)
x, y = R0.p(1060, 200)
R0.add(199, briefcase(x - 10, y - 20, "#4a4a52", logo="#a37a45"))
zone("s05", "risque", "Le conflit d'intérêts", *R0.p(780, 300, 250), *R0.p(1110, 160))
# un quatrième membre du jury, de dos, côté spectateur
put(R0, rand_person(513, sit=True, back=True, arms="type"), 600, 120, 1)
R0.add(119, office_chair(*R0.p(600, 110)))

# LEURRE : des collègues se montrent leurs photos de vacances (coin café) ---------------------
x, y = R0.p(1330, 370)
R0.add(370, cooler(x, y))
p_tab = Person(514, hair="spiky", hair_color=HAIR["noir"], skin=SKIN[4], top="#4f6d3a", bottom="#3b3f46", arms="give2", expr="laugh")
put(R0, p_tab, 1420, 300, 1, extra=lambda hds, x, y: tablet_photo((hds["L"][0] + hds["R"][0]) / 2 - 22, min(hds["L"][1], hds["R"][1]) - 30, 46, 34,
                                                                    a=(SKIN[4], HAIR["noir"]), fox=False, b=(SKIN[1], HAIR["blond"])))
put(R0, Person(515, hair="ponytail", hair_color=HAIR["blond"], skin=SKIN[1], top="#e0a458", bottom="#2f4858", arms="chin", expr="smile"),
    1540, 290, -1, extra=lambda hds, x, y: coffee_cup(hds["R"][0] + 2, hds["R"][1] + 4))
put(R0, rand_person(516, arms="hips", expr="laugh"), 1480, 360, -1)
zone("l-photos", "leurre", "Des collègues se montrent leurs photos de vacances", *R0.p(1360, 360, 250), *R0.p(1600, 290))

# HUMOUR : visio… et le chat s'installe devant la caméra -------------------------------------
DXc, DZc = 1700, 150
R0.add(DZc, desk(R0, DXc, DZc, 180, 70))
xd, yd = R0.p(DXc, DZc, 68)
R0.add(DZc - 0.5, monitor_front(xd + 90, yd - 72, w=56, h=36, content="call", seed=9))
R0.add(DZc - 0.6, cat(xd + 118, yd - 1, 1.15, col="#6b6b70", facing=-1))
put(R0, Person(517, hair="short", hair_color=HAIR["brun"], skin=SKIN[2], top="#3d5a80", sit=True, back=True, arms="shrug"), DXc + 90, DZc - 40, 1)
R0.add(DZc - 41, office_chair(*R0.p(DXc + 90, DZc - 50)))
zone("h-visio", "humour", "Un chat s'installe devant la caméra pendant une visio", *R0.p(DXc - 10, DZc, 200), *R0.p(DXc + 200, DZc - 60))

# ambiance N0
workstation(R0, 200, 260, 520)
workstation(R0, 2000, 300, 521, arms="phone", expr="talk")
put(R0, rand_person(522, arms="hold_doc", walk=1, expr="neutral"), 1300, 60, 1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
put(R0, rand_person(523, arms="carry", walk=1, expr="smile"), 2150, 90, -1,
    extra=lambda hds, x, y: rect((hds["L"][0] + hds["R"][0]) / 2 - 16, hds["R"][1] - 10, 32, 12, "#3d5a80", sw=1.2, rx=2))
x, y = R0.p(2240, 360)
R0.add(360, plant(x, y, 1.3, pot="#588b8b", seed=31))
x, y = R0.p(60, 360)
R0.add(360, plant(x, y, 1.2, pot="#e0a458", seed=32))
art.append(R0.render_items())

# ==========================================================================================
# REZ-DE-CHAUSSÉE : bureaux administratifs, courrier
# ==========================================================================================
R1, g = storey(G_Y, "#ece0c8", "#b9b2a2", "carpet")
art += g
top = G_Y - 540
for X in (300, 1100, 2000):
    x, y = R1.p(X, 400, 120)
    art.append(window(x, y - 150, 200, 150, seed=X + 70))
    art.append(light_patch(R1, X, 200))
for X in (380, 1250, 2050):
    x, y = R1.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#e0a458"))

# courrier : casiers et chariot
R1.add(380, pigeonholes(R1, 40, 362, 170, 170, seed=5))
put(R1, rand_person(530, back=True, arms="reach"), 120, 320, 1)
x, y = R1.p(280, 300)
R1.add(300, mail_cart(x, y))

# SITUATION 09 — le fractionnement ------------------------------------------------------------
DX9, DZ9 = 700, 190
x, y = R1.p(DX9 + 80, 400, 150)
art.append(threshold_memo(x, y - 46))                       # au-delà de 20000 €, deux signatures
R1.add(DZ9, desk(R1, DX9, DZ9, 230, 80, col="#b48a62"))
xd, yd = R1.p(DX9, DZ9, 68)
R1.add(DZ9 - 0.5, request_form(xd + 18, yd - 40, rot=-4) + request_form(xd + 56, yd - 42) + request_form(xd + 94, yd - 40, rot=5)
       + monitor_front(xd + 160, yd - 70, content="table", seed=19) + rect(xd + 196, yd - 12, 26, 8, "#7a6a55", sw=1.2, rx=1))
px, py = R1.p(DX9 + 110, DZ9 + 70)
R1.add(DZ9 + 71, chair_back(px, py, "#5a4a3a"))
put(R1, Person(531, hair="receding", hair_color=HAIR["brun"], skin=SKIN[2], top="#f1e3c8", tie="#3d5a80", badge="#3d5a80", glasses=True,
               sit=True, arms="write", expr="nervous", look=1), DX9 + 110, DZ9 + 70, 1)
# le vendeur (le corrupteur) découpe une grosse commande en trois


def cut_order(hds, x, y):
    (lx, ly), (rx, ry) = hds["L"], hds["R"]
    a, b = (lx, ly - 6), (rx, ry - 6)
    if a[0] > b[0]:
        a, b = b, a
    x0, x1 = (a[0] + b[0]) / 2 - 62, (a[0] + b[0]) / 2 + 40
    yy = max(a[1], b[1]) - 24
    o = rect(x0, yy, x1 - x0, 34, "#fbf7ee", sw=1.4, rx=1)
    w3 = (x1 - x0) / 3
    for k in range(3):
        o += rect(x0 + k * w3 + 3, yy + 3, 6, 6, "#e0a458", sw=0.8) + amount(x0 + k * w3 + w3 / 2, yy + 27, "19000", size=8)
        if k:
            o += line(x0 + k * w3, yy - 3, x0 + k * w3, yy + 37, stroke="#c8553d", sw=1.2, extra='stroke-dasharray="3 2"')
    return o + scissors(x1 + 18, yy + 17, 1.2, ang=180)


put(R1, corrupter("vendeur", arms="give2", expr="sly", look=-1), DX9 + 330, DZ9 - 20, -1, extra=cut_order)
x, y = R1.p(DX9 + 360, DZ9 - 50)
R1.add(DZ9 - 51, request_form(x - 6, y - 30, rot=-30) + request_form(x + 22, y - 22, rot=22))      # chutes au sol
zone("s09", "risque", "Le contournement des contrôles", *R1.p(DX9 - 10, 400, 240), *R1.p(DX9 + 410, DZ9 - 60))

# LEURRE : trois copies d'un même document, pour une réunion ----------------------------------
x, y = R1.p(1330, 360)
R1.add(360, R1.box(1330, 340, 110, 60, 90, "#dcdcd6") + rect(x + 14, y - 112, 70, 10, "#5c6b73", sw=1.2))
put(R1, Person(532, hair="long", hair_color=HAIR["noir"], skin=SKIN[5], top="#8e5572", legwear="skirt", bottom="#3b3b3b", arms="hold_doc",
               expr="smile"), 1500, 310, -1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 18, hds["R"][1] - 22, 20, 26, ("circle", "#3d5a80"), rot=-10)
    + doc(hds["R"][0] - 12, hds["R"][1] - 22, 20, 26, ("circle", "#3d5a80")) + doc(hds["R"][0] - 6, hds["R"][1] - 22, 20, 26, ("circle", "#3d5a80"), rot=10))
zone("l-copies", "leurre", "Trois copies d'un même document pour une réunion", *R1.p(1320, 360, 240), *R1.p(1560, 300))

# HUMOUR : il arrose la plante… peinte sur une affiche ----------------------------------------
x, y = R1.p(1820, 400, 90)
art.append(painted_plant(x, y - 96, 72, 96))
put(R1, Person(533, hair="bald", hair_color=HAIR["gris"], skin=SKIN[3], top="#9cb8b0", bottom="#5c6b73", beard=True, age=1, back=True,
               arms="offer"), 1830, 320, 1, extra=lambda hds, x, y: watering_can(hds["R"][0] + 6, hds["R"][1] + 2, 1.0, ang=-18))
zone("h-plante", "humour", "Il arrose une plante… peinte sur une affiche", *R1.p(1790, 400, 260), *R1.p(1960, 310))

# ambiance RDC
workstation(R1, 260, 120, 540, facing_viewer=False, content="table")
workstation(R1, 1150, 250, 541, col="#b48a62", arms="type")
workstation(R1, 2000, 120, 542, facing_viewer=False, content="chart")
put(R1, rand_person(543, arms="phone", expr="talk", walk=1), 1620, 70, 1, extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10))
put(R1, rand_person(544, arms="hold_doc", expr="neutral"), 520, 40, -1, extra=lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26))
put(R1, rand_person(545, arms="crossed", expr="smile"), 2240, 300, -1)
x, y = R1.p(2290, 360)
R1.add(360, plant(x, y, 1.4, pot="#8e5572", seed=33))
art.append(R1.render_items())

# Structure en coupe -------------------------------------------------------------------------
art.append(lower_slabs(OX - 45, BW + 20))
art.append(lower_gable(OX - 45))

# ==========================================================================================
# TROTTOIR DEVANT LA FAÇADE
# ==========================================================================================
E = Room(0, G_Y, 0)
for X, Z, sd in ((300, -110, 1), (980, -110, 2), (1900, -110, 3)):
    E.add(Z, shrub(X, Z, 28, sd))
E.add(-650, street_lamp(1350, -650))
E.add(-420, bench_ext(640, -420))
E.add(-421, put_ext(rand_person(550, sit=True, arms="hold_doc", expr="neutral", glasses=True), 610, -421, 1,
                    extra=lambda hds, x, y: doc(hds["R"][0] - 14, hds["R"][1] - 22, 26, 20, lines=3)))
E.add(-421, put_ext(rand_person(551, sit=True, arms="chin", expr="smile"), 680, -421, -1))
E.add(-300, put_ext(rand_person(552, walk=1, arms="carry", expr="neutral"), 1150, -300, 1,
                    extra=lambda hds, x, y: briefcase((hds["L"][0] + hds["R"][0]) / 2 - 14, hds["R"][1] - 4, "#5a3a26")))
E.add(-560, put_ext(rand_person(553, walk=1, arms="phone", expr="talk"), 1700, -560, -1,
                    extra=lambda hds, x, y: phone(hds["R"][0] - 4, hds["R"][1] - 10)))
E.add(-520, put_ext(rand_person(554, walk=1, arms="down", expr="smile", outfit="tshirt"), 2050, -480, 1))
E.add(-240, put_ext(rand_person(555, arms="wave", expr="laugh"), 300, -240, 1))
promenade_life(E, B.x0, B.x0 + BW)     # réverbères et passants de l'allée principale (raccord avec la ligne 3)
art.append(E.render_items())

B.write()
