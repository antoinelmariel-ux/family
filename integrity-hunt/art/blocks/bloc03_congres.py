"""Bloc 03 — Centre de congrès scientifique (coupe) : toit, amphithéâtre, hall d'exposition
(accueil, stands, session de posters).

Situation à risque contenue : 04 (l'invitation inappropriée). En marge d'un stand, derrière la cloison,
LE CORRUPTEUR (déguisé en délégué : nœud papillon, lunettes) glisse à un professionnel de santé deux billets
sans lien avec le congrès (pictogrammes de stade et d'opéra).
Leurres : un professionnel de santé présente ses travaux dans l'amphithéâtre ; sur un autre stand, un délégué
remet une documentation scientifique à un professionnel de santé (même geste, contexte normal).
Convention : les professionnels de santé portent un stéthoscope (cordon de badge vert au congrès).
Humour : chercheur qui cherche ses lunettes… posées sur sa tête ; retardataire qui entre sur la pointe des pieds.
Personnage récurrent : fouille les badges de l'accueil, à la recherche du sien.

Emprise dans le master : colonne 2, ligne 0 (repère global).
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
from campus import *  # noqa
from toonperson import use_toon

Person = use_toon()   # bloc dessiné avec le nouveau générateur : tous les personnages sont des ToonPerson

B = Block(3, 2, 0, "Centre de congrès scientifique : amphithéâtre, hall d'exposition")
zone, art = B.zone, B.art
XC0, XC1 = 5345, 7365          # murs intérieurs ouest et est du centre de congrès (X pièce, repère commun)
GW = OX + XC0 - 45             # x écran du nu extérieur du pignon ouest
GA = OX + XC1                  # x écran du nu intérieur du pignon est
GB = GA + 45
HCP = "#4f8a5a"                # cordon de badge des professionnels de santé
EXHIB = "#e07a2a"              # cordon des exposants (tiers)


# ------------------------------------------------------------------------------------------
# Objets propres au bloc
# ------------------------------------------------------------------------------------------
def molecule(x, y, s=1.0, col="#3d5a80"):
    """Pictogramme du congrès : trois atomes reliés."""
    a, b, c = (x - 14 * s, y + 8 * s), (x, y - 8 * s), (x + 15 * s, y + 6 * s)
    return (line(*a, *b, sw=2.2 * s) + line(*b, *c, sw=2.2 * s)
            + circle(*a, 6 * s, col, sw=1.4) + circle(*b, 7 * s, "#e0a458", sw=1.4) + circle(*c, 5 * s, "#c8553d", sw=1.4))


def stadium_picto(x, y, s=1.0):
    return (ellipse(x, y, 11 * s, 6.5 * s, "#c9ccd1", sw=1) + ellipse(x, y, 7 * s, 3.8 * s, "#6fae5a", sw=0.8)
            + line(x, y - 3.8 * s, x, y + 3.8 * s, stroke="#f4f4f0", sw=0.7))


def opera_picto(x, y, s=1.0):
    return (rect(x - 10 * s, y - 7 * s, 20 * s, 14 * s, "#2e2e36", sw=1, rx=1)
            + path(f"M{x-10*s},{y-7*s} q5,{9*s} 0,{14*s} Z M{x+10*s},{y-7*s} q-5,{9*s} 0,{14*s} Z", "#a4303a", sw=0.8)
            + circle(x, y + 2 * s, 2.2 * s, "#e9c46a", sw=0))


def ticket(x, y, kind, rot=0):
    """Billet (talon perforé) ; kind : 'stade' ou 'opera'. Aucun texte."""
    picto = stadium_picto(x + 11, y + 9, 0.85) if kind == "stade" else opera_picto(x + 11, y + 9, 0.85)
    g = (rect(x, y, 30, 18, "#f6e7b8" if kind == "stade" else "#f3d6d9", sw=1.2, rx=1.5) + picto
         + line(x + 23, y + 1.5, x + 23, y + 16.5, stroke="#9c8f7c", sw=0.9, extra='stroke-dasharray="1.6 1.6"')
         + circle(x + 26.5, y + 9, 1.5, "#9c8f7c", sw=0))
    return f'<g transform="rotate({rot} {x} {y})">{g}</g>'


def brochure(x, y, col="#3d5a80", rot=0):
    g = (rect(x, y, 18, 24, "#fbf7ee", sw=1.2, rx=1) + rect(x, y, 18, 7, col, sw=0)
         + molecule(x + 9, y + 15, 0.32, col) + line(x + 3, y + 21, x + 15, y + 21, stroke="#9c8f7c", sw=0.8))
    return f'<g transform="rotate({rot} {x + 9} {y + 12})">{g}</g>'


def poster(x, y, w, h, kind=0, col="#3d5a80"):
    o = rect(x, y, w, h, "#fbfaf6", sw=1.6) + rect(x, y, w, h * 0.13, col, sw=0) + rect(x, y, w, h, "none", sw=1.6)
    o += "".join(line(x + 6, y + h * (0.2 + 0.05 * k), x + w * 0.45, y + h * (0.2 + 0.05 * k), stroke="#9c8f7c", sw=0.9) for k in range(4))
    if kind == 0:     # courbes
        o += path(f"M{x+w*0.52},{y+h*0.5} q{w*0.1},-{h*0.25} {w*0.2},-{h*0.1} t{w*0.2},-{h*0.15}", stroke="#c8553d", sw=1.6)
        o += path(f"M{x+w*0.52},{y+h*0.5} q{w*0.15},-{h*0.05} {w*0.4},-{h*0.12}", stroke="#3d5a80", sw=1.6)
        o += line(x + w * 0.52, y + h * 0.18, x + w * 0.52, y + h * 0.5, sw=1) + line(x + w * 0.52, y + h * 0.5, x + w * 0.95, y + h * 0.5, sw=1)
    elif kind == 1:   # barres
        for k, hh in enumerate((0.18, 0.3, 0.12, 0.26)):
            o += rect(x + w * (0.55 + k * 0.1), y + h * (0.5 - hh), w * 0.07, h * hh, ["#3d5a80", "#e0a458", "#588b8b", "#c8553d"][k], sw=0.8)
    else:             # molécule
        o += molecule(x + w * 0.72, y + h * 0.34, w / 70, col)
    for k in range(3):   # bas du poster : figures et colonnes
        o += rect(x + 6 + k * (w - 12) / 3, y + h * 0.6, (w - 12) / 3 - 5, h * 0.18, "#e8eef0", sw=0.8)
        o += "".join(line(x + 8 + k * (w - 12) / 3, y + h * (0.83 + 0.04 * j), x + (k + 1) * (w - 12) / 3, y + h * (0.83 + 0.04 * j),
                          stroke="#b5ab9a", sw=0.8) for j in range(3))
    return o


def poster_board(r, X, Z, kinds, cols):
    """Panneau d'exposition double face posé au sol, deux posters côte à côte."""
    o = r.box(X, Z, 6, 6, 70, "#6b6b73") + r.box(X + 224, Z, 6, 6, 70, "#6b6b73")
    o += r.box(X - 4, Z, 238, 10, 130, "#d9d4ca", Y=70)
    x, y = r.p(X, Z, 196)
    for k in range(2):
        o += poster(x + 6 + k * 114, y + 6, 104, 118, kinds[k], cols[k])
    return o


