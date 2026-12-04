"""Kit graphique commun à tous les blocs de l'illustration « The Integrity Hunt ».

Conventions (identiques pour tous les blocs, condition pour pouvoir les fusionner) :
- Projection oblique « maison de poupée » : profondeur Z -> décalage écran (DX, -DY) par unité.
- Personnages : origine aux pieds, hauteur ~150 unités à l'échelle 1, dessinés tournés vers la droite
  puis retournés par miroir si facing = -1.
- Encre : contour INK, aplats de couleur, ombres douces, filtre de tremblé + grain papier appliqués
  au niveau du bloc.
"""
import math
import os
import re
import random

INK = "#2a211c"
DX, DY = 0.25, 0.6          # projection oblique : 1 unité de profondeur = +0.25 x, -0.6 y

SKIN = ["#f6d5bd", "#eebf98", "#dca77d", "#c48c5f", "#a56c45", "#7c4b2c", "#5b3622"]
HAIR = {"noir": "#2b1d14", "brun": "#4d311f", "chatain": "#7b4a2a", "blond": "#c99a45",
        "roux": "#a8471f", "gris": "#9b958c", "blanc": "#e6dfd2", "auburn": "#6e2c1c"}
CLOTH = ["#3d5a80", "#c8553d", "#e0a458", "#588b8b", "#8e5572", "#4f6d3a", "#d17a22",
         "#6b4e71", "#2f4858", "#e9c46a", "#b56576", "#7d8f69", "#9cb8b0", "#f1e3c8",
         "#5c6b73", "#a44a3f", "#d9b48f", "#355c4b"]


def f(v):
    return f"{v:.1f}"


def pts(p):
    return " ".join(f"{f(x)},{f(y)}" for x, y in p)


def poly(p, fill, stroke=INK, sw=2.0, extra=""):
    return f'<polygon points="{pts(p)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'


def path(d, fill="none", stroke=INK, sw=2.0, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def circle(x, y, r, fill, stroke=INK, sw=1.8, extra=""):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def ellipse(x, y, rx, ry, fill, stroke=INK, sw=1.8, extra=""):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def rect(x, y, w, h, fill, stroke=INK, sw=1.8, rx=0, extra=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def line(x1, y1, x2, y2, stroke=INK, sw=1.6, extra=""):
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'


def limb(p, w, color, ink=INK):
    """Membre encré : trait d'encre épais puis trait de couleur par-dessus."""
    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in p)
    return (f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{w + 3.4}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def shade(c, k):
    """Assombrit (k<1) ou éclaircit (k>1) une couleur hexadécimale."""
    c = c.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if k <= 1:
        r, g, b = (int(v * k) for v in (r, g, b))
    else:
        t = k - 1
        r, g, b = (int(v + (255 - v) * t) for v in (r, g, b))
    return f"#{max(0,min(255,r)):02x}{max(0,min(255,g)):02x}{max(0,min(255,b)):02x}"


# --------------------------------------------------------------------------------------------
# Personnages
# --------------------------------------------------------------------------------------------
ARMS = {  # (coude, main) en coordonnées locales, personnage tourné vers la droite
    "down":    {"L": [(-17, -84), (-18, -63)], "R": [(17, -84), (18, -63)]},
    "offer":   {"L": [(-17, -84), (-18, -63)], "R": [(22, -86), (38, -84)]},
    "offer_low": {"L": [(-17, -84), (-18, -63)], "R": [(20, -80), (32, -68)]},
    "give2":   {"L": [(-4, -84), (24, -88)], "R": [(24, -86), (36, -88)]},
    "point":   {"L": [(-17, -84), (-18, -63)], "R": [(26, -100), (44, -110)]},
    "wave":    {"L": [(-17, -84), (-18, -63)], "R": [(26, -118), (28, -142)]},
    "hips":    {"L": [(-28, -88), (-15, -70)], "R": [(28, -88), (15, -70)]},
    "phone":   {"L": [(-17, -84), (-18, -63)], "R": [(20, -90), (14, -124)]},
    "shush":   {"L": [(-17, -84), (-18, -63)], "R": [(20, -94), (13, -121)]},
    "carry":   {"L": [(-2, -84), (22, -92)], "R": [(24, -86), (34, -92)]},
    "chin":    {"L": [(-4, -86), (12, -90)], "R": [(20, -88), (12, -116)]},
    "crossed": {"L": [(-12, -90), (12, -91)], "R": [(12, -88), (-10, -92)]},
    # un seul bras levé : deux bras en l'air donnaient l'impression d'un braquage
    "reach":   {"L": [(-17, -84), (-18, -63)], "R": [(22, -128), (26, -154)]},
    "shrug":   {"L": [(-22, -82), (-36, -76)], "R": [(22, -82), (36, -76)]},   # mains ouvertes à la taille
    "type":    {"L": [(-6, -80), (22, -86)], "R": [(22, -82), (36, -88)]},
    "write":   {"L": [(-4, -82), (20, -84)], "R": [(24, -86), (36, -82)]},
    "stamp":   {"L": [(-4, -82), (22, -84)], "R": [(26, -104), (34, -112)]},
    "cheer":   {"L": [(-17, -84), (-18, -63)], "R": [(24, -118), (28, -142)]},   # un poing levé
    "hold_doc": {"L": [(-17, -84), (-18, -63)], "R": [(22, -92), (30, -104)]},
    "present": {"L": [(-6, -88), (20, -98)], "R": [(24, -92), (40, -96)]},
    "thumbsup": {"L": [(-17, -84), (-18, -63)], "R": [(26, -86), (40, -90)]},
    "explain": {"L": [(-17, -84), (-18, -63)], "R": [(24, -86), (38, -96)]},
    "explain2": {"L": [(-6, -84), (16, -92)], "R": [(26, -88), (40, -98)]},
    "handshake": {"L": [(-17, -84), (-18, -63)], "R": [(22, -82), (36, -80)]},
    "facepalm": {"L": [(-17, -84), (-18, -63)], "R": [(22, -100), (12, -128)]},
    "pocket": {"L": [(-22, -84), (-15, -66)], "R": [(22, -84), (15, -66)]},
}

# Forme des mains déduite du geste (L, R). Formes : relaxed, fist, open, point, shush, thumbsup, hold, pen, palmup, shake, hidden
HAND_MAP = {
    "down": ("relaxed", "relaxed"), "offer": ("relaxed", "hold"), "offer_low": ("relaxed", "hold"), "give2": ("hold", "hold"),
    "point": ("relaxed", "point"), "wave": ("relaxed", "open"), "hips": ("fist", "fist"), "phone": ("relaxed", "hold"),
    "shush": ("relaxed", "shush"), "carry": ("hold", "hold"), "chin": ("relaxed", "fist"), "crossed": ("hidden", "fist"),
    "reach": ("relaxed", "open"), "shrug": ("palmup", "palmup"), "type": ("relaxed", "relaxed"), "write": ("relaxed", "pen"),
    "stamp": ("relaxed", "hold"), "cheer": ("relaxed", "fist"), "hold_doc": ("relaxed", "hold"), "present": ("hold", "hold"),
    "thumbsup": ("relaxed", "thumbsup"), "explain": ("relaxed", "palmup"), "explain2": ("open", "palmup"),
    "handshake": ("relaxed", "shake"), "facepalm": ("relaxed", "open"), "pocket": ("hidden", "hidden"),
}


def _finger(a, b, w, skin):
    d = f"M{f(a[0])},{f(a[1])} L{f(b[0])},{f(b[1])}"
    return (f'<path d="{d}" stroke="{INK}" stroke-width="{w + 2.2}" stroke-linecap="round" fill="none"/>'
            f'<path d="{d}" stroke="{skin}" stroke-width="{w}" stroke-linecap="round" fill="none"/>')


def hand_svg(kind, skin, ang):
    """Main dessinée dans le repère de l'avant-bras (x = direction du poignet vers les doigts)."""
    up = rot((0, -1), -ang)          # « haut » du monde exprimé dans le repère de la main
    o = ""
    if kind == "hidden":
        return ""
    if kind in ("open", "palmup", "shake"):
        spread = 2.4 if kind == "open" else 0.7
        extra = 1.6 if kind == "open" else 0.6
        for i, (dy, ln) in enumerate(((-2.7, 5.4), (-0.9, 6.6), (0.9, 6.2), (2.7, 4.9))):
            o += _finger((5.5, dy * 0.9), (5.5 + ln + extra, dy * spread), 2.0, skin)
        o += ellipse(3.2, 0, 4.4, 4.1, skin, sw=1.3)
        o += _finger((2, -2.8), (5.2 + extra, -7.2 - extra), 2.2, skin)
        return o
    if kind in ("fist", "point", "shush", "thumbsup"):
        o += ellipse(3.6, 0, 4.7, 4.4, skin, sw=1.3)
        o += path("M7.6,-2.8 q1.4,1 0,2 M7.9,-0.6 q1.4,1 0,2 M7.6,1.6 q1.3,0.9 0,1.8", sw=0.8)
        if kind == "point":
            o += _finger((6, -2.4), (13.5, -2.6), 2.0, skin)
        elif kind == "shush":
            o += _finger((4 + up[0] * 2, up[1] * 2), (4 + up[0] * 10, up[1] * 10), 2.0, skin)
        elif kind == "thumbsup":
            o += _finger((3 + up[0] * 2, up[1] * 2), (3 + up[0] * 8, up[1] * 8), 3.0, skin)
        else:
            o += path("M1.5,-3.4 q3,-1 5,0.6", skin, sw=1)
        return o
    # relaxed, hold, pen
    o += ellipse(2.8, 0, 4.8, 4.2, skin, sw=1.3)
    if kind in ("hold", "pen"):
        for dy in (-1.8, 0.2, 2.2):
            o += path(f"M6.2,{dy-1} q2.6,0.9 0,2", skin, sw=0.9)
        o += _finger((1.5, -3.2), (6, -4.8), 2.0, skin)
        if kind == "pen":
            o += line(4, 3, 12, -8, stroke="#2f4858", sw=1.8) + line(11.2, -7, 12.6, -9, stroke="#e9c46a", sw=1.8)
    else:
        o += path("M6.6,-1.6 L8.6,-1.4 M6.8,0.6 L8.8,0.8", sw=0.8)
        o += ellipse(1.2, -3.3, 2.5, 1.6, skin, sw=1.1)
    return o


# Morphologies. sh : demi-largeur des épaules (contour), sj : articulation de l'épaule, wa : taille,
# hi : hanches, belly : ventre, T : longueur du buste, th/sn : cuisse/tibia, au/af : bras/avant-bras,
# aw/lw : épaisseur des bras/jambes, hs : échelle de la tête.
BODY = {
    "average": dict(sh=17, sj=13, wa=14.5, hi=15, belly=0, T=50, th=28, sn=27, au=22, af=21, aw=8.5, lw=11.5, hs=1.0),
    "slim":    dict(sh=15, sj=11.5, wa=12, hi=12.5, belly=0, T=50, th=29, sn=28, au=22, af=21, aw=7.4, lw=10, hs=0.97),
    "lanky":   dict(sh=15.5, sj=12, wa=12, hi=12.5, belly=0, T=55, th=32, sn=31, au=24, af=23, aw=7.4, lw=10, hs=0.95),
    "broad":   dict(sh=21, sj=16, wa=16, hi=15.5, belly=0, T=52, th=28, sn=27, au=23, af=22, aw=10.2, lw=13, hs=0.98),
    "round":   dict(sh=18, sj=14, wa=20, hi=18.5, belly=7, T=50, th=26, sn=25, au=21, af=20, aw=9.6, lw=13, hs=1.02),
    "stocky":  dict(sh=19.5, sj=15, wa=18, hi=17, belly=3, T=46, th=25, sn=24, au=20, af=19, aw=10, lw=13.5, hs=1.04),
    "pear":    dict(sh=14.5, sj=11.5, wa=13, hi=19, belly=1, T=47, th=27, sn=26, au=21, af=20, aw=8, lw=12.5, hs=1.0),
    "petite":  dict(sh=14, sj=11, wa=12, hi=13.5, belly=0, T=44, th=25, sn=24, au=19, af=18, aw=7.4, lw=10, hs=1.03),
}
HEAD_K = 1.15   # tête un peu plus grosse que nature : visages lisibles à l'échelle de la scène
HEADS = {"oval": (1.0, 1.0), "round": (1.1, 0.94), "long": (0.92, 1.1), "wide": (1.13, 1.0), "narrow": (0.9, 1.0)}
OUTFITS = ("shirt", "sweater", "tshirt", "labcoat", "dress", "coat", "cardigan")


def _quad(a, e, b, n=16):
    """Courbe passant par a, e (au milieu) et b."""
    cx, cy = 2 * e[0] - (a[0] + b[0]) / 2, 2 * e[1] - (a[1] + b[1]) / 2
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * cx + t * t * b[0],
                    (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * cy + t * t * b[1]))
    return out


def tapered(a, e, b, w0, w1, color, t0=0.0, t1=1.0, sw=1.6, hem=False):
    """Membre courbe et effilé : remplissage + contours latéraux (extrémités ouvertes, cachées par mains/pieds/torse)."""
    P = _quad(a, e, b)
    n = len(P) - 1
    left, right = [], []
    for i, (x, y) in enumerate(P):
        t = i / n
        if t < t0 - 1e-6 or t > t1 + 1e-6:
            continue
        j0, j1 = max(0, i - 1), min(n, i + 1)
        dx, dy = P[j1][0] - P[j0][0], P[j1][1] - P[j0][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * t) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    if len(left) < 2:
        return ""
    o = f'<polygon points="{pts(left + right[::-1])}" fill="{color}" stroke="none"/>'
    o += f'<polygon points="{pts(left + right[::-1])}" fill="url(#vol)" stroke="none"/>'
    o += path("M" + " L".join(f"{f(x)},{f(y)}" for x, y in left), sw=sw)
    o += path("M" + " L".join(f"{f(x)},{f(y)}" for x, y in right), sw=sw)
    if hem:
        o += line(left[-1][0], left[-1][1], right[-1][0], right[-1][1], sw=sw)
    return o


def ik(S, T, a, b, hint):
    """Cinématique inverse à deux segments : coude le plus proche de l'indice."""
    dx, dy = T[0] - S[0], T[1] - S[1]
    d = math.hypot(dx, dy) or 0.01
    d2 = min(max(d, abs(a - b) + 0.5), a + b - 0.5)
    ux, uy = dx / d, dy / d
    ca = max(-1.0, min(1.0, (a * a + d2 * d2 - b * b) / (2 * a * d2)))
    al = math.acos(ca)
    best = None
    for sg in (1, -1):
        c, s_ = math.cos(sg * al), math.sin(sg * al)
        ex, ey = S[0] + a * (ux * c - uy * s_), S[1] + a * (ux * s_ + uy * c)
        dd = (ex - hint[0]) ** 2 + (ey - hint[1]) ** 2
        if best is None or dd < best[0]:
            best = (dd, (ex, ey))
    return best[1], (S[0] + ux * d2, S[1] + uy * d2)


def rot(p, ang, c=(0, 0)):
    r = math.radians(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(r) - y * math.sin(r), c[1] + x * math.sin(r) + y * math.cos(r))


def ell_pts(cx, cy, rx, ry, ang=0, n=40):
    """Ellipse échantillonnée en polygone (éventuellement tournée de ang degrés)."""
    return [rot((cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)), ang, (cx, cy)) for i in range(n)]


