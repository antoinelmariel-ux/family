"""Kit graphique commun à tous les blocs de l'illustration « The Integrity Hunt ».

Conventions (identiques pour tous les blocs, condition pour pouvoir les fusionner) :
- Projection oblique « maison de poupée » : profondeur Z -> décalage écran (DX, -DY) par unité.
- Personnages : origine aux pieds, hauteur ~150 unités à l'échelle 1, dessinés tournés vers la droite
  puis retournés par miroir si facing = -1.
- Encre : contour INK, aplats de couleur, ombres douces, filtre de tremblé + grain papier appliqués
  au niveau du bloc.
"""
import math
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
    "reach":   {"L": [(-20, -128), (-14, -152)], "R": [(22, -128), (26, -154)]},
    "shrug":   {"L": [(-28, -96), (-32, -112)], "R": [(28, -96), (32, -112)]},
    "type":    {"L": [(-6, -80), (22, -86)], "R": [(22, -82), (36, -88)]},
    "write":   {"L": [(-4, -82), (20, -84)], "R": [(24, -86), (36, -82)]},
    "stamp":   {"L": [(-4, -82), (22, -84)], "R": [(26, -104), (34, -112)]},
    "cheer":   {"L": [(-24, -122), (-30, -142)], "R": [(24, -122), (30, -142)]},
    "hold_doc": {"L": [(-17, -84), (-18, -63)], "R": [(22, -92), (30, -104)]},
    "present": {"L": [(-6, -88), (20, -98)], "R": [(24, -92), (40, -96)]},
}