def stand_backdrop(r, X, Z, w, col, picto):
    """Fond de stand : grand panneau imprimé (bande de couleur, pictogramme, écran)."""
    o = r.box(X, Z, w, 12, 250, "#f4f1ea")
    x, y = r.p(X, Z, 250)
    o += rect(x + 2, y + 2, w - 4, 46, col, sw=0) + line(x, y + 48, x + w, y + 48, sw=1.6)
    o += picto(x + w * 0.5, y + 110)
    o += rect(x + w - 120, y + 70, 92, 60, "#2e2e36", sw=1.6, rx=2) + rect(x + w - 116, y + 74, 84, 52, "#cfe3e1", sw=0)
    o += path(f"M{x+w-110},{y+118} l18,-16 l14,8 l22,-24 l20,10", stroke=col, sw=2)
    return o


def logo_tri(x, y):
    return poly([(x - 34, y + 24), (x + 34, y + 24), (x, y - 30)], "#7d4a8a", sw=2) + circle(x, y + 6, 10, "#f4f1ea", sw=1.6)


def logo_circ(x, y):
    return circle(x, y, 30, "#2f6b6b", sw=2) + circle(x + 12, y - 8, 12, "#e9c46a", sw=1.6)


def kiosk(r, X, Z, w, col, picto_s):
    """Comptoir de stand : face avant à la couleur de l'exposant, petit pictogramme."""
    o = r.box(X, Z, w, 50, 92, col)
    x, y = r.p(X, Z, 92)
    return o + picto_s(x + w / 2, y + 46)