def _area(P):
    return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2


def clip_poly(subj, clip):
    """Intersection d'un polygone avec un polygone convexe (Sutherland-Hodgman) : ombres et paupières sans clipPath."""
    if _area(clip) < 0:
        clip = clip[::-1]
    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        ins = lambda q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]) >= 0

        def cut(p_, q):
            x1, y1 = p_; x2, y2 = q; x3, y3 = a; x4, y4 = b
            den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4) or 1e-9
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
        inp, out = out, []
        if not inp:
            break
        prev = inp[-1]
        for e in inp:
            if ins(e):
                if not ins(prev):
                    out.append(cut(prev, e))
                out.append(e)
            elif ins(prev):
                out.append(cut(prev, e))
            prev = e
    return out


def fillpoly(P, fill, extra=""):
    return f'<polygon points="{pts(P)}" fill="{fill}" stroke="none" {extra}/>' if len(P) >= 3 else ""


def body_from_build(build, rnd_):
    if build <= 0.93:
        return rnd_.choice(["slim", "lanky", "petite"])
    if build >= 1.12:
        return rnd_.choice(["round", "stocky"])
    if build >= 1.05:
        return rnd_.choice(["broad", "stocky", "average"])
    return rnd_.choice(["average", "average", "pear", "petite", "slim", "broad"])