class Person:
    def __init__(self, seed=0, skin=None, hair="short", hair_color=None, top=None, bottom=None,
                 jacket=None, legwear="pants", shoes=None, glasses=False, beard=False, tie=None,
                 badge=None, arms="down", expr="neutral", look=1, back=False, sit=False, walk=0,
                 build=1.0, height=1.0, age=0, hat=None, scarf=None, wheelchair=False, sleep=False,
                 head_tilt=0, lean=0, nose="round", mustache=None, streak=False, pin=False, vest=False,
                 bowtie=None, shades_up=False):
        rnd = random.Random(seed)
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
        self.expr, self.look, self.back, self.sit, self.walk = expr, look, back, sit, walk
        self.build, self.height, self.age, self.hat, self.scarf = build, height, age, hat, scarf
        self.wheelchair, self.sleep, self.head_tilt, self.lean = wheelchair, sleep, head_tilt, lean
        self.nose, self.mustache, self.streak, self.pin, self.vest = nose, mustache, streak, pin, vest
        self.bowtie, self.shades_up = bowtie, shades_up
        self.hands = {}

    # -- pièces --------------------------------------------------------------------------------
    def _legs(self):
        b = self.build
        out = []
        if self.sit:
            hip = -48
            for dx, col in ((-5, shade(self.bottom, 0.8)), (3, self.bottom)):
                p = [(dx - 2, hip), (dx + 20, hip + 1), (dx + 21, -8)]
                if self.legwear == "skirt":
                    out.append(limb([(dx + 16, hip + 6), (dx + 21, -8)], 5.5, self.skin))
                else:
                    out.append(limb(p, 11 * b, col))
                out.append(ellipse(dx + 25, -4, 8, 4, self.shoes, sw=1.6))
            if self.legwear == "skirt":
                out.append(path(f"M-14,{hip-10} L14,{hip-10} L{18},{hip+6} L-8,{hip+8} Z", self.bottom))
            return "".join(out)
        sw_ = self.walk
        if self.legwear == "skirt":
            out.append(limb([(-5, -36), (-6 - sw_ * 6, -7)], 5.5, self.skin))
            out.append(limb([(5, -36), (6 + sw_ * 10, -7)], 5.5, self.skin))
            out.append(ellipse(-4 - sw_ * 6, -3, 7, 3.6, self.shoes, sw=1.5))
            out.append(ellipse(9 + sw_ * 10, -3, 7, 3.6, self.shoes, sw=1.5))
            out.append(path(f"M{-14*b},-64 L{14*b},-64 L{19*b},-31 L{-19*b},-31 Z", self.bottom))
        else:
            back = [(-6 * b, -62), (-7 * b - sw_ * 7, -34), (-7 * b - sw_ * 14, -7)]
            front = [(6 * b, -62), (7 * b + sw_ * 8, -34), (8 * b + sw_ * 16, -7)]
            out.append(limb(back, 11.5 * b, shade(self.bottom, 0.82)))
            out.append(ellipse(back[-1][0] + 3, -3, 8, 4, self.shoes, sw=1.5))
            out.append(limb(front, 11.5 * b, self.bottom))
            out.append(ellipse(front[-1][0] + 4, -3, 8, 4, self.shoes, sw=1.5))
        return "".join(out)

    def _torso(self, oy):
        b = self.build
        sw, hw = 17 * b, 15 * b
        belly = 3 * (b - 1) * 10
        y0, y1 = -112 + oy, -62 + oy
        col = self.jacket or self.top
        d = (f"M{-sw},{y0+6} Q{-sw-1},{y0} {-sw+6},{y0-1} L{sw-6},{y0-1} Q{sw+1},{y0} {sw},{y0+6} "
             f"Q{sw+belly},{(y0+y1)/2} {hw},{y1} L{-hw},{y1} Q{-sw-belly*0.3},{(y0+y1)/2} {-sw},{y0+6} Z")
        out = [path(d, col)]
        out.append(path(f"M{-sw+1},{y0+8} Q{-sw-belly*0.3+1},{(y0+y1)/2} {-hw+1},{y1-1} L{-hw+7},{y1-1} Q{-sw+6},{(y0+y1)/2} {-sw+5},{y0+6} Z",
                        shade(col, 0.82), stroke="none"))
        if self.back:
            return "".join(out)
        if self.jacket:
            out.append(poly([(-5, y0 - 1), (5, y0 - 1), (1, y0 + 18)], self.top, sw=1.4))
            out.append(path(f"M-5,{y0-1} L-1,{y0+24} M5,{y0-1} L2,{y0+24}", sw=1.3))
        else:
            out.append(path(f"M-5,{y0} Q0,{y0+6} 5,{y0}", sw=1.3))
        if self.tie:
            out.append(poly([(-2, y0 + 1), (2, y0 + 1), (3, y0 + 22), (0, y0 + 26), (-3, y0 + 22)], self.tie, sw=1.2))
        if self.scarf:
            out.append(path(f"M-9,{y0} Q0,{y0+8} 9,{y0} L8,{y0+4} Q0,{y0+12} -8,{y0+4} Z", self.scarf, sw=1.4))
            out.append(limb([(4, y0 + 5), (7, y0 + 26)], 5, self.scarf))
        if self.vest:
            for sg in (-1, 1):
                pv = [(sg * (sw - 0.5), y0 + 6), (sg * 5, y0), (sg * 4, y1), (sg * (hw - 0.5), y1)]
                out.append(poly(pv, "#d6df3c", sw=1.4))
                out.append(line(sg * (sw - 1), y0 + 30, sg * 5, y0 + 30, stroke="#f4f4f0", sw=3))
                out.append(line(sg * (sw - 0.5), y0 + 38, sg * 4.5, y0 + 38, stroke="#f4f4f0", sw=3))
        if self.bowtie:
            out.append(poly([(0, y0 + 2), (-6, y0 - 1), (-6, y0 + 5)], self.bowtie, sw=1.1)
                       + poly([(0, y0 + 2), (6, y0 - 1), (6, y0 + 5)], self.bowtie, sw=1.1) + circle(0, y0 + 2, 1.6, self.bowtie, sw=0.8))
        if self.pin:
            px_, py_ = 10 * b, y0 + 13
            out.append(poly([(px_ - 3.5, py_), (px_ + 3.5, py_), (px_, py_ + 5.5)], "#d4a537", sw=0.9)
                       + poly([(px_ - 3.5, py_), (px_ - 3, py_ - 3.5), (px_ - 1.2, py_)], "#d4a537", sw=0.8)
                       + poly([(px_ + 1.2, py_), (px_ + 3, py_ - 3.5), (px_ + 3.5, py_)], "#d4a537", sw=0.8))
        if self.badge:
            out.append(path(f"M-6,{y0} L2,{y0+26} L8,{y0}", stroke=self.badge, sw=1.4))
            out.append(rect(-2, y0 + 25, 9, 11, "#fbf6ec", sw=1.2, rx=1))
            out.append(rect(-2, y0 + 25, 9, 4, self.badge, sw=0, rx=1))
        return "".join(out)

    def _arm_pts(self, side, oy):
        b = self.build
        sx = (-13 if side == "L" else 13) * b
        e, h = self.arms[side]
        return [(sx, -105 + oy), (e[0], e[1] + oy), (h[0], h[1] + oy)]

    def _arm(self, side, oy):
        p = self._arm_pts(side, oy)
        col = self.jacket or self.top
        if side == "L":
            col = shade(col, 0.85)
        self.hands[side] = p[-1]
        return limb(p, 8.5 * self.build, col) + circle(p[-1][0], p[-1][1], 4.6, self.skin, sw=1.5)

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
        if not self.back:
            out.append(ellipse(hx - 10, hy + 1, 3.2, 4.6, self.skin, sw=1.5))
        out.append(ellipse(hx, hy, 13.5, 15.5, self.skin if h != "hijab" else self.skin, sw=1.8))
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
        if self.shades_up:
            out.append(ellipse(hx + 1, hy - 12, 4.8, 3, "#22242a", sw=1) + ellipse(hx + 10, hy - 12.5, 4.5, 3, "#22242a", sw=1)
                       + line(hx + 5.5, hy - 12.5, hx + 6, hy - 12.5, sw=1.2))
        tilt = self.head_tilt
        g = "".join(out)
        tr = f' transform="rotate({tilt} {hx} {hy+12})"' if tilt else ""
        if self.look == -1:
            tr = f' transform="translate({2*hx},0) scale(-1,1){(" rotate(%s %s %s)" % (tilt, hx, hy+12)) if tilt else ""}"'
        return f"<g{tr}>{g}</g>"

    def _face(self, out, hx, hy):
        ex1, ex2, ey = hx + 1, hx + 9, hy - 1
        if self.sleep or self.expr == "sleep":
            out.append(path(f"M{ex1-2},{ey} Q{ex1},{ey+2} {ex1+2},{ey} M{ex2-2},{ey} Q{ex2},{ey+2} {ex2+2},{ey}", sw=1.3))
        else:
            out.append(circle(ex1, ey, 1.7, INK, sw=0))
            out.append(circle(ex2, ey, 1.6, INK, sw=0))
            if self.expr in ("worried", "surprised"):
                out.append(path(f"M{ex1-3},{ey-6} L{ex1+2},{ey-7} M{ex2-2},{ey-7} L{ex2+3},{ey-5}", sw=1.3))
            elif self.expr == "sly":
                out.append(path(f"M{ex1-3},{ey-4} L{ex1+3},{ey-5} M{ex2-3},{ey-5} L{ex2+3},{ey-6}", sw=1.4))
            else:
                out.append(path(f"M{ex1-3},{ey-5} Q{ex1},{ey-7} {ex1+3},{ey-5} M{ex2-2},{ey-5} Q{ex2+1},{ey-7} {ex2+3},{ey-5}", sw=1.1))
        if self.age:
            out.append(path(f"M{ex2+4},{ey+1} l3,1 M{ex2+4},{ey+3} l3,0", sw=0.9))
            out.append(path(f"M{hx+3},{hy+6} q3,2 6,0", sw=0.9))
        # nez
        if self.nose == "pointy":
            out.append(path(f"M{hx+11},{hy-4} L{hx+22},{hy+4} L{hx+12},{hy+6}", self.skin, sw=1.4))
        else:
            out.append(path(f"M{hx+12},{hy-1} Q{hx+17},{hy+5} {hx+12},{hy+6}", self.skin, sw=1.4))
        mx, my = hx + 7, hy + 9
        if self.expr in ("smile", "laugh"):
            out.append(path(f"M{mx-4},{my-1} Q{mx},{my+4} {mx+4},{my-1}", "#8a3b2e" if self.expr == "laugh" else "none", sw=1.4))
        elif self.expr in ("surprised", "o", "talk"):
            out.append(ellipse(mx, my, 2.2, 2.6 if self.expr != "talk" else 1.8, "#6e2b22", sw=1.2))
        elif self.expr == "worried":
            out.append(path(f"M{mx-4},{my+1} Q{mx},{my-2} {mx+4},{my+1}", sw=1.4))
        elif self.expr == "sly":
            out.append(path(f"M{mx-4},{my} Q{mx+1},{my+2} {mx+4},{my-2}", sw=1.4))
        else:
            out.append(path(f"M{mx-3},{my} L{mx+3},{my}", sw=1.4))
        out.append(circle(hx + 10, hy + 5, 2.6, "#e0745a", sw=0, extra='opacity="0.25"'))
        if self.mustache == "handlebar":
            mc = self.hair_color if self.hair_color not in ("#e6dfd2",) else INK
            out.append(path(f"M{hx+11},{hy+6.5} C{hx+8},{hy+8.5} {hx+4},{hy+8} {hx+2},{hy+4} C{hx+4},{hy+6} {hx+7},{hy+6} {hx+11},{hy+5.5} Z", mc, sw=1)
                       + path(f"M{hx+11},{hy+6.5} C{hx+14},{hy+8.5} {hx+18},{hy+7.5} {hx+19},{hy+3} C{hx+17},{hy+5.5} {hx+14},{hy+6} {hx+11},{hy+5.5} Z", mc, sw=1))
        if self.beard:
            out.append(path(f"M{hx-9},{hy+4} C{hx-8},{hy+18} {hx+8},{hy+20} {hx+14},{hy+8} "
                            f"C{hx+10},{hy+12} {hx+4},{hy+12} {hx+2},{hy+9} C{hx-2},{hy+11} {hx-6},{hy+9} {hx-9},{hy+4} Z",
                            self.hair_color, sw=1.4))
        if self.glasses:
            gc = self.glasses if isinstance(self.glasses, str) else INK
            out.append(circle(ex1, ey, 4, "#ffffff", stroke=gc, sw=1.3, extra='fill-opacity="0.25"'))
            out.append(circle(ex2, ey, 3.8, "#ffffff", stroke=gc, sw=1.3, extra='fill-opacity="0.25"'))
            out.append(path(f"M{ex1+4},{ey} L{ex2-4},{ey} M{ex1-4},{ey} L{hx-9},{ey-1}", stroke=gc, sw=1.2))

    def render(self, x, y, facing=1, s=1.0):
        s = s * self.height
        oy = 14 if self.sit else 0
        parts = []
        if not self.sit:
            parts.append(ellipse(0, 0, 22, 5, INK, sw=0, extra='opacity="0.13"'))
        if self.wheelchair:
            parts.append(circle(-6, -24, 23, "none", sw=3.2))
            parts.append(circle(-6, -24, 19, "none", stroke="#8a8a8a", sw=1.2))
            parts.append(circle(22, -6, 6, "#3c3c46", sw=1.5))
            parts.append(path("M-22,-50 L-22,-88 M-22,-50 L18,-50 L22,-10", sw=3.2))
        body = [self._legs(), ]
        order_back = "L"
        arm_back = self._arm(order_back, oy)
        torso = self._torso(oy)
        arm_front = self._arm("R", oy)
        head = self._head(oy)
        if self.back:
            content = "".join(body) + arm_back + torso + arm_front + head
            # vu de dos : bras dessinés derrière le torse
            content = "".join(body) + arm_back + arm_front + torso + head
        else:
            content = "".join(body) + arm_back + torso + head + arm_front
        parts.append(content)
        lean = f" rotate({self.lean} 0 0)" if self.lean else ""
        g = f'<g transform="translate({f(x)},{f(y)}) scale({f(s*facing)},{f(s)}){lean}">{"".join(parts)}</g>'
        # mains en coordonnées écran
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
  <pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="9" stroke="{INK}" stroke-width="1.1" opacity="0.45"/>
  </pattern>
</defs>"""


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
    p.update(kw)
    return Person(seed, **p)