def seat(r, X, Z, Y, col="#9a3b3b"):
    """Fauteuil d'amphithéâtre vu de côté (le public regarde vers la droite) : assise + dossier."""
    return (r.box(X - 26, Z - 20, 34, 40, 6, shade(col, 0.8), Y=Y + 44) + r.box(X - 8, Z - 6, 6, 12, 44, "#4a4a52", Y=Y)
            + r.box(X - 34, Z - 22, 9, 44, 62, col, Y=Y + 40))


def badge_tray(x, y, n=9, seed=0):
    rr = random.Random(seed)
    o = rect(x, y - 12, 110, 12, "#d9d4ca", sw=1.4)
    for k in range(n):
        bx = x + 5 + k * 11.5 + rr.uniform(-1, 1)
        o += rect(bx, y - 22 + rr.uniform(-2, 2), 9, 13, "#fbf6ec", sw=0.9) + rect(bx, y - 22, 9, 4, rr.choice([HCP, "#3d5a80", EXHIB]), sw=0)
    return o


def croissants(x, y):
    o = ellipse(x, y, 34, 7, "#e6e2da", sw=1.4)
    for k in range(3):
        cx = x - 18 + k * 17
        o += path(f"M{cx-8},{y-2} q8,-12 16,0 q-8,-4 -16,0 Z", "#e0a458", sw=1.1)
    return o


def camera(x, y):
    return (line(x, y, x - 14, y + 70, sw=2) + line(x, y, x + 14, y + 70, sw=2) + line(x, y, x, y + 72, sw=2)
            + rect(x - 16, y - 22, 34, 22, "#2e2e36", sw=1.6, rx=3) + rect(x + 18, y - 17, 10, 12, "#4a4a52", sw=1.2)
            + circle(x - 4, y - 11, 5, "#9cc5c9", sw=1))


def gondola(x, y, w=110):
    """Nacelle de laveur de vitres accrochée au toit par deux câbles."""
    return (line(x + 8, y - 70, x + 8, ROOF_Y - 30, stroke="#5c6b73", sw=1.6) + line(x + w - 8, y - 70, x + w - 8, ROOF_Y - 30, stroke="#5c6b73", sw=1.6)
            + rect(x, y - 70, w, 6, "#8a8a8a", sw=1.4) + rect(x, y - 30, w, 30, "#e9c46a", sw=1.8)
            + line(x, y - 64, x, y - 30, sw=1.6) + line(x + w, y - 64, x + w, y - 30, sw=1.6))


def put_y(r, person, X, Z, Y, facing=1, extra=None, key=None):
    """Comme put(), mais personnage posé à la hauteur Y (gradin, scène, estrade)."""
    x, y = r.p(X, Z, Y)
    svg = person.render(x, y, facing, S)
    if extra:
        svg += extra(person.screen_hands, x, y)
    r.add(key if key is not None else Z, svg)
    return x, y, person


# ------------------------------------------------------------------------------------------
# Ciel, extérieur ouest (entre le bâtiment administratif et le congrès)
# ------------------------------------------------------------------------------------------
art.append(rect(B.x0, 0, BW, BH, "#d6e6e0", sw=0))
for cx, cy, s_ in ((5420, 70, 1.0), (5330, 330, 0.7), (7740, 560, 0.5)):
    art.append(cloud(cx, cy, s_))
art.append(birds(((5800, 120), (5826, 108), (5850, 122), (7260, 60), (7284, 72))))