class Person:
    def __init__(self, seed=0, skin=None, hair="short", hair_color=None, top=None, bottom=None,
                 jacket=None, legwear="pants", shoes=None, glasses=False, beard=False, tie=None,
                 badge=None, arms="down", expr="neutral", look=1, back=False, sit=False, walk=0,
                 build=1.0, height=1.0, age=0, hat=None, scarf=None, wheelchair=False, sleep=False,
                 head_tilt=0, lean=0, nose=None, mustache=None, streak=False, pin=False, vest=False,
                 bowtie=None, shades_up=False, body=None, head=None, outfit=None, hands=None, stetho=False, glasses_up=False):
        rnd = random.Random(seed)
        self.seed = seed
        self.skin = skin or rnd.choice(SKIN)
        self.hair = hair
        self.hair_color = hair_color or rnd.choice(list(HAIR.values())[:6])
        self.top = top or rnd.choice(CLOTH)
        self.bottom = bottom or rnd.choice(["#2f3a4a", "#4a4036", "#5c6b73", "#3b3b3b", "#7a6a55", "#24405e"])
        self.jacket = jacket
        self.legwear = legwear
        self.shoes = shoes or rnd.choice(["#2a211c", "#5a3a26", "#3c3c46", "#8a5a3a"])
        self.glasses, self.beard, self.tie, self.badge = glasses, beard, tie, badge
        self.arms = ARMS[arms] if isinstance(arms, str) else arms
        self.arms_name = arms if isinstance(arms, str) else None
        self.expr, self.look, self.back, self.sit, self.walk = expr, look, back, sit, walk
        self.build, self.height, self.age, self.hat, self.scarf = build, height, age, hat, scarf
        self.wheelchair, self.sleep, self.head_tilt, self.lean = wheelchair, sleep, head_tilt, lean
        self.nose, self.mustache, self.streak, self.pin, self.vest = nose, mustache, streak, pin, vest
        self.bowtie, self.shades_up = bowtie, shades_up
        self.stetho, self.glasses_up = stetho, glasses_up   # (nouveau générateur seulement)
        self.body = body or body_from_build(build, rnd)
        self.B = BODY[self.body]
        self.headshape = head or rnd.choice(list(HEADS))
        self.outfit = outfit or ("shirt" if jacket else rnd.choice(["shirt", "shirt", "sweater", "tshirt", "cardigan"]))
        if self.outfit == "dress":
            self.legwear = "skirt"
            self.bottom = self.top
        # attitude propre au personnage (déhanché, inclinaisons)
        self.weight = rnd.choice([-1, 1])
        self.sway = rnd.uniform(1.2, 3.2)
        self.htilt = rnd.uniform(-5, 5)
        self.hands = {}
        # traits du visage propres au personnage
        if self.nose is None:
            self.nose = rnd.choice(["round", "round", "button", "long", "hook", "wide"])
        self.eye_style = rnd.choice(["dot", "dot", "oval", "lidded", "lash" if legwear == "skirt" or hair in ("long", "bun", "bob", "ponytail", "hijab") else "oval"])
        self.brow_w = rnd.uniform(1.0, 2.4)
        self.mouth_w = rnd.uniform(0.85, 1.2)
        self.freckles = self.skin in SKIN[:2] and self.hair_color in (HAIR["roux"], HAIR["blond"], HAIR["auburn"]) and rnd.random() < 0.6
        self.beard_style = None if hair == "hijab" else (rnd.choice(["full", "goatee", "stubble", "short"]) if beard is True else beard)
        self.neutral_smile = rnd.random() < 0.45
        if hands:
            self.hand_kinds = (hands.get("L", "relaxed"), hands.get("R", "relaxed"))
        elif self.arms_name in HAND_MAP:
            self.hand_kinds = HAND_MAP[self.arms_name]
        else:
            self.hand_kinds = ("relaxed", "hold")

    # -- squelette -----------------------------------------------------------------------------
    def _rig(self):
        B = self.B
        hj = B["hi"] * 0.48
        legs = {}
        if self.sit:
            hip = (-2.0, -48.0)
            for side, dx, dy in (("L", -3, -1), ("R", 3, 1)):
                Hj = (hip[0] + dx, hip[1] + dy)
                if self.back:   # vu de dos : cuisses vers le bureau (fuyantes), tibias sous la chaise
                    K = (Hj[0] + 4 + dx, Hj[1] - 4)
                    A = (K[0] + 2 + dx, -7.0)
                else:
                    K = (Hj[0] + B["th"] * 0.95, Hj[1] + 2)
                    A = (K[0] + 2, -7.0)
                legs[side] = (Hj, K, A, 0)
            tilt = 3 if not self.back else 0
        else:
            w = self.walk
            if w:
                ang = {"R": (20 * w, -3 * w), "L": (-17 * w, -36 * w)}
            else:
                free = "L" if self.weight == 1 else "R"
                ang = {free: (-4, -14), ("R" if free == "L" else "L"): (1.5, -1)}
            raw = {}
            shift = 0 if w else self.weight * 1.8
            for side, sx in (("L", -hj), ("R", hj)):
                a1, kn = ang[side]
                Hj = (shift + sx, 0.0)
                K = (Hj[0] + B["th"] * math.sin(math.radians(a1)), Hj[1] + B["th"] * math.cos(math.radians(a1)))
                a2 = a1 + kn
                A = (K[0] + B["sn"] * math.sin(math.radians(a2)), K[1] + B["sn"] * math.cos(math.radians(a2)))
                raw[side] = (Hj, K, A, a2)
            low = max(raw["L"][2][1], raw["R"][2][1])
            dy = -(low + 7)
            for side, (Hj, K, A, a2) in raw.items():
                legs[side] = ((Hj[0], Hj[1] + dy), (K[0], K[1] + dy), (A[0], A[1] + dy), a2)
            hip = (shift, dy)
            tilt = 0 if w else -self.weight * self.sway * 0.8
        lean = self.lean + tilt
        return hip, legs, lean

    def _tw(self, p):
        """Repère du buste -> repère local."""
        q = rot(p, self.lean_eff)
        return (self.hip[0] + q[0], self.hip[1] + q[1])

    # -- dessin -------------------------------------------------------------------------------
    def _legs(self):
        B, out = self.B, []
        lw = B["lw"]
        pants = self.legwear != "skirt"
        for side in ("L", "R"):
            Hj, K, A, a2 = self.legs[side]
            col = self.bottom if side == "R" else shade(self.bottom, 0.82)
            if pants:
                out.append(tapered(Hj, K, A, lw * 1.15, lw * 0.78, col))
            else:
                out.append(tapered(Hj, K, A, lw * 0.75, lw * 0.5, self.skin if side == "R" else shade(self.skin, 0.9)))
            r_ = max(0, -a2) * 0.5 if not self.sit else 0
            out.append(f'<g transform="translate({f(A[0])},{f(A[1])}) rotate({f(r_)})">'
                       + path("M-5,-2 C-6,4 -1,6 6,6 C12,6 14,3 12,0 C9,-3 2,-4 -5,-2 Z", self.shoes if side == "R" else shade(self.shoes, 0.85), sw=1.5)
                       + "</g>")
        hx, hy = self.hip
        hi, wa = B["hi"], B["wa"]
        if pants:
            out.append(path(f"M{-hi+hx},{hy-4} L{hi+hx},{hy-4} L{hi*0.95+hx},{hy+7} Q{hx},{hy+15} {-hi*0.95+hx},{hy+7} Z", self.bottom, sw=1.6))
        elif self.sit:
            K = self.legs["R"][1]
            out.append(path(f"M{hx-hi},{hy-6} L{hx+hi},{hy-6} L{K[0]+7},{K[1]-3} L{K[0]+8},{K[1]+9} L{hx-hi},{hy+10} Z", self.bottom, sw=1.6))
        else:
            ln = B["th"] * 0.95
            fl = 7 + 6 * self.walk
            out.append(path(f"M{hx-wa-1},{hy-6} L{hx+wa+1},{hy-6} L{hx+hi+fl},{hy+ln} Q{hx},{hy+ln+4} {hx-hi-fl+2},{hy+ln} Z", self.bottom, sw=1.6))
        return "".join(out)

    def _torso(self):
        B = self.B
        T, sh, wa, hi, be = B["T"], B["sh"], B["wa"], B["hi"], B["belly"]
        y0 = -T
        o = self.outfit
        col = self.jacket or self.top
        if o == "labcoat":
            col = "#f4f2ec"
        elif o == "coat" and not self.jacket:
            col = self.top
        hem = {"labcoat": B["th"] * 1.1, "coat": B["th"] * 1.15, "cardigan": 9}.get(o, 7 if self.jacket else -1)
        fl = 6 if hem > 20 else 0
        d = (f"M{-sh+6},{y0-1} L{sh-6},{y0-1} Q{sh+0.5},{y0+1} {sh},{y0+9} "
             f"C{sh},{y0+0.42*T} {wa+be},{y0+0.66*T} {hi+fl},{hem} "
             f"L{-hi-fl},{hem} C{-wa-be*0.25},{y0+0.66*T} {-sh},{y0+0.42*T} {-sh},{y0+9} Q{-sh-0.5},{y0+1} {-sh+6},{y0-1} Z")
        out = [path(d, col), path(d, "url(#vol)", stroke="none")]
        out.append(path(f"M{-sh+1.2},{y0+9} C{-sh+1},{y0+0.42*T} {-wa+1},{y0+0.66*T} {-hi-fl+1.5},{hem-1} L{-hi-fl+7},{hem-1} "
                        f"C{-wa+6},{y0+0.66*T} {-sh+6},{y0+0.42*T} {-sh+5.5},{y0+8} Z", shade(col, 0.84), stroke="none"))
        if self.back:
            return "".join(out)
        if o == "sweater":
            out.append(path(f"M{hi-0.5},{hem-5} L{-hi+0.5},{hem-5}", stroke=shade(col, 0.75), sw=1.4))
            out.append(path(f"M-6,{y0} Q0,{y0+7} 6,{y0}", shade(col, 0.85), sw=1.3))
        elif o in ("labcoat", "coat", "cardigan") or self.jacket:
            inner = self.top if (self.jacket or o != "labcoat") else "#cfe3e1"
            vb = y0 + (24 if o != "cardigan" else hem - y0 - 2)
            out.append(poly([(-5, y0 - 1), (5, y0 - 1), (2, vb)], inner if o != "coat" else shade(col, 0.9), sw=1.3))
            out.append(path(f"M-5,{y0-1} L-1,{y0+26} M5,{y0-1} L2,{y0+26}", sw=1.3))
            if hem > 20:
                out.append(path(f"M2,{y0+24} L{3},{hem}", sw=1.3))
            if o == "labcoat":
                out.append(rect(sh - 10, y0 + 0.6 * T, 7, 8, "none", stroke="#9a9a9a", sw=1) + line(sh - 8, y0 + 0.6 * T - 3, sh - 8, y0 + 0.6 * T + 4, stroke="#3d5a80", sw=1.4))
            if o == "coat":
                out.append(line(-hi, -2, hi, -2, stroke=shade(col, 0.7), sw=3))
        else:
            out.append(poly([(-6, y0 - 1), (0, y0 + 4), (-1, y0 + 8)], shade(col, 1.12), sw=1.1)
                       + poly([(6, y0 - 1), (0, y0 + 4), (2, y0 + 8)], shade(col, 1.12), sw=1.1))
            if self.legwear != "skirt" and o in ("shirt", "tshirt"):
                out.append(line(-hi + 1.5, -3, hi - 1.5, -3, stroke="#3a2a20", sw=2.6))
        if self.tie:
            out.append(poly([(-2, y0 + 1), (2, y0 + 1), (3, y0 + 22), (0, y0 + 26), (-3, y0 + 22)], self.tie, sw=1.2))
        if self.scarf:
            out.append(path(f"M-9,{y0} Q0,{y0+8} 9,{y0} L8,{y0+4} Q0,{y0+12} -8,{y0+4} Z", self.scarf, sw=1.4))
            out.append(tapered((4, y0 + 5), (5.5, y0 + 15), (7, y0 + 26), 5.5, 5, self.scarf, hem=True))
        if self.vest:
            for sg in (-1, 1):
                pv = [(sg * (sh - 0.5), y0 + 6), (sg * 5, y0), (sg * 4, -1), (sg * (hi - 0.5), -1)]
                out.append(poly(pv, "#d6df3c", sw=1.4))
                out.append(line(sg * (sh - 1), y0 + 0.6 * T, sg * 5, y0 + 0.6 * T, stroke="#f4f4f0", sw=3))
                out.append(line(sg * (sh - 0.5), y0 + 0.76 * T, sg * 4.5, y0 + 0.76 * T, stroke="#f4f4f0", sw=3))
        if self.bowtie:
            out.append(poly([(0, y0 + 2), (-6, y0 - 1), (-6, y0 + 5)], self.bowtie, sw=1.1)
                       + poly([(0, y0 + 2), (6, y0 - 1), (6, y0 + 5)], self.bowtie, sw=1.1) + circle(0, y0 + 2, 1.6, self.bowtie, sw=0.8))
        if self.pin:
            px_, py_ = sh * 0.6, y0 + 13
            out.append(poly([(px_ - 3.5, py_), (px_ + 3.5, py_), (px_, py_ + 5.5)], "#d4a537", sw=0.9)
                       + poly([(px_ - 3.5, py_), (px_ - 3, py_ - 3.5), (px_ - 1.2, py_)], "#d4a537", sw=0.8)
                       + poly([(px_ + 1.2, py_), (px_ + 3, py_ - 3.5), (px_ + 3.5, py_)], "#d4a537", sw=0.8))
        if self.badge:
            out.append(path(f"M-6,{y0} L2,{y0+26} L8,{y0}", stroke=self.badge, sw=1.4))
            out.append(rect(-2, y0 + 25, 9, 11, "#fbf6ec", sw=1.2, rx=1))
            out.append(rect(-2, y0 + 25, 9, 4, self.badge, sw=0, rx=1))
        return "".join(out)

    def _arm(self, side):
        B = self.B
        sj = B["sj"]
        S = self._tw((-sj if side == "L" else sj, -B["T"] + 7))
        e_old, h_old = self.arms[side]
        S_old = (-13 if side == "L" else 13, -105 - (14 if False else 0))
        k = (B["au"] + B["af"]) / 43.0
        swing = 0
        if self.walk and self.arms_name == "down":
            swing = (14 if side == "L" else -14) * self.walk
        tgt = (S[0] + (h_old[0] - S_old[0]) * k, S[1] + (h_old[1] - S_old[1]) * k)
        hint = (S[0] + (e_old[0] - S_old[0]) * k, S[1] + (e_old[1] - S_old[1]) * k)
        # bras le long du corps : la main reste à l'extérieur de la silhouette
        sg = -1 if side == "L" else 1
        if tgt[1] > S[1] + 18 and (tgt[0] - self.hip[0]) * sg < B["sh"] + 2.5 and (h_old[0] - S_old[0]) * sg > -6:
            tgt = (self.hip[0] + sg * (B["sh"] + 2.5), tgt[1])
            hint = (self.hip[0] + sg * (B["sh"] + 4.5), hint[1])
        if swing:
            tgt = rot(tgt, -swing, S)
            hint = rot(hint, -swing, S)
        E, H = ik(S, tgt, B["au"], B["af"], hint)
        self.hands[side] = H
        col = "#f4f2ec" if self.outfit == "labcoat" else (self.jacket or self.top)
        if side == "L":
            col = shade(col, 0.86)
        aw = B["aw"]
        o = ""
        if self.outfit == "tshirt" and not self.jacket:
            o += tapered(S, E, H, aw * 1.0, aw * 0.72, self.skin if side == "R" else shade(self.skin, 0.92))
            o += tapered(S, E, H, aw * 1.2, aw * 1.0, col, t1=0.42, hem=True)
        else:
            o += tapered(S, E, H, aw * 1.15, aw * 0.85, col)
        ang = math.degrees(math.atan2(H[1] - E[1], H[0] - E[0]))
        kind = self.hand_kinds[0 if side == "L" else 1]
        if self.back and kind in ("relaxed", "hold", "pen"):
            kind = "relaxed"
        o += f'<g transform="translate({f(H[0])},{f(H[1])}) rotate({f(ang)})">' + hand_svg(kind, self.skin, ang) + "</g>"
        return o

    def _head_placed(self):
        B = self.B
        sx, sy = HEADS[self.headshape]
        hs = B["hs"]
        neck = tapered((0, -B["T"] + 3), (0.6, -B["T"] - 3), (1.2, -B["T"] - 10), 8.5, 7.5, self.skin)
        hs = hs * HEAD_K
        cx, cy = self._tw((2, -B["T"] - 19 - 15.5 * (hs * sy - 1) * 0.8))
        n0 = self._tw((0, 0))
        if not self.back:
            neck += ellipse(2.5, -B["T"] - 8, 6, 4.5, "url(#softsh)", stroke="none")
        neck_g = f'<g transform="translate({f(n0[0])},{f(n0[1])}) rotate({f(self.lean_eff)})">{neck}</g>'
        r = -self.lean_eff * 0.45 + (self.htilt if not self.sleep else 0) * 0.6
        g = self._head(0)
        return neck_g + (f'<g transform="translate({f(cx)},{f(cy)}) rotate({f(r)}) scale({f(sx*hs)},{f(sy*hs)}) translate(-2,131)">'
                         + g + "</g>")

    def _head(self, oy):
        out = []
        hx, hy = 2, -131 + oy
        hc = self.hair_color
        h = self.hair
        # cheveux arrière
        if h in ("long", "bob") and not self.back:
            low = -100 if h == "long" else -116
            out.append(path(f"M{hx-14},{hy-4} C{hx-20},{hy+14} {hx-19},{low+oy+131-131} {hx-12},{low+oy} "
                            f"L{hx+4},{low+oy+2} C{hx+2},{hy+8} {hx+4},{hy} {hx+8},{hy-8} Z", hc, sw=1.6))
        if h == "afro":
            out.append(circle(hx - 2, hy - 6, 19, hc, sw=1.6))
        if h == "hijab":
            out.append(path(f"M{hx-17},{hy} C{hx-19},{hy-24} {hx+15},{hy-26} {hx+17},{hy-2} "
                            f"C{hx+18},{hy+14} {hx+16},{hy+22} {hx+12},{hy+26} L{hx-16},{hy+26} "
                            f"C{hx-20},{hy+18} {hx-18},{hy+8} {hx-17},{hy} Z", hc, sw=1.6))
        if h == "ponytail":
            out.append(path(f"M{hx-11},{hy-8} C{hx-24},{hy-4} {hx-24},{hy+16} {hx-18},{hy+24} "
                            f"C{hx-16},{hy+12} {hx-14},{hy+2} {hx-9},{hy-2} Z", hc, sw=1.6))
        if h == "bun":
            out.append(circle(hx - 9, hy - 15, 6.5, hc, sw=1.6))
        # oreille + tête
        if self.back:
            out.append(ellipse(hx, hy, 13.5, 15.5, self.skin if h != "hijab" else hc, sw=1.8))
        else:
            # crâne + mâchoire : contour d'encre commun, sans trait à la jonction
            sk = self.skin
            cran = ell_pts(hx - 1.5, hy - 2.5, 13.2, 13.8)
            jaw = ell_pts(hx + 3.5, hy + 5.5, 11.2, 10.2, -15)
            for P in (cran, jaw):
                out.append(f'<polygon points="{pts(P)}" fill="{sk}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>')
            out.append(fillpoly(cran, sk) + fillpoly(jaw, sk))
            # plans d'ombre : dessous du visage, arrière du crâne
            out.append(fillpoly(clip_poly(ell_pts(hx + 6, hy + 22, 16, 14.5), jaw), "#000", 'opacity="0.09"'))
            out.append(fillpoly(clip_poly(ell_pts(hx - 16, hy + 1, 8, 17), cran), "#000", 'opacity="0.07"'))
            ear_svg = ""
            if h != "hijab":
                ex_, ey_ = hx - 9.5, hy + 1.5
                ear_svg = (ellipse(ex_, ey_, 3.6, 5.0, sk, sw=1.5)
                           + ellipse(ex_ + 0.7, ey_ + 0.5, 2.1, 3.1, "#000", stroke="none", extra='opacity="0.09"')
                           + path(f"M{ex_-1.4},{ey_-2.6} Q{ex_+1.7},{ey_-3.4} {ex_+1.4},{ey_} Q{ex_+1},{ey_+2.2} {ex_-0.6},{ey_+1.6}", sw=1.0))
        if h == "hijab":
            out.append(path(f"M{hx-11},{hy-6} C{hx-12},{hy-20} {hx+12},{hy-22} {hx+14},{hy-6} "
                            f"C{hx+14},{hy-12} {hx+4},{hy-12} {hx-2},{hy-10} L{hx-11},{hy+16} "
                            f"C{hx-16},{hy+6} {hx-15},{hy-2} {hx-11},{hy-6} Z", hc, sw=1.4))
        # cheveux avant
        if self.back:
            if h not in ("bald", "hijab"):
                out.append(path(f"M{hx-13.5},{hy+4} C{hx-15},{hy-18} {hx+15},{hy-18} {hx+13.5},{hy+4} "
                                f"C{hx+8},{hy+9} {hx-8},{hy+9} {hx-13.5},{hy+4} Z", hc, sw=1.6))
            if h == "bald":
                out.append(path(f"M{hx-13},{hy+2} C{hx-6},{hy+9} {hx+6},{hy+9} {hx+13},{hy+2}", hc, sw=4))
        else:
            if h in ("short", "bun", "long", "bob", "ponytail", "afro", "spiky"):
                out.append(path(f"M{hx-12},{hy+3} C{hx-16},{hy-15} {hx-2},{hy-21} {hx+7},{hy-18} "
                                f"C{hx+13},{hy-16} {hx+16},{hy-10} {hx+14},{hy-5} "
                                f"C{hx+8},{hy-10} {hx+1},{hy-10} {hx-4},{hy-7} C{hx-7},{hy-4} {hx-8},{hy} {hx-9},{hy+5} Z",
                                hc, sw=1.6))
            if h == "slick":
                out.append(path(f"M{hx-12},{hy+3} C{hx-15},{hy-14} {hx-2},{hy-19} {hx+8},{hy-17} "
                                f"C{hx+14},{hy-15} {hx+15},{hy-11} {hx+13},{hy-8} C{hx+6},{hy-12} {hx-2},{hy-11} {hx-7},{hy-6} "
                                f"C{hx-9},{hy-3} {hx-9},{hy+1} {hx-9},{hy+5} Z", hc, sw=1.6))
            if self.streak and h in ("slick", "short", "spiky", "receding"):
                out.append(path(f"M{hx-7},{hy-6} C{hx-5},{hy-11} {hx-1},{hy-14} {hx+6},{hy-14.5}", stroke="#d9d7d0", sw=2))
            if h == "spiky":
                out.append(path(f"M{hx-10},{hy-14} L{hx-7},{hy-20} L{hx-3},{hy-17} L{hx+1},{hy-21} L{hx+4},{hy-17} "
                                f"L{hx+9},{hy-19} L{hx+11},{hy-13} Z", hc, sw=1.4))
            if h == "bald":
                out.append(path(f"M{hx-13},{hy+2} C{hx-14},{hy-4} {hx-12},{hy-8} {hx-9},{hy-9}", hc, sw=4.5))
            if h == "receding":
                out.append(path(f"M{hx-12},{hy+3} C{hx-15},{hy-10} {hx-8},{hy-16} {hx-2},{hy-15} "
                                f"C{hx-5},{hy-10} {hx-7},{hy-4} {hx-9},{hy+5} Z", hc, sw=1.5))
            if h in ("short", "bun", "long", "bob", "ponytail", "spiky", "slick", "receding", "afro"):
                out.append(path(f"M{hx-7},{hy-12.5} Q{hx-1},{hy-17} {hx+6},{hy-15.5}", stroke=shade(hc, 1.35), sw=1.7, extra='opacity="0.8"'))
            out.append(ear_svg)   # oreille posée par-dessus les cheveux, comme dans le pen
            self._face(out, hx, hy)
        if self.hat == "party":
            out.append(poly([(hx - 7, hy - 13), (hx + 7, hy - 14), (hx + 2, hy - 36)], "#e9c46a", sw=1.5))
            out.append(path(f"M{hx-4},{hy-20} L{hx+5},{hy-22} M{hx-1},{hy-27} L{hx+4},{hy-28}", stroke="#c8553d", sw=2))
            out.append(circle(hx + 2, hy - 37, 2.6, "#c8553d", sw=1.2))
        if self.hat == "beret":
            out.append(path(f"M{hx-14},{hy-9} C{hx-14},{hy-24} {hx+16},{hy-26} {hx+16},{hy-10} C{hx+6},{hy-13} {hx-6},{hy-13} {hx-14},{hy-9} Z",
                            "#6b2f4a", sw=1.5))
        if self.hat == "fedora":
            out.append(path(f"M{hx-11},{hy-11} C{hx-12},{hy-30} {hx+13},{hy-31} {hx+13},{hy-11} Z", "#4a3f3a", sw=1.6)
                       + rect(hx - 11.5, hy - 17, 25, 5, "#7a1f2b", sw=1)
                       + ellipse(hx + 1, hy - 11, 20, 4.5, "#4a3f3a", sw=1.6))
        if self.hat == "cap":
            out.append(path(f"M{hx-13},{hy-6} C{hx-13},{hy-25} {hx+14},{hy-25} {hx+14},{hy-8} Z", "#7a1f2b", sw=1.6)
                       + path(f"M{hx+9},{hy-9} L{hx+27},{hy-6} L{hx+12},{hy-4} Z", "#7a1f2b", sw=1.4))
        if self.hat == "beanie":
            out.append(path(f"M{hx-13},{hy-7} C{hx-14},{hy-28} {hx+15},{hy-28} {hx+14},{hy-8} Z", "#7a1f2b", sw=1.6)
                       + rect(hx - 14, hy - 11, 28.5, 6, shade("#7a1f2b", 1.2), sw=1.3, rx=2) + circle(hx, hy - 27, 3.5, "#7a1f2b", sw=1.2))
        tilt = self.head_tilt
        g = "".join(out)
        tr = f' transform="rotate({tilt} {hx} {hy+12})"' if tilt else ""
        if self.look == -1:
            tr = f' transform="translate({2*hx},0) scale(-1,1){(" rotate(%s %s %s)" % (tilt, hx, hy+12)) if tilt else ""}"'
        return f"<g{tr}>{g}</g>"

    def _face(self, out, hx, hy):
        """Visage 3/4 tourné vers la droite. Expressions : neutral, smile, grin, laugh, talk, o, surprised,
        shocked, worried, nervous, sad, angry, sly, thinking, wink, tired, yawn, sleep."""
        e = "sleep" if self.sleep else self.expr
        ex1, ex2, ey = hx + 1.2, hx + 9.0, hy - 1.5
        light = self.hair_color in (HAIR["blanc"], HAIR["gris"], "#e6dfd2")
        bc = "#6e665c" if light else shade(self.hair_color, 0.75)
        sk = self.skin
        st = self.eye_style
        base = {"dot": (-1.6, -1.6), "lidded": (-0.3, -0.3)}.get(st)
        pup = (1.3, 0.4)
        lids = (base, base)
        if e == "angry":
            lids = ((-3.4, -0.4), (-0.4, -3.2))
        elif e in ("worried", "nervous", "sad"):
            lids = ((-0.9, -3.9), (-3.9, -0.9))
        elif e == "sly":
            lids, pup = ((0.1, -0.7), (0.1, -0.7)), (2.0, 0.7)
        elif e == "tired":
            lids = ((0.5, 0.5), (0.5, 0.5))
        elif e == "thinking":
            pup = (0.7, -1.7)
        elif e == "talk" and self.look == -1:
            pup = (1.6, 0.4)

        # --- yeux : grands globes qui se touchent, paupière supérieure en aplat de peau (comme le pen)
        def eye(x, rx, mode, lid):
            if mode == "closed_up":
                return path(f"M{x-rx+0.6},{ey+1.2} Q{x},{ey-3.2} {x+rx-0.6},{ey+1.2}", sw=1.5)
            if mode == "closed_down":
                return path(f"M{x-rx+0.6},{ey} Q{x},{ey+3} {x+rx-0.6},{ey}", sw=1.5) + line(x + rx - 1, ey + 0.6, x + rx + 0.4, ey + 1.6, sw=1)
            ry = 4.4
            pr = 1.35
            if mode == "wide":
                rx, ry, pr, lid = rx + 0.3, 5.0, 1.0, None
            o = ellipse(x, ey, rx, ry, "#fbfaf6", stroke="none")
            px_, py_ = x + pup[0] * rx / 4, ey + pup[1]
            o += circle(px_, py_, pr, INK, sw=0) + circle(px_ + 0.45, py_ - 0.5, 0.4, "#ffffff", sw=0)
            if lid:
                a, b = lid
                sl = (b - a) / (2 * rx)
                half = [(x - rx - 3, ey + a - 3 * sl), (x + rx + 3, ey + b + 3 * sl), (x + rx + 3, ey - 12), (x - rx - 3, ey - 12)]
                P = clip_poly(ell_pts(x, ey, rx, ry, n=32), half)
                if len(P) >= 3:
                    o += f'<polygon points="{pts(P)}" fill="{sk}" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round"/>'
            o += ellipse(x, ey, rx, ry, "none", sw=1.15)
            if st == "lash" and mode != "wide":
                o += line(x + rx - 0.6, ey - 2.4, x + rx + 1.2, ey - 3.6, sw=0.9) + line(x + rx - 0.1, ey - 1, x + rx + 1.8, ey - 1.6, sw=0.9)
            if mode == "tired":
                o += path(f"M{x-rx+1},{ey+ry+0.8} q{rx-1},1.4 {2*rx-2},0", sw=0.7)
            return o
        if e == "sleep":
            m1 = m2 = "closed_down"
        elif e in ("laugh", "grin"):
            m1 = m2 = "closed_up"
        elif e == "wink":
            m1, m2 = "open", "closed_up"
        elif e in ("surprised", "o", "shocked"):
            m1 = m2 = "wide"
        elif e in ("tired", "yawn"):
            m1 = m2 = "tired"
            lids = ((0.5, 0.5), (0.5, 0.5))
        else:
            m1 = m2 = "open"
        out.append(eye(ex1, 4.1, m1, lids[0]) + eye(ex2, 3.7, m2, lids[1]))
        # --- sourcils : aplats effilés, épais au milieu
        bw = self.brow_w

        def brow(x, a, b, peak=None):
            a, b = a - 2, b - 2
            pk = (a + b) / 2 - 0.4 if peak is None else peak - 2
            t = 0.6 + bw * 0.75
            return path(f"M{x-3.6},{ey+a} Q{x},{ey+pk} {x+3.6},{ey+b} Q{x},{ey+pk+2*t} {x-3.6},{ey+a} Z", bc, stroke=bc, sw=0.5)
        if e in ("surprised", "o", "shocked", "laugh"):
            bs = brow(ex1, -6.5, -6.5, -9.5) + brow(ex2, -6.5, -6.5, -9.5)
        elif e in ("worried", "nervous", "sad"):
            bs = brow(ex1, -4.5, -7) + brow(ex2, -7, -4.5)
        elif e == "angry":
            bs = brow(ex1, -7, -3.4) + brow(ex2, -3.4, -7)
        elif e in ("sly", "thinking"):
            bs = brow(ex1, -5.2, -4.2) + brow(ex2, -6, -6.5, -9)
        elif e == "sleep":
            bs = brow(ex1, -4.5, -4.5, -5.5) + brow(ex2, -4.5, -4.5, -5.5)
        else:
            bs = brow(ex1, -4.8, -5.2, -6.8) + brow(ex2, -5.2, -4.8, -6.8)
        out.append(bs)
        # --- rides, taches de rousseur
        if self.age:
            out.append(path(f"M{ex2+4},{ey+1} l3,1 M{ex2+4},{ey+3} l3,0", sw=0.9))
            out.append(path(f"M{hx-3},{hy-10} q5,-1.5 10,0 M{hx-1},{hy-12.5} q4,-1.2 8,0", sw=0.7))
            out.append(path(f"M{hx+10},{hy+4} q-1.5,3 0.5,6", sw=0.8))
            out.append(path(f"M{ex1-1.6},{ey+3} q1.6,1 3.2,0 M{ex2-1.6},{ey+3} q1.6,1 3.2,0", sw=0.6))
        if self.freckles:
            for dx_, dy_ in ((8, 3), (10.5, 4.2), (12, 2.6), (3.5, 3.4), (5.6, 4.6)):
                out.append(circle(hx + dx_, hy + dy_, 0.55, "#a8653a", sw=0))
        # --- nez
        n = self.nose
        nd = {
            "pointy": f"M{hx+11},{hy-4} L{hx+22},{hy+4} L{hx+12},{hy+6}",
            "button": f"M{hx+11.5},{hy+0.5} Q{hx+16.5},{hy+0} {hx+16},{hy+4.5} Q{hx+14.5},{hy+7} {hx+11.5},{hy+5.8}",
            "long": f"M{hx+10.5},{hy-3} Q{hx+20},{hy+4} {hx+13},{hy+7}",
            "hook": f"M{hx+10.5},{hy-4} Q{hx+20.5},{hy-1.5} {hx+16.5},{hy+6.5} L{hx+12},{hy+6.5}",
            "wide": f"M{hx+10.5},{hy-0.5} Q{hx+19},{hy+1.5} {hx+17},{hy+6.5} Q{hx+13.5},{hy+8.5} {hx+10.5},{hy+6}",
        }.get(n, f"M{hx+10.5},{hy+0.5} C{hx+13},{hy-2.5} {hx+19},{hy+0} {hx+17.5},{hy+4.5} C{hx+16.5},{hy+7.5} {hx+12},{hy+7.5} {hx+10.5},{hy+5}")
        out.append(path(nd, sk, sw=1.4) + path(nd, "url(#noseg)", stroke="none"))
        # --- bouche
        mx, my, w = hx + 7, hy + 9.5, 4 * self.mouth_w
        if e == "smile" or (e == "neutral" and self.neutral_smile):
            k = 3.5 if e == "smile" else 1.8
            out.append(path(f"M{mx-w},{my-1} Q{mx},{my+k} {mx+w},{my-1}", sw=1.4))
            if e == "smile":
                out.append(path(f"M{mx-w-0.2},{my-2.6} q-1,1.4 0.3,2.8", sw=0.9))
        elif e == "grin":
            out.append(path(f"M{mx-w-1},{my-1.5} Q{mx},{my+5} {mx+w+1},{my-1.5} Q{mx},{my+0.8} {mx-w-1},{my-1.5} Z", "#fbfaf6", sw=1.2))
        elif e == "laugh":
            out.append(path(f"M{mx-w-0.5},{my-1.5} Q{mx},{my+8} {mx+w+0.5},{my-1.5} Z", "#7a2a24", sw=1.3)
                       + path(f"M{mx-w+0.6},{my-1} L{mx+w-0.6},{my-1} L{mx+w-1.2},{my+0.6} L{mx-w+1.2},{my+0.6} Z", "#fbfaf6", stroke="none")
                       + ellipse(mx + 0.5, my + 3.2, 2.2, 1.2, "#e07a7a", stroke="none"))
        elif e == "talk":
            out.append(path(f"M{mx-w+0.8},{my-0.5} Q{mx},{my+4} {mx+w-0.8},{my-0.5} Q{mx},{my+0.6} {mx-w+0.8},{my-0.5} Z", "#6e2b22", sw=1.1))
        elif e in ("o", "surprised"):
            out.append(ellipse(mx, my + 0.5, 2.1, 2.7, "#6e2b22", sw=1.2))
        elif e in ("shocked", "yawn"):
            out.append(ellipse(mx, my + 1.5, 3.2, 4.2, "#6e2b22", sw=1.2) + ellipse(mx, my + 3.5, 1.8, 1, "#e07a7a", stroke="none"))
        elif e in ("worried", "nervous"):
            out.append(path(f"M{mx-w},{my+1} q{w/3},-1.6 {2*w/3},0 q{w/3},1.6 {2*w/3},0 q{w/3},-1.6 {2*w/3},0", sw=1.2))
        elif e in ("sad", "angry"):
            out.append(path(f"M{mx-w},{my+1.5} Q{mx},{my-2.2} {mx+w},{my+1.5}", sw=1.4))
        elif e == "sly":
            out.append(path(f"M{mx-w},{my} Q{mx+1},{my+2} {mx+w},{my-2.6}", sw=1.4) + path(f"M{mx+w+0.6},{my-3.2} q0.8,0.8 0,1.8", sw=0.8))
        elif e == "thinking":
            out.append(path(f"M{mx-2},{my+0.6} L{mx+3},{my-0.6}", sw=1.4))
        elif e == "wink":
            out.append(path(f"M{mx-w},{my-1} Q{mx},{my+3} {mx+w},{my-1.5}", sw=1.4))
        elif e != "sleep":
            out.append(path(f"M{mx-3},{my} L{mx+3},{my}", sw=1.4))
        else:
            out.append(ellipse(mx, my + 0.5, 1.4, 1.1, "#6e2b22", sw=1))
        blush = 0.45 if e in ("laugh", "grin", "nervous") else 0.25
        out.append(circle(hx + 10, hy + 5, 2.6, "#e0745a", sw=0, extra=f'opacity="{blush}"'))
        if e == "nervous":
            out.append(path(f"M{hx-6},{hy-10} q-2.4,4 0,5.6 q2.4,-1.6 0,-5.6 Z", "#bfe3f2", sw=0.8))
        # --- pilosité
        hc = self.hair_color
        bs_ = self.beard_style
        if bs_ in ("full", "short"):
            low = 20 if bs_ == "full" else 15
            out.append(path(f"M{hx-9},{hy+4} C{hx-8},{hy+low-2} {hx+8},{hy+low} {hx+14},{hy+8} "
                            f"C{hx+10},{hy+12} {hx+4},{hy+12} {hx+2},{hy+9} C{hx-2},{hy+11} {hx-6},{hy+9} {hx-9},{hy+4} Z", hc, sw=1.4))
            out.append(path(f"M{hx+3},{hy+7.5} Q{hx+8},{hy+5.5} {hx+13},{hy+7.5} Q{hx+8},{hy+8.8} {hx+3},{hy+7.5} Z", hc, sw=1))
        elif bs_ == "goatee":
            out.append(path(f"M{hx+3},{hy+12} Q{hx+7},{hy+19} {hx+11},{hy+12} Q{hx+7},{hy+14} {hx+3},{hy+12} Z", hc, sw=1.1))
            out.append(path(f"M{hx+3},{hy+7.5} Q{hx+8},{hy+5.5} {hx+13},{hy+7.5} Q{hx+8},{hy+8.8} {hx+3},{hy+7.5} Z", hc, sw=1))
        elif bs_ == "stubble":
            rr = random.Random(self.seed)
            for _ in range(22):
                a_ = rr.uniform(0.2, 2.6)
                out.append(circle(hx + 3 + math.cos(a_) * 9, hy + 5 + math.sin(a_) * 8, 0.45, shade(hc, 0.8), sw=0))
        if self.mustache == "handlebar":
            mc = self.hair_color if self.hair_color not in ("#e6dfd2",) else INK
            out.append(path(f"M{hx+11},{hy+6.5} C{hx+8},{hy+8.5} {hx+4},{hy+8} {hx+2},{hy+4} C{hx+4},{hy+6} {hx+7},{hy+6} {hx+11},{hy+5.5} Z", mc, sw=1)
                       + path(f"M{hx+11},{hy+6.5} C{hx+14},{hy+8.5} {hx+18},{hy+7.5} {hx+19},{hy+3} C{hx+17},{hy+5.5} {hx+14},{hy+6} {hx+11},{hy+5.5} Z", mc, sw=1))
        # --- lunettes
        if self.glasses:
            gc = self.glasses if isinstance(self.glasses, str) else INK
            if self.seed % 2:
                out.append(circle(ex1, ey, 5.0, "#ffffff", stroke=gc, sw=1.3, extra='fill-opacity="0.22"'))
                out.append(circle(ex2, ey, 4.6, "#ffffff", stroke=gc, sw=1.3, extra='fill-opacity="0.22"'))
            else:
                out.append(rect(ex1 - 5, ey - 4, 9.6, 8, "#ffffff", stroke=gc, sw=1.3, rx=2, extra='fill-opacity="0.22"'))
                out.append(rect(ex2 - 3.9, ey - 4, 8.4, 8, "#ffffff", stroke=gc, sw=1.3, rx=2, extra='fill-opacity="0.22"'))
            out.append(path(f"M{ex1+4.6},{ey} L{ex2-3.9},{ey} M{ex1-5},{ey} L{hx-10},{ey-1}", stroke=gc, sw=1.2))
        if self.shades_up:
            out.append(ellipse(hx + 1, hy - 12, 4.8, 3, "#22242a", sw=1) + ellipse(hx + 10, hy - 12.5, 4.5, 3, "#22242a", sw=1)
                       + line(hx + 5.5, hy - 12.5, hx + 6, hy - 12.5, sw=1.2))

    def render(self, x, y, facing=1, s=1.0):
        s = s * self.height
        self.hip, self.legs, self.lean_eff = self._rig()
        parts = []
        if not self.sit:
            parts.append(ellipse(0, 0, 22, 5, INK, sw=0, extra='opacity="0.13"'))
        if self.wheelchair:
            parts.append(circle(-6, -24, 23, "none", sw=3.2))
            parts.append(circle(-6, -24, 19, "none", stroke="#8a8a8a", sw=1.2))
            parts.append(circle(22, -6, 6, "#3c3c46", sw=1.5))
            parts.append(path("M-22,-50 L-22,-88 M-22,-50 L18,-50 L22,-10", sw=3.2))
        legs = self._legs()
        torso = f'<g transform="translate({f(self.hip[0])},{f(self.hip[1])}) rotate({f(self.lean_eff)})">{self._torso()}</g>'
        arm_l, arm_r = self._arm("L"), self._arm("R")
        head = self._head_placed()
        neck, head = head.split("</g>", 1)[0] + "</g>", head.split("</g>", 1)[1]
        if self.back:
            content = legs + arm_l + arm_r + neck + torso + head
        else:
            content = legs + arm_l + neck + torso + head + arm_r
        parts.append(content)
        g = f'<g filter="url(#weight)"><g transform="translate({f(x)},{f(y)}) scale({f(s*facing)},{f(s)})">{"".join(parts)}</g></g>'
        self.screen_hands = {k: (x + v[0] * s * facing, y + v[1] * s) for k, v in self.hands.items()}
        return g