# ------------------------------------------------------------------------------------------
# Toit : verrière au-dessus de l'amphithéâtre, enseigne pictogramme, laveur de vitres
# ------------------------------------------------------------------------------------------
roof = Room(OX, ROOF_Y, XC1)
art += roof_structure(roof, XC0 - 45, XC1 + 45)
# sheds vitrés au-dessus de l'amphithéâtre
for k in range(6):
    X = XC0 + 520 + k * 130
    a, b, c = roof.p(X, 130), roof.p(X + 100, 130), roof.p(X + 100, 130, 46)
    a2, c2 = roof.p(X, 300), roof.p(X + 100, 300, 46)
    b2 = roof.p(X + 100, 300)
    roof.add(300 - k, poly([b, b2, c2, c], "#9fb7b8", sw=1.6) + poly([a, c, c2, a2], "#cfe3e1", sw=1.6) + poly([a, b, c], "#d8cbb4", sw=1.6)
             + line((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a2[0] + c2[0]) / 2, (a2[1] + c2[1]) / 2, stroke="#9fb7b8", sw=1.2))
# enseigne : grand pictogramme du congrès, posé à l'avant du toit
x, y = roof.p(XC0 + 1480, 50)
roof.add(50, line(x - 50, y, x - 50, y - 90, sw=3) + line(x + 50, y, x + 50, y - 90, sw=3)
         + rect(x - 80, y - 170, 160, 86, "#f4f1ea", sw=2.2, rx=6) + molecule(x, y - 126, 2.0))
# locaux techniques
roof.add(330, roof.box(XC0 + 1720, 280, 160, 90, 80, "#c7c3b8") + "".join(
    line(*roof.p(XC0 + 1730 + i * 16, 280, 10), *roof.p(XC0 + 1730 + i * 16, 280, 70), stroke="#8e8a80", sw=1.3) for i in range(9)))
for X, Z, fc in ((XC0 + 160, 400, 1), (XC0 + 1900, 400, -1)):
    x, y = roof.p(X, Z, 26)
    roof.add(Z - 1, pigeon(x, y, fc))
# technicien de maintenance sur le toit
put(roof, rand_person(600, arms="hold_doc", expr="neutral", vest=True, hat="cap", badge=None), XC0 + 1900, 70, -1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26, "#5c6b73", sw=1.2, rx=2))
art.append(roof.render_items())

# ==========================================================================================
# AMPHITHÉÂTRE (étage haut)
# ==========================================================================================
A, g = storey(N2_Y, "#ddd3c6", "#7d4b52", "carpet", X0=XC0, X1=XC1)
art += g
top = N2_Y - 540
# écran de projection au-dessus de la scène
x, y = A.p(XC1 - 520, 400, 110)
art.append(rect(x, y - 175, 400, 175, "#2e2e36", sw=2, rx=2) + rect(x + 8, y - 167, 384, 159, "#f7f5ee", sw=0)
           + rect(x + 8, y - 167, 384, 24, "#3d5a80", sw=0) + molecule(x + 70, y - 90, 1.6)
           + "".join(rect(x + 170 + k * 40, y - 30 - hh, 26, hh, c, sw=1)
                     for k, (hh, c) in enumerate(((50, "#588b8b"), (80, "#e0a458"), (64, "#c8553d"), (100, "#3d5a80"))))
           + line(x + 160, y - 30, x + 340, y - 30, sw=1.4))
art.append(line(x + 200, top, x + 200, y - 175, stroke="#5c6b73", sw=1.6))
# appliques et rampes de lumière
for X in (XC0 + 300, XC0 + 800, XC0 + 1300):
    x, y = A.p(X, 400, 230)
    art.append(path(f"M{x-14},{y} L{x+14},{y} L{x+8},{y+18} L{x-8},{y+18} Z", "#e9c46a", sw=1.4))
for X in (XC0 + 500, XC0 + 1100):
    x, y = A.p(X, 220, 300)
    art.append(line(x, top, x, y + 20, sw=1.6) + rect(x - 30, y + 20, 60, 10, "#4a4a52", sw=1.4))

# gradins : le public regarde vers la scène, à droite ; le plus haut gradin est au fond à gauche
TW, NT = 250, 5
tiers = []
for i in range(NT):
    X = XC0 + 130 + i * TW
    H = (NT - 1 - i) * 30
    tiers.append((X, H))
    if H:
        A.add(400 + i * 0.01, A.box(X, 20, TW, 360, H, "#8a5560"))
# palier d'entrée (en haut des gradins) et porte
H0 = tiers[0][1]
A.add(399, A.box(XC0, 20, 130, 360, H0, "#8a5560"))
art.append(poly([A.p(XC0, 150, H0), A.p(XC0, 250, H0), A.p(XC0, 250, H0 + 210), A.p(XC0, 150, H0 + 210)], "#5a4632", sw=2))
for i, (X, H) in enumerate(tiers):
    x, y = A.p(X + TW, 20, H)
    A.add(20, line(x, y, x + DX * 360, y - DY * 360, stroke="#e9c46a", sw=1.4) if H else "")   # nez de marche éclairé

# le public
audience = [
    (0, 90, dict(arms="crossed", expr="neutral", hair="receding", age=1)),
    (0, 300, dict(arms="type", expr="neutral", glasses=True)),
    (1, 90, dict(arms="write", expr="neutral", hair="bun")),
    (1, 200, dict(arms="chin", expr="thinking", beard=True)),
    (1, 300, None),
    (2, 90, dict(arms="write", expr="smile", hair="hijab")),
    (2, 200, dict(arms="wave", expr="talk", hair="afro")),          # une question
    (2, 300, dict(arms="type", expr="neutral")),
    (3, 90, dict(arms="down", expr="smile", hair="long")),
    (3, 200, None),
    (3, 300, dict(arms="write", expr="neutral", hair="bob", glasses=True)),
    (4, 90, dict(arms="crossed", expr="smile", hair="short")),
    (4, 200, dict(arms="write", expr="neutral", hair="ponytail")),
    (4, 300, dict(arms="chin", expr="neutral", hair="slick", glasses=True, age=1)),
]
for k, (t, Z, kw) in enumerate(audience):
    X, H = tiers[t]
    Xs = X + 130
    A.add(Z + 0.5, seat(A, Xs, Z, H))
    if kw is None:
        continue
    lap = kw["arms"] in ("type", "write")
    put_y(A, rand_person(610 + k, sit=True, badge=random.Random(k).choice([HCP, HCP, "#3d5a80"]), **kw), Xs, Z, H, 1,
          extra=(lambda hds, x, y: rect(hds["R"][0] - 14, hds["R"][1] - 4, 22, 4, "#3a3a42", sw=1)) if lap else None)

# la scène
SX = XC1 - 560
A.add(380, A.box(SX, 20, 540, 360, 34, "#a77b52"))
# modérateur assis à une petite table
A.add(270, A.box(SX + 40, 230, 120, 50, 6, "#e8d5b0", Y=66 + 34) + A.box(SX + 46, 236, 6, 6, 66, "#6b5b4a", Y=34)
      + A.box(SX + 150, 236, 6, 6, 66, "#6b5b4a", Y=34))
x, y = A.p(SX + 70, 255, 100 + 34)
A.add(255, coffee_cup(x + 50, y + 2) + doc(x + 4, y - 10, 18, 12, lines=2))
put_y(A, rand_person(630, sit=True, arms="write", expr="smile", jacket="#4a4a52", badge=HCP, hair="bob"), SX + 100, 300, 34, -1, key=300)
A.add(299, office_chair(*A.p(SX + 100, 300, 34)))
# LEURRE : un professionnel de santé présente ses travaux
x, y = A.p(SX + 300, 140, 34)
A.add(139, A.box(SX + 270, 120, 64, 40, 110, "#5a4632", Y=34) + circle(x + 16, y - 60, 13, "#2f6b6b", sw=1.6) + circle(x + 21, y - 64, 5, "#e9c46a", sw=1))
p_speaker = rand_person(631, arms="explain", expr="talk", stetho=True, badge=HCP, hair="short", hair_color=HAIR["gris"], age=1,
                        jacket="#2f4858", tie="#e0a458")