# --------------------------------------------------------------------------------------------
# Pièces en projection oblique
# --------------------------------------------------------------------------------------------
class Room:
    """Une pièce vue en coupe. (X, Z) au sol ; Y vers le haut. Origine = coin avant-gauche du sol."""

    def __init__(self, ox, oy, width, depth=400, height=300):
        self.ox, self.oy, self.w, self.d, self.h = ox, oy, width, depth, height
        self.items = []  # (clé de profondeur, svg)

    def p(self, X, Z, Y=0):
        return (self.ox + X + DX * Z, self.oy - DY * Z - Y)

    def add(self, Z, svg):
        self.items.append((Z, svg))

    def render_items(self):
        return "".join(s for _, s in sorted(self.items, key=lambda t: -t[0]))

    # boîte : faces avant, dessus, côté droit
    def box(self, X, Z, w, d, h, front, top=None, side=None, Y=0, sw=1.8):
        top = top or shade(front, 1.18)
        side = side or shade(front, 0.82)
        a = self.p(X, Z, Y); b = self.p(X + w, Z, Y)
        c = self.p(X + w, Z, Y + h); e = self.p(X, Z, Y + h)
        b2 = self.p(X + w, Z + d, Y); c2 = self.p(X + w, Z + d, Y + h); e2 = self.p(X, Z + d, Y + h)
        return (poly([b, b2, c2, c], side, sw=sw) + poly([e, c, c2, e2], top, sw=sw) + poly([a, b, c, e], front, sw=sw))


# --------------------------------------------------------------------------------------------
# Objets (coordonnées écran)
# --------------------------------------------------------------------------------------------
def doc(x, y, w=22, h=28, logo=None, rot=0, lines=4, fill="#fbf7ee"):
    out = [rect(x, y, w, h, fill, sw=1.3, rx=1)]
    for i in range(lines):
        ly = y + h * 0.45 + i * 4.2
        if ly < y + h - 3:
            out.append(line(x + 3, ly, x + w - 3 - (i % 2) * 4, ly, stroke="#9c8f7c", sw=1.1))
    if logo:
        shape, col = logo
        cx, cy = x + 6, y + 6
        if shape == "circle":
            out.append(circle(cx, cy, 3.6, col, sw=0.9))
        elif shape == "tri":
            out.append(poly([(cx - 4, cy + 3.5), (cx + 4, cy + 3.5), (cx, cy - 4)], col, sw=0.9))
        else:
            out.append(rect(cx - 3.5, cy - 3.5, 7, 7, col, sw=0.9))
    g = "".join(out)
    return f'<g transform="rotate({rot} {f(x+w/2)} {f(y+h/2)})">{g}</g>' if rot else g


def gift(x, y, w=22, h=16, col="#c8553d", rib="#e9c46a"):
    return (rect(x, y, w, h, col, sw=1.5, rx=1.5) + rect(x + w / 2 - 2, y, 4, h, rib, sw=0.8)
            + rect(x, y + h / 2 - 2, w, 4, rib, sw=0.8)
            + path(f"M{x+w/2},{y} C{x+w/2-8},{y-9} {x+w/2-10},{y-1} {x+w/2},{y} C{x+w/2+8},{y-9} {x+w/2+10},{y-1} {x+w/2},{y}", rib, sw=1.2))