put_y(A, p_speaker, SX + 300, 175, 34, -1, key=175)
x, y = A.p(SX + 300, 120, 144)
A.add(119, line(x + 10, y - 6, x - 6, y - 26, sw=1.6) + circle(x - 7, y - 28, 3, "#2e2e36", sw=1))
zone("l-conference", "leurre", "Un professionnel de santé présente ses travaux", *A.p(SX + 220, 170, 380), *A.p(SX + 380, 110))
# photographe au pied de la scène
put(A, rand_person(632, arms="phone", expr="neutral", badge="#3d5a80", outfit="sweater"), SX - 60, 70, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 10, hds["R"][1] - 12, 20, 14, "#2e2e36", sw=1.4, rx=2) + circle(hds["R"][0] + 4, hds["R"][1] - 5, 4, "#9cc5c9", sw=1))
# caméra au fond du plus haut gradin
x, y = A.p(tiers[0][0] + 40, 360, tiers[0][1])
A.add(361, camera(x, y - 72))
# HUMOUR : le retardataire entre sur la pointe des pieds, café à la main
p_late = rand_person(633, walk=1, arms="carry", expr="nervous", lean=8, badge=HCP, hair="spiky")
put_y(A, p_late, XC0 + 70, 200, H0, 1, extra=lambda hds, x, y: coffee_cup(hds["R"][0], hds["R"][1] + 2))
zone("h-retardataire", "humour", "Un retardataire entre sur la pointe des pieds", *A.p(XC0 + 10, 200, H0 + 220), *A.p(XC0 + 150, 190, H0))
art.append(A.render_items())

# ==========================================================================================
# HALL D'EXPOSITION (étage bas) : accueil, stands, session de posters
# ==========================================================================================
H, g = storey(N1_Y, "#e6e1d6", "#c9c3b6", "concrete", X0=XC0, X1=XC1)
art += g
top = N1_Y - 540
for X in (XC0 + 450, XC0 + 1150, XC0 + 1800):
    x, y = H.p(X, 220, 300)
    art.append(lamp(x, top, y + 40, col="#588b8b"))
# grandes baies sur le mur du fond, au-dessus des stands
for X in (XC0 + 60, XC0 + 1560):
    x, y = H.p(X, 400, 160)
    art.append(window(x, y - 120, 300, 120, seed=X))