def briefcase(x, y, col="#5a3a26", logo=None):
    out = path(f"M{x+9},{y} L{x+9},{y-5} L{x+19},{y-5} L{x+19},{y}", sw=2) + rect(x, y, 28, 20, col, sw=1.6, rx=2)
    out += line(x, y + 7, x + 28, y + 7, stroke=shade(col, 0.6), sw=1)
    if logo:
        out += poly([(x + 10, y + 16), (x + 18, y + 16), (x + 14, y + 9)], logo, sw=0.8)
    return out


def coffee_cup(x, y, col="#f4efe6"):
    return path(f"M{x-4},{y-9} L{x+4},{y-9} L{x+3},{y} L{x-3},{y} Z", col, sw=1.2) + line(x - 4.5, y - 9, x + 4.5, y - 9, sw=1.6)


def plant(x, y, scale=1.0, pot="#c8553d", leaf="#5f8a4a", seed=1):
    rnd = random.Random(seed)
    out = []
    for i in range(9):
        a = -150 + i * 15 + rnd.uniform(-6, 6)
        L = rnd.uniform(26, 44) * scale
        ex, ey = x + math.cos(math.radians(a)) * L, y - 18 * scale + math.sin(math.radians(a)) * L
        mx, my = (x + ex) / 2, (y - 18 * scale + ey) / 2
        nx, ny = -(ey - y) * 0.18, (ex - x) * 0.18
        out.append(path(f"M{x},{y-18*scale} Q{mx+nx},{my+ny} {ex},{ey} Q{mx-nx},{my-ny} {x},{y-18*scale} Z",
                        shade(leaf, rnd.uniform(0.8, 1.15)), sw=1.3))
    out.append(path(f"M{x-12*scale},{y-20*scale} L{x+12*scale},{y-20*scale} L{x+9*scale},{y} L{x-9*scale},{y} Z", pot, sw=1.6))
    return "".join(out)


def monitor_front(x, y, w=46, h=30, screen="#9cc5c9", content="chart", seed=0):
    rnd = random.Random(seed)
    out = [rect(x - 3, y + h - 1, 6, 9, "#4a4a52", sw=1.2), rect(x - 12, y + h + 7, 24, 4, "#4a4a52", sw=1.2, rx=1)]
    out.append(rect(x - w / 2, y, w, h, "#3a3a42", sw=1.6, rx=2))
    out.append(rect(x - w / 2 + 3, y + 3, w - 6, h - 6, screen, sw=0))
    if content == "chart":
        for i in range(5):
            bh = rnd.uniform(4, h - 12)
            out.append(rect(x - w / 2 + 7 + i * 7, y + h - 5 - bh, 4.5, bh, rnd.choice(["#e0a458", "#3d5a80", "#c8553d"]), sw=0))
    elif content == "three":
        for i, c in enumerate(["#3d5a80", "#4f8a5a", "#c8553d"]):
            bh = [14, 18, 11][i]
            out.append(rect(x - 12 + i * 9, y + h - 5 - bh, 6, bh, c, sw=0))
    elif content == "table":
        for i in range(4):
            out.append(line(x - w / 2 + 6, y + 8 + i * 4.5, x + w / 2 - 6, y + 8 + i * 4.5, stroke="#ffffff", sw=1.4))
    elif content == "call":
        out.append(circle(x - 8, y + 12, 4, "#e0a458", sw=0) + circle(x + 8, y + 12, 4, "#b56576", sw=0))
    return "".join(out)