# -- accueil des congressistes --------------------------------------------------------------
RX = XC0 + 40
H.add(300, H.box(RX, 250, 300, 50, 95, "#3d5a80"))
x, y = H.p(RX, 250, 95)
H.add(249.5, badge_tray(x + 20, y - 0, 9, 3) + badge_tray(x + 160, y - 0, 8, 4) + molecule(x + 150, y + 50, 0.9, "#f4f1ea"))
put(H, rand_person(640, arms="offer", expr="smile", badge="#3d5a80", hair="ponytail", outfit="sweater"), RX + 110, 320, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 5, hds["R"][1] - 8, 9, 13, "#fbf6ec", sw=0.9) + rect(hds["R"][0] - 5, hds["R"][1] - 8, 9, 4, HCP, sw=0))
put(H, rand_person(641, arms="offer_low", expr="smile", badge=None, stetho=True, hair="hijab"), RX + 120, 170, -1)
put(H, rand_person(642, arms="phone", expr="talk", badge=None, jacket="#6b4e71"), RX + 40, 120, 1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
# PERSONNAGE RÉCURRENT : fouille les badges de l'accueil, à la recherche du sien
p_rec = Person(24, hair="afro", hair_color=HAIR["roux"], skin=SKIN[1], top="#d9a032", bottom="#2f6b6b", scarf="#e2552b", hat="beret",
               arms={"L": [(10, -92), (28, -102)], "R": [(26, -94), (44, -106)]}, expr="worried", lean=10)
put(H, p_rec, RX + 250, 200, 1)
zone("r-recurrent-3", "recurrent", "Le personnage récurrent cherche son badge parmi ceux de l'accueil", *H.p(RX + 200, 200, 200), *H.p(RX + 330, 190))

# -- stand A : leurre, documentation scientifique ------------------------------------------
SAX = XC0 + 400
H.add(395, stand_backdrop(H, SAX, 380, 360, "#7d4a8a", logo_tri))
H.add(170, kiosk(H, SAX + 40, 150, 150, "#7d4a8a", lambda x, y: poly([(x - 12, y + 9), (x + 12, y + 9), (x, y - 11)], "#f4f1ea", sw=1.2)))
x, y = H.p(SAX + 40, 150, 92)
H.add(169, brochure(x + 30, y - 22, "#7d4a8a", -8) + brochure(x + 60, y - 22, "#7d4a8a", 4) + brochure(x + 88, y - 22, "#3d5a80", -3))
put(H, rand_person(650, arms="give2", expr="smile", badge=EXHIB, jacket="#4a4a52", hair="short"), SAX + 260, 210, -1,
    extra=lambda hds, x, y: brochure(hds["L"][0] - 6, hds["L"][1] - 16, "#7d4a8a"))
put(H, rand_person(651, arms="offer", expr="neutral", badge=HCP, stetho=True, hair="bun", glasses=True), SAX + 175, 120, 1)
put(H, rand_person(652, arms="hold_doc", expr="neutral", badge=HCP), SAX + 40, 70, 1,
    extra=lambda hds, x, y: brochure(hds["R"][0] - 8, hds["R"][1] - 20, "#7d4a8a"))
zone("l-documentation", "leurre", "Un délégué remet une documentation scientifique", *H.p(SAX + 120, 120, 220), *H.p(SAX + 320, 110))

# -- stand B : celui de la situation 04 ----------------------------------------------------
SBX = XC0 + 830
H.add(394, stand_backdrop(H, SBX, 380, 360, "#2f6b6b", logo_circ))
H.add(170, kiosk(H, SBX + 60, 150, 150, "#2f6b6b", lambda x, y: circle(x, y, 10, "#e9c46a", sw=1.2)))
x, y = H.p(SBX + 60, 150, 92)
H.add(169, brochure(x + 30, y - 22, "#2f6b6b", 6) + brochure(x + 64, y - 22, "#2f6b6b", -4) + plant(x + 120, y - 2, 0.45, seed=7))
put(H, rand_person(655, arms="explain", expr="talk", badge=EXHIB, jacket="#2f6b6b", hair="long"), SBX + 140, 220, 1)
put(H, rand_person(656, arms="crossed", expr="smile", badge=HCP, hair="receding", age=1), SBX + 250, 110, -1)
# cloison latérale du stand : la situation se joue juste derrière, en marge
H.add(300.5, H.box(SBX + 360, 210, 14, 180, 230, "#f4f1ea", side="#e2ddd2"))

# SITUATION 04 — l'invitation inappropriée ------------------------------------------------
p_del = corrupter("delegue", arms={"L": [(-12, -84), (-6, -64)], "R": [(22, -92), (34, -98)]}, expr="sly", lean=4)
put(H, p_del, SBX + 420, 290, 1, extra=lambda hds, x, y: ticket(hds["R"][0] - 6, hds["R"][1] - 20, "stade", -10)
    + ticket(hds["R"][0] - 2, hds["R"][1] - 14, "opera", 8))
put(H, rand_person(660, arms="offer_low", expr="o", stetho=True, badge=HCP, hair="short", hair_color=HAIR["noir"], skin=SKIN[4],
                   jacket="#5c6b73", glasses=True), SBX + 530, 300, -1)
zone("s04", "risque", "L'invitation inappropriée", *H.p(SBX + 370, 300, 230), *H.p(SBX + 600, 280))

# -- pause café ------------------------------------------------------------------------------
CX_ = XC0 + 1300
H.add(160, table(H, CX_, 140, 200, 60, h=80, col="#f4f1ea"))
x, y = H.p(CX_, 140, 80)
H.add(139.5, "".join(coffee_cup(x + 16 + k * 22, y - 8) for k in range(4)) + croissants(x + 150, y - 10)
      + rect(x + 120, y - 46, 18, 36, "#8a8a8a", sw=1.4, rx=3))
put(H, rand_person(665, arms="carry", expr="laugh", badge=HCP), CX_ + 60, 90, 1,
    extra=lambda hds, x, y: coffee_cup(hds["R"][0], hds["R"][1] + 2))
put(H, rand_person(666, arms="explain2", expr="talk", badge="#3d5a80", hair="bob"), CX_ + 160, 80, -1)
put(H, rand_person(667, wheelchair=True, sit=True, arms="offer", expr="smile", badge=HCP), CX_ + 240, 180, -1)

# -- session de posters ------------------------------------------------------------------------
PX = XC0 + 1560
H.add(330, poster_board(H, PX, 320, (0, 1), ("#3d5a80", "#c8553d")))
H.add(331, poster_board(H, PX + 250, 330, (2, 0), ("#588b8b", "#7d4a8a")))
put(H, rand_person(670, arms="point", expr="talk", badge=HCP, hair="short", outfit="labcoat"), PX + 60, 260, 1)
put(H, rand_person(671, arms="crossed", expr="neutral", badge=HCP, hair="long"), PX + 150, 200, -1)
# HUMOUR : le chercheur cherche ses lunettes… posées sur sa tête
p_glass = rand_person(672, arms="chin", expr="thinking", glasses=False, glasses_up=True, badge=HCP, lean=14, hair="receding", age=1)
put(H, p_glass, PX + 330, 250, 1)
zone("h-lunettes", "humour", "Un chercheur cherche ses lunettes… posées sur sa tête", *H.p(PX + 280, 250, 210), *H.p(PX + 400, 240))
put(H, rand_person(673, arms="write", expr="neutral", badge=HCP, hair="hijab"), PX + 420, 170, -1,
    extra=lambda hds, x, y: doc(hds["R"][0] - 10, hds["R"][1] - 10, 18, 14, lines=2))

# passants
put(H, rand_person(675, walk=1, arms="carry", expr="neutral", badge=HCP), XC0 + 1150, 40, 1,
    extra=lambda hds, x, y: line(hds["R"][0] - 30, hds["R"][1] - 4, hds["R"][0] + 26, hds["R"][1] + 6, stroke="#e0a458", sw=7)
    + line(hds["R"][0] - 30, hds["R"][1] - 4, hds["R"][0] + 26, hds["R"][1] + 6, stroke=INK, sw=1, extra='opacity="0.6"'))
put(H, rand_person(676, walk=1, arms="phone", expr="talk", badge=EXHIB), XC0 + 760, 30, -1,
    extra=lambda hds, x, y: rect(hds["R"][0] - 3, hds["R"][1] - 8, 6, 11, "#3a3a42", sw=1))
put(H, rand_person(677, arms="hold_doc", walk=1, expr="smile", badge=HCP, stetho=True), XC1 - 120, 60, -1,
    extra=lambda hds, x, y: brochure(hds["R"][0] - 8, hds["R"][1] - 20, "#2f6b6b"))
x, y = H.p(XC1 - 60, 360)
H.add(360, plant(x, y, 1.3, pot="#3d5a80", seed=33))
art.append(H.render_items())

# ------------------------------------------------------------------------------------------
# Structure : dalles, pignons, façade est, arbre de raccord avec le bloc 02
# ------------------------------------------------------------------------------------------
# passerelle vitrée vers le bâtiment administratif (objet de raccord avec le bloc 02), un congressiste la traverse
fb_back, fb_front = footbridge()
art.append(fb_back)
art.append(rand_person(690, walk=1, arms="carry", expr="smile", badge=HCP, hair="ponytail").render(5390, N2_Y - DY * 90, 1, S))
art.append(fb_front)
art += slabs(GW, GB)
art.append(wall_section(GW, ROOF_Y - 40, BH + 20, 45))
art.append(poly([(GB, ROOF_Y - 40), (GB + 100, ROOF_Y - 280), (GB + 100, BH + 400), (GB, BH + 400)], "#d9d2c2", sw=2.2))
for oy in (N2_Y, N1_Y):
    for z0, z1 in ((40, 180), (220, 360)):
        pts_ = [(GB + DX * z0, oy - DY * z0 - 120), (GB + DX * z1, oy - DY * z1 - 120),
                (GB + DX * z1, oy - DY * z1 - 400), (GB + DX * z0, oy - DY * z0 - 400)]
        art.append(poly(pts_, "#bcd6d9", sw=2))
    art.append(line(GB, oy + 18, GB + 100, oy + 18 - 240, stroke="#b8a586", sw=3))
art.append(wall_section(GA, ROOF_Y - 40, BH + 20, 45))
# HUMOUR discret : le laveur de vitres de la façade
p_wash = rand_person(680, arms="wave", expr="smile", badge=None, vest=True, hat="cap")
xg, yg = GB + DX * 200 - 55, N2_Y - DY * 200 - 160
art.append(gondola(xg, yg))
art.append(p_wash.render(xg + 55, yg - 6, -1, S * 0.9) + line(p_wash.screen_hands["R"][0], p_wash.screen_hands["R"][1],
                                                              p_wash.screen_hands["R"][0] - 4, p_wash.screen_hands["R"][1] - 22, sw=2.4))
art.append(rect(xg - 2, yg - 30, 114, 30, "#e9c46a", sw=1.8))
art.append(crown_tree(5260, 3000, 1180, 230, 8))   # objet de raccord avec le bloc 02

B.write()