def monitor_back(x, y, w=46, h=30):
    return (rect(x - 3, y + h - 1, 6, 9, "#4a4a52", sw=1.2) + rect(x - 12, y + h + 7, 24, 4, "#4a4a52", sw=1.2, rx=1)
            + rect(x - w / 2, y, w, h, "#55555e", sw=1.6, rx=3) + circle(x, y + h / 2, 3, "#45454c", sw=0.8))


def cat(x, y, s=1.0, col="#d9873a", facing=1, pose="sit"):
    st = shade(col, 0.7)
    if pose == "sleep":
        g = (ellipse(0, -7, 18, 9, col, sw=1.5) + circle(14, -9, 7.5, col, sw=1.5)
             + poly([(9, -15), (12, -21), (15, -15)], col, sw=1.2) + poly([(15, -15), (19, -20), (20, -13)], col, sw=1.2)
             + path("M-18,-4 C-26,0 -20,6 -8,3", col, sw=1.5)
             + path("M11,-9 q2,1.5 4,0 M16,-9 q1.5,1.5 3,0", sw=1) + path("M-6,-14 l2,6 M0,-15 l1,6", stroke=st, sw=1.6))
    else:
        g = (path("M-6,0 C-14,-2 -12,-22 -2,-26 C6,-28 10,-14 8,0 Z", col, sw=1.5)
             + path("M-6,-2 C-20,0 -24,-10 -18,-16", "none", sw=4.5) + path("M-6,-2 C-20,0 -24,-10 -18,-16", "none", stroke=col, sw=2.5)
             + circle(2, -30, 8, col, sw=1.5) + poly([(-4, -35), (-3, -42), (1, -37)], col, sw=1.2)
             + poly([(4, -37), (8, -42), (9, -34)], col, sw=1.2)
             + circle(0, -31, 1.2, INK, sw=0) + circle(6, -31, 1.2, INK, sw=0)
             + path("M-3,-14 l4,1 M-4,-8 l5,1", stroke=st, sw=1.6)
             + path("M8,-28 l8,-1 M8,-27 l8,2", sw=0.7))
    return f'<g transform="translate({f(x)},{f(y)}) scale({s*facing},{s})">{g}</g>'


def zzz(x, y, s=1.0):
    out = []
    for i, k in enumerate([1, 0.8, 0.62]):
        cx, cy, w = x + i * 10 * s, y - i * 11 * s, 8 * k * s
        out.append(path(f"M{cx},{cy} l{w},0 l{-w},{w} l{w},0", sw=1.6))
    return "".join(out)


def defs(seed=3):
    return f"""
<defs>
  <filter id="ink" x="-2%" y="-2%" width="104%" height="104%">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="{seed}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="2.6" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7" result="g"/>
    <feColorMatrix in="g" type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.36  0 0 0 0 0.26  0 0 0 -1.1 0.62"/>
  </filter>
  <filter id="fibers" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.012 0.08" numOctaves="2" seed="11" result="g"/>
    <feColorMatrix in="g" type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.4  0 0 0 0 0.3  0 0 0 -1.4 0.75"/>
  </filter>
  <filter id="weight" x="-10%" y="-10%" width="125%" height="125%">
    <feFlood flood-color="{INK}"/><feComposite in2="SourceAlpha" operator="in"/><feOffset dx="0.9" dy="1.1"/>
    <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <linearGradient id="vol" x1="0" y1="0" x2="1" y2="0.3">
    <stop offset="0" stop-color="#fff" stop-opacity="0.14"/><stop offset="0.35" stop-color="#fff" stop-opacity="0"/>
    <stop offset="0.62" stop-color="#000" stop-opacity="0"/><stop offset="0.62" stop-color="#000" stop-opacity="0.12"/>
    <stop offset="1" stop-color="#000" stop-opacity="0.16"/>
  </linearGradient>
  <linearGradient id="noseg" x1="0" y1="0" x2="1" y2="0.2">
    <stop offset="0.3" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.17"/>
  </linearGradient>
  <radialGradient id="softsh">
    <stop offset="0" stop-color="#000" stop-opacity="0.22"/><stop offset="0.55" stop-color="#000" stop-opacity="0.12"/>
    <stop offset="1" stop-color="#000" stop-opacity="0"/>
  </radialGradient>
  <pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="9" stroke="{INK}" stroke-width="1.1" opacity="0.45"/>
  </pattern>
</defs>"""


INK_DECOR = os.environ.get("INK_DECOR", "0") == "1"   # décor net (décision) ; INK_DECOR=1 : ancien trait tremblé


def ink_wrap(frag):
    """Applique le tremblé d'encre (#ink) au décor seulement : les personnages du nouveau générateur
    (balisés <!--toon-->…<!--/toon-->) restent nets, sans casser l'ordre de superposition."""
    if not INK_DECOR:
        return frag
    out = []
    for part in re.split(r"(<!--toon-->.*?<!--/toon-->)", frag, flags=re.S):
        if part.startswith("<!--toon-->"):
            out.append(part)
        elif part.strip():
            out.append(f'<g filter="url(#ink)">{part}</g>')
    return "".join(out)


def paper_overlay(w, h, x=0, y=0):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" filter="url(#paper)" opacity="0.4" style="mix-blend-mode:multiply"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" filter="url(#fibers)" opacity="0.12" style="mix-blend-mode:multiply"/>')


HAIRSTYLES = ["short", "short", "long", "bob", "bun", "ponytail", "afro", "bald", "receding", "spiky", "hijab"]


def rand_person(seed, **kw):
    """Personnage aléatoire mais reproductible (seed), surchargeable par mots-clés."""
    r = random.Random(seed * 7919 + 13)
    hs = kw.pop("hair", r.choice(HAIRSTYLES))
    age = kw.pop("age", 1 if r.random() < 0.25 else 0)
    hc = kw.pop("hair_color", r.choice([HAIR["gris"], HAIR["blanc"]]) if age else r.choice(list(HAIR.values())[:6] + [HAIR["auburn"]]))
    if hs == "hijab":
        hc = r.choice(["#3d5a80", "#355c4b", "#8e5572", "#c8553d", "#2f4858", "#d9b48f"])
    skirt = hs in ("long", "bob", "bun", "ponytail", "hijab") and r.random() < 0.45
    p = dict(hair=hs, hair_color=hc, skin=r.choice(SKIN), top=r.choice(CLOTH), age=age,
             legwear="skirt" if skirt else "pants", glasses=r.random() < 0.3,
             beard=hs in ("short", "bald", "receding", "spiky") and r.random() < 0.3,
             jacket=r.choice(["#2f4858", "#5c6b73", "#6b4e71", "#355c4b", "#7a6a55"]) if r.random() < 0.3 else None,
             badge="#3d5a80" if r.random() < 0.6 else None, build=r.choice([0.92, 1.0, 1.0, 1.08, 1.16]),
             height=r.choice([0.94, 0.97, 1.0, 1.03, 1.06]),
             expr=r.choice(["neutral", "smile", "smile", "talk"]))
    if p["jacket"] and r.random() < 0.4:
        p["tie"] = r.choice(["#a44a3f", "#3d5a80", "#e0a458"])
    p["body"] = body_from_build(p["build"], r) if r.random() < 0.5 else r.choice(list(BODY))
    p["head"] = r.choice(list(HEADS))
    if not p["jacket"]:
        p["outfit"] = r.choice(["shirt", "sweater", "tshirt", "cardigan"] + (["dress"] if skirt else []))
    p.update(kw)
    return Person(seed, **p)
