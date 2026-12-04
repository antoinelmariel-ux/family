"""Campus : éléments partagés par tous les blocs de l'illustration.

- Repère GLOBAL du master : chaque bloc dessine directement dans ce repère et n'en montre que son emprise
  (colonne, ligne) de BW x BH. Les pièces des bâtiments ont toutes leur origine X à OX (pignon ouest
  du bâtiment administratif) pour que plinthes, lames de parquet et dalles se raccordent.
- Objets « de raccord » (à cheval sur deux blocs) : définis ici une seule fois et appelés par chacun
  des blocs concernés ; l'assemblage découpe chaque bloc à son emprise, l'union reconstitue l'objet.
"""
import json
import math
import os
import random

from kit import *  # noqa

BW, BH = 2600, 1540            # emprise d'un bloc
S = 1.2                        # échelle des personnages dans les pièces
OX = 215                       # origine X des pièces du bâtiment administratif (face intérieure du pignon ouest)
ROOF_Y, N2_Y, N1_Y = 330, 906, 1482   # lignes de sol avant : toit, étage haut, étage bas
ADMIN_SPLIT_X = 2425           # cloison entre aile ouest (bloc 01) et aile est (bloc 02), en X pièce
ADMIN_EAST_X = 4685            # pignon est du bâtiment administratif, en X pièce
rnd = random.Random(42)
BLOCKS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blocks")


class Block:
    def __init__(self, num, col, row, title=""):
        self.num, self.col, self.row, self.title = num, col, row, title
        self.x0, self.y0 = col * BW, row * BH
        self.art, self.zones = [], {}

    def zone(self, key, kind, label, x0, y0, x1, y1):
        self.zones[key] = {"type": kind, "label": label, "bloc": f"{self.num:02d}",
                           "bbox": [round(x0), round(y0), round(x1 - x0), round(y1 - y0)]}

    def write(self):
        name = f"bloc{self.num:02d}"
        frag = "".join(self.art)
        with open(os.path.join(BLOCKS_DIR, name + ".frag.svg"), "w") as fh:
            fh.write(frag)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{self.x0} {self.y0} {BW} {BH}" width="{BW}" height="{BH}">'
               + defs(seed=5)
               + f'<clipPath id="emprise"><rect x="{self.x0}" y="{self.y0}" width="{BW}" height="{BH}"/></clipPath>'
               + f'<g clip-path="url(#emprise)">{ink_wrap(frag)}</g>'
               + paper_overlay(BW, BH, self.x0, self.y0) + "</svg>")
        with open(os.path.join(BLOCKS_DIR, name + ".svg"), "w") as fh:
            fh.write(svg)
        with open(os.path.join(BLOCKS_DIR, name + ".zones.json"), "w") as fh:
            json.dump({"bloc": f"{self.num:02d}", "titre": self.title, "colonne": self.col, "ligne": self.row,
                       "emprise": [self.x0, self.y0, BW, BH], "repere": "global (master)", "zones": self.zones},
                      fh, ensure_ascii=False, indent=2)
        print(name, "ok", len(svg) // 1024, "Ko,", len(self.zones), "zones")


# ------------------------------------------------------------------------------------------
# Mobilier (Room + coordonnées monde)
# ------------------------------------------------------------------------------------------
def desk(r, X, Z, w=170, d=80, h=68, col="#c9a27a", panel=True):
    out = r.box(X, Z, w, d, 6, col, Y=h - 6)
    if panel:
        out = r.box(X + 4, Z + 2, w - 8, 3, h - 16, shade(col, 0.88), Y=10) + out
    out = r.box(X, Z, 6, d, h - 6, shade(col, 0.8)) + r.box(X + w - 6, Z, 6, d, h - 6, shade(col, 0.8)) + out
    return out


def chair_back(x, y, col="#3c4a5a"):
    """Dossier de chaise derrière une personne assise face au spectateur (y = sol écran)."""
    return (rect(x - 20, y - 128, 40, 62, col, rx=10) + rect(x - 4, y - 66, 8, 30, "#4a4a52", sw=1.4))


def office_chair(x, y, col="#3c4a5a", facing=1):
    g = (path("M-14,-4 L14,-4 M0,-4 L0,-22", sw=3) + circle(-14, -3, 3, "#333", sw=1) + circle(14, -3, 3, "#333", sw=1)
         + rect(-18, -30, 36, 9, col, rx=4) + rect(-22, -76, 10, 50, col, rx=4))
    return f'<g transform="translate({f(x)},{f(y)}) scale({facing},1)">{g}</g>'


def table(r, X, Z, w, d, h=66, col="#e8d5b0"):
    out = ""
    for lx, lz in ((X + 8, Z + 6), (X + w - 14, Z + 6), (X + 8, Z + d - 10), (X + w - 14, Z + d - 10)):
        out = r.box(lx, lz, 6, 6, h - 5, "#6b5b4a") + out
    return out + r.box(X, Z, w, d, 5, col, Y=h - 5)


def cabinet(r, X, Z, w=60, d=40, h=150, col="#b7b0a2", drawers=4):
    out = r.box(X, Z, w, d, h, col)
    x0, y0 = r.p(X, Z)
    for i in range(drawers):
        yy = y0 - h + 6 + i * (h - 8) / drawers
        out += rect(x0 + 5, yy, w - 10, (h - 8) / drawers - 6, shade(col, 1.08), sw=1.2)
        out += rect(x0 + w / 2 - 7, yy + 6, 14, 4, "#6d675e", sw=0.8, rx=2)
    return out


def shelf(r, X, Z, w=150, h=170, col="#a77b52", seed=0):
    rr = random.Random(seed)
    out = r.box(X, Z, w, 30, h, col)
    x0, y0 = r.p(X, Z)
    levels = 4
    for i in range(levels):
        by = y0 - h + 8 + i * (h - 10) / levels
        bh = (h - 10) / levels - 8
        out += line(x0 + 4, by + bh + 4, x0 + w - 4, by + bh + 4, sw=1.4)
        bx = x0 + 7
        while bx < x0 + w - 16:
            bw = rr.uniform(8, 13)
            hh = bh * rr.uniform(0.75, 1)
            colb = rr.choice(["#3d5a80", "#c8553d", "#e0a458", "#588b8b", "#8e5572", "#4f6d3a", "#e9c46a"])
            if rr.random() < 0.12:
                out += f'<g transform="rotate(12 {f(bx)} {f(by+bh+4)})">' + rect(bx, by + bh + 4 - hh, bw, hh, colb, sw=1.1) + "</g>"
                bx += bw + 6
            else:
                out += rect(bx, by + bh + 4 - hh, bw, hh, colb, sw=1.1)
                out += circle(bx + bw / 2, by + bh - hh * 0.35 + 4, 1.8, "#f4efe6", sw=0.6)
                bx += bw + 1
    return out


def window(x, y, w, h, seed=0):
    rr = random.Random(seed)
    out = rect(x, y, w, h, "#cfe3e1", sw=2.4)
    # lointain : collines et arbres
    out += path(f"M{x},{y+h*0.72} Q{x+w*0.3},{y+h*0.55} {x+w*0.55},{y+h*0.66} T{x+w},{y+h*0.6} L{x+w},{y+h} L{x},{y+h} Z",
                "#b9cfa8", stroke="none")
    for i in range(3):
        tx = x + rr.uniform(0.1, 0.9) * w
        out += circle(tx, y + h * 0.66, rr.uniform(8, 13), "#8fae7f", sw=1.1)
    out += path(f"M{x+w*0.2},{y+h*0.25} q8,-8 16,-2 q8,-6 14,2 q-15,4 -30,0 Z", "#f7f2e8", sw=1)
    out += rect(x, y, w, h, "none", sw=2.4)
    out += line(x + w / 2, y, x + w / 2, y + h, sw=2.2) + line(x, y + h * 0.45, x + w, y + h * 0.45, sw=2)
    out += rect(x - 4, y + h, w + 8, 6, "#efe6d6", sw=1.6)
    return out


def frame_art(x, y, w, h, kind=0):
    out = rect(x, y, w, h, "#7a5a3a", sw=1.8) + rect(x + 5, y + 5, w - 10, h - 10, "#f4ecdc", sw=1)
    if kind == 0:
        out += circle(x + w * 0.4, y + h * 0.45, h * 0.2, "#e0a458", sw=1) + rect(x + w * 0.5, y + h * 0.5, w * 0.3, h * 0.3, "#3d5a80", sw=1)
    elif kind == 1:
        out += path(f"M{x+8},{y+h-10} L{x+w*0.4},{y+h*0.35} L{x+w*0.6},{y+h*0.6} L{x+w*0.75},{y+h*0.4} L{x+w-8},{y+h-10} Z", "#588b8b", sw=1)
    else:
        for i in range(3):
            out += rect(x + 10 + i * (w - 20) / 3, y + h - 12 - (i + 1) * (h - 24) / 3.5, (w - 20) / 3 - 4, (i + 1) * (h - 24) / 3.5, ["#c8553d", "#e0a458", "#4f6d3a"][i], sw=1)
    return out


def whiteboard(x, y, w=150, h=90, chart=True):
    out = rect(x, y, w, h, "#fbfaf6", sw=2.2, rx=2) + rect(x + 10, y + h, w - 20, 5, "#9a9a9a", sw=1.2)
    if chart:
        out += path(f"M{x+12},{y+h-14} L{x+40},{y+h-34} L{x+62},{y+h-28} L{x+92},{y+h-58} L{x+w-14},{y+h-64}", stroke="#3d5a80", sw=2.2)
        out += path(f"M{x+12},{y+12} L{x+12},{y+h-12} L{x+w-12},{y+h-12}", sw=1.3)
        out += circle(x + w - 30, y + 22, 7, "none", stroke="#c8553d", sw=1.8)
    return out


def clock(x, y, r=16):
    return circle(x, y, r, "#fbfaf6", sw=2) + line(x, y, x, y - r * 0.6, sw=1.8) + line(x, y, x + r * 0.45, y + 2, sw=1.8)


def pinboard(x, y, w=110, h=70, seed=0):
    rr = random.Random(seed)
    out = rect(x, y, w, h, "#c79a62", sw=2)
    for i in range(7):
        cx, cy = x + rr.uniform(6, w - 28), y + rr.uniform(6, h - 26)
        out += f'<g transform="rotate({rr.uniform(-8,8):.1f} {cx+10:.1f} {cy+10:.1f})">' + rect(cx, cy, 20, 18, rr.choice(["#f7e9a8", "#f4efe6", "#bfe0d8", "#f2c6b8"]), sw=1) + "</g>"
        out += circle(cx + 10, cy + 2, 1.8, "#c8553d", sw=0.6)
    return out


def lamp(x, y_top, y, col="#e9c46a"):
    return (line(x, y_top, x, y - 14, sw=1.3) + path(f"M{x-18},{y} Q{x},{y-26} {x+18},{y} Z", col, sw=1.6)
            + ellipse(x, y + 1, 6, 2.5, "#fff6d6", sw=1))


def cooler(x, y):
    return (rect(x - 14, y - 70, 28, 70, "#e8e4dc", sw=1.6, rx=3) + path(f"M{x-11},{y-70} L{x-11},{y-100} Q{x},{y-112} {x+11},{y-100} L{x+11},{y-70} Z", "#a8d2e6", sw=1.6)
            + rect(x - 5, y - 52, 10, 6, "#3d5a80", sw=1))


def printer(x, y, jam=False):
    out = rect(x - 34, y - 70, 68, 70, "#ddd8ce", sw=1.8, rx=3) + rect(x - 30, y - 92, 60, 24, "#c8c2b6", sw=1.6, rx=2)
    out += rect(x + 12, y - 62, 14, 8, "#5c6b73", sw=1)
    if jam:
        for i, (dx, dy, rt) in enumerate([(-10, -112, -25), (12, -126, 18), (-30, -132, -50), (24, -104, 40), (-2, -140, 8)]):
            out += f'<g transform="rotate({rt} {x+dx} {y+dy})">' + rect(x + dx - 9, y + dy - 12, 18, 24, "#fbfaf6", sw=1.2) + "</g>"
        out += path(f"M{x-40},{y-150} l-6,-6 M{x+40},{y-150} l6,-6 M{x},{y-160} l0,-8", sw=1.6)
    return out


def armchair(x, y, col="#8e5572"):
    return (rect(x - 40, y - 86, 80, 62, col, sw=1.8, rx=12) + rect(x - 46, y - 46, 92, 34, shade(col, 0.9), sw=1.8, rx=8)
            + rect(x - 52, y - 58, 16, 44, shade(col, 1.1), sw=1.8, rx=6) + rect(x + 36, y - 58, 16, 44, shade(col, 1.1), sw=1.8, rx=6)
            + line(x - 40, y - 12, x - 40, y, sw=3) + line(x + 40, y - 12, x + 40, y, sw=3))


def ladder(x, y, h=150):
    out = line(x - 22, y, x - 8, y - h, sw=3) + line(x + 22, y, x + 8, y - h, sw=3)
    for i in range(1, 5):
        t = i / 5
        out += line(x - 22 + 14 * t, y - h * t, x + 22 - 14 * t, y - h * t, sw=2.4)
    return out + rect(x - 12, y - h - 6, 24, 8, "#c8553d", sw=1.4)


def toolbox(x, y):
    return (rect(x, y - 22, 46, 22, "#c8553d", sw=1.6, rx=2) + path(f"M{x+12},{y-22} L{x+14},{y-30} L{x+32},{y-30} L{x+34},{y-22}", sw=2)
            + line(x + 4, y - 26, x + 20, y - 40, stroke="#9a9a9a", sw=3) + circle(x + 21, y - 41, 3, "none", stroke="#9a9a9a", sw=2))


def cake(x, y):
    out = rect(x - 22, y - 20, 44, 20, "#f4e3c1", sw=1.6, rx=3) + path(f"M{x-22},{y-14} q5,6 11,0 q5,6 11,0 q5,6 11,0 q5,6 11,0", "#e3a6a0", sw=1.2)
    for i in range(4):
        cx = x - 13 + i * 9
        out += rect(cx - 1.5, y - 31, 3, 11, ["#3d5a80", "#c8553d", "#4f6d3a", "#e9c46a"][i], sw=0.7)
        out += path(f"M{cx},{y-38} q3,4 0,6 q-3,-2 0,-6 Z", "#f2a23a", sw=0.8)
    return out


def balloon(x, y, col, string_len=60):
    return (path(f"M{x},{y+14} q-6,{string_len/2} 3,{string_len}", sw=1.1)
            + ellipse(x, y, 13, 16, col, sw=1.6) + path(f"M{x-2},{y+15} l2,4 l2,-4 Z", col, sw=1))


def bunting(x0, y0, x1, y1, n=11):
    out = path(f"M{x0},{y0} Q{(x0+x1)/2},{max(y0,y1)+22} {x1},{y1}", sw=1.3)
    cols = ["#c8553d", "#e9c46a", "#588b8b", "#8e5572", "#e0a458"]
    for i in range(1, n):
        t = i / n
        bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1
        by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * (max(y0, y1) + 22) + t * t * y1
        out += poly([(bx - 8, by), (bx + 8, by), (bx, by + 16)], cols[i % 5], sw=1.1)
    return out


def binder(x, y, col, w=12, h=40, rot=0):
    g = rect(x, y - h, w, h, col, sw=1.3, rx=1) + circle(x + w / 2, y - h * 0.3, 2, "#f4efe6", sw=0.6)
    return f'<g transform="rotate({rot} {x} {y})">{g}</g>' if rot else g


def stamp(x, y, col="#4f8a5a"):
    return (rect(x - 9, y - 4, 18, 6, col, sw=1.3, rx=1) + rect(x - 3, y - 16, 6, 12, "#6b4e3a", sw=1.2)
            + ellipse(x, y - 18, 6, 4, "#6b4e3a", sw=1.2))


def magnifier(x, y):
    return circle(x, y, 8, "#e6f2f2", sw=2) + line(x + 6, y + 6, x + 14, y + 14, sw=3.4)


def tray_of_cups(x, y, n=9):
    out = rect(x - 22, y, 44, 5, "#8a6a4a", sw=1.4, rx=2)
    rows = [4, 3, 2]
    yy = y
    k = 0
    for ri, cnt in enumerate(rows):
        for c in range(cnt):
            if k >= n:
                break
            cx = x - (cnt - 1) * 5.5 + c * 11 + (ri % 2) * 1.5
            out += coffee_cup(cx, yy, rnd.choice(["#f4efe6", "#e9c46a", "#bfe0d8"]))
            k += 1
        yy -= 10
    out += coffee_cup(x + 3, yy - 2, "#c8553d")  # la tasse de trop, en équilibre
    out += path(f"M{x-12},{yy-12} q3,-6 0,-10 M{x+6},{yy-14} q3,-6 0,-10", stroke="#9a9a9a", sw=1.2)
    return out


def flying_sheet(x, y, rot=20):
    g = rect(x - 14, y - 18, 28, 36, "#fbfaf6", sw=1.4)
    for i in range(4):
        g += line(x - 9, y - 6 + i * 6, x + 9 - (i % 2) * 5, y - 6 + i * 6, stroke="#9c8f7c", sw=1)
    return (f'<g transform="rotate({rot} {x} {y})">{g}</g>'
            + path(f"M{x-60},{y+10} q20,-8 40,0 M{x-70},{y+26} q24,-8 46,0 M{x+30},{y-30} q18,-6 34,2", stroke="#7a8c8c", sw=1.4))


def pigeon(x, y, facing=1):
    g = (ellipse(0, -8, 10, 6, "#a9a9b3", sw=1.3) + circle(8, -15, 4.5, "#8e8e9a", sw=1.3)
         + poly([(12, -15), (16, -14), (12, -13)], "#e0a458", sw=0.8) + circle(9, -16, 0.9, INK, sw=0)
         + line(-1, -2, -1, 1, sw=1) + line(3, -2, 3, 1, sw=1) + path("M-9,-8 L-16,-5 L-9,-5", "#8e8e9a", sw=1.1))
    return f'<g transform="translate({x},{y}) scale({facing},1)">{g}</g>'


def put(r, person, X, Z, facing=1, extra=None, key=None, s=S):
    x, y = r.p(X, Z)
    svg = person.render(x, y, facing, s)
    if extra:
        svg += extra(person.screen_hands, x, y)
    r.add(key if key is not None else Z, svg)
    return x, y, person


# ------------------------------------------------------------------------------------------
def workstation(r, X, Z, seed, w=160, facing_viewer=True, content="chart", col="#c9a27a", **kw):
    r.add(Z, desk(r, X, Z, w, 70, col=col))
    xd, yd = r.p(X, Z, 68)
    deco = monitor_back(xd + w * 0.55, yd - 66) if facing_viewer else monitor_front(xd + w * 0.55, yd - 70, content=content, seed=seed)
    rr = random.Random(seed)
    if rr.random() < 0.5:
        deco += coffee_cup(xd + 22, yd - 6, rr.choice(["#f4efe6", "#e9c46a", "#bfe0d8"]))
    if rr.random() < 0.5:
        deco += doc(xd + w - 40, yd - 26, 22, 26, rot=rr.uniform(-12, 12))
    if rr.random() < 0.35:
        deco += plant(xd + w - 14, yd - 2, 0.4, seed=seed)
    r.add(Z - 0.5, deco)
    if facing_viewer:
        px, py = r.p(X + w * 0.5, Z + 60)
        r.add(Z + 61, chair_back(px, py, rr.choice(["#3c4a5a", "#5a4a3a", "#4f6d3a"])))
        put(r, rand_person(seed, sit=True, arms=kw.pop("arms", "type"), **kw), X + w * 0.5, Z + 60, rr.choice([1, -1]))
    else:
        put(r, rand_person(seed, sit=True, back=True, arms=kw.pop("arms", "type"), **kw), X + w * 0.5, Z - 40, 1)
        r.add(Z - 41, office_chair(*r.p(X + w * 0.5, Z - 50)))


# ------------------------------------------------------------------------------------------
# Nature, ciel
# ------------------------------------------------------------------------------------------
def tree(x, y, h, seed):
    rr = random.Random(seed)
    o = path(f"M{x-14},{y} C{x-10},{y-h*0.4} {x-6},{y-h*0.6} {x-4},{y-h*0.7} L{x+6},{y-h*0.7} C{x+8},{y-h*0.5} {x+12},{y-h*0.3} {x+18},{y} Z", "#7a5a3a", sw=2)
    for i in range(16):
        a = rr.uniform(0, 6.28)
        rr_ = rr.uniform(0, h * 0.28)
        cx, cy = x + math.cos(a) * rr_ * 0.8, y - h * 0.78 + math.sin(a) * rr_
        o += circle(cx, cy, rr.uniform(h * 0.09, h * 0.15), rr.choice(["#6f9a5a", "#5f8a4a", "#7fa868", "#4f7a3e"]), sw=1.8)
    return o


def crown_tree(x, base_y, crown_y, crown_r, seed):
    """Arbre à houppier libre (tronc pouvant descendre dans le bloc du dessous)."""
    rr = random.Random(seed)
    o = path(f"M{x-22},{base_y} C{x-16},{crown_y+200} {x-10},{crown_y+80} {x-8},{crown_y} L{x+8},{crown_y} "
             f"C{x+10},{crown_y+80} {x+18},{crown_y+200} {x+26},{base_y} Z", "#7a5a3a", sw=2)
    k = crown_r / 230          # branches à l'échelle du houppier (k = 1 pour l'arbre de raccord des blocs 02 | 03)
    o += path(f"M{x},{crown_y+120*k} L{x-60*k},{crown_y+40*k} M{x+2},{crown_y+170*k} L{x+70*k},{crown_y+90*k}", stroke="#7a5a3a", sw=9 * max(k, 0.6))
    for i in range(26):
        a = rr.uniform(0, 6.28)
        d = rr.uniform(0, crown_r * 0.75)
        cx, cy = x + math.cos(a) * d, crown_y + math.sin(a) * d * 0.85
        o += circle(cx, cy, rr.uniform(crown_r * 0.25, crown_r * 0.4), rr.choice(["#6f9a5a", "#5f8a4a", "#7fa868", "#4f7a3e"]), sw=1.8)
    return o


def cloud(cx, cy, s_):
    return (f'<g transform="translate({cx},{cy}) scale({s_})">'
            + path("M-60,10 q-10,-28 22,-26 q6,-26 38,-16 q20,-18 40,4 q30,-4 26,22 q14,14 -12,18 l-100,0 q-26,-2 -14,-2 Z", "#fbf6ea", sw=1.8)
            + "</g>")


def birds(lst):
    return "".join(path(f"M{bx-8},{by} q4,-6 8,0 q4,-6 8,0", sw=1.5) for bx, by in lst)


# ------------------------------------------------------------------------------------------
# Bâtiment administratif : structure commune
# ------------------------------------------------------------------------------------------
def storey(oy, wall, floor, floor_kind, X0=0, X1=None):
    """Fond d'un étage entre X0 et X1 (X pièce) : mur du fond, face du mur gauche en X0, sol."""
    X1 = X1 if X1 is not None else ADMIN_SPLIT_X + 400
    r = Room(OX, oy, X1)
    g = []
    g.append(poly([r.p(X0, 400, 0), r.p(X1, 400, 0), r.p(X1, 400, 300), r.p(X0, 400, 300)], wall, sw=2))
    g.append(poly([r.p(X0, 0), r.p(X0, 400), r.p(X0, 400, 300), (r.p(X0, 0)[0], oy - 540)], shade(wall, 0.88), sw=2))
    g.append(poly([r.p(X0, 0), r.p(X1, 0), r.p(X1, 400), r.p(X0, 400)], floor, sw=2))
    rr = random.Random(oy * 31 + X0)
    if floor_kind == "wood":
        for i in range(1, 12):
            g.append(line(*r.p(X0, i * 34), *r.p(X1, i * 34), stroke=shade(floor, 0.85), sw=1.1))
        for i in range(int((X1 - X0) / 40)):
            Z = rr.randrange(0, 12) * 34
            X = rr.uniform(X0, X1)
            g.append(line(*r.p(X, Z), *r.p(X, Z + 34), stroke=shade(floor, 0.85), sw=1.1))
    elif floor_kind == "herringbone":
        for i in range(1, 12):
            g.append(line(*r.p(X0, i * 34), *r.p(X1, i * 34), stroke=shade(floor, 0.85), sw=1.1))
        for j in range(12):
            for X in range(int(X0), int(X1), 46):
                a = r.p(X + (j % 2) * 23, j * 34)
                b = r.p(X + (j % 2) * 23 + 23, j * 34 + 34)
                g.append(line(*a, *b, stroke=shade(floor, 0.88), sw=1))
    else:
        for i in range(int((X1 - X0) / 6)):
            X, Z = rr.uniform(X0, X1), rr.uniform(0, 400)
            x, y = r.p(X, Z)
            g.append(circle(x, y, 1.1, shade(floor, 0.88), sw=0))
    g.append(line(*r.p(X0, 400, 8), *r.p(X1, 400, 8), stroke=shade(wall, 0.7), sw=1.6))
    return r, g


def light_patch(r, X, w):
    a, b = r.p(X, 400), r.p(X + w, 400)
    c, d = r.p(X + w + 90, 120), r.p(X + 90, 120)
    return poly([a, b, c, d], "#fff8e0", stroke="none", extra='opacity="0.35"')


def roof_structure(roof, X0, X1):
    g = [poly([roof.p(X0, 0), roof.p(X1, 0), roof.p(X1, 400), roof.p(X0, 400)], "#c9bfae", sw=2)]
    for i in range(1, 10):
        g.append(line(*roof.p(X0, i * 40), *roof.p(X1, i * 40), stroke="#aa9f8e", sw=1.1))
    for X in range(90 * (int(X0) // 90 + 1), int(X1), 90):
        g.append(line(*roof.p(X, 0), *roof.p(X, 400), stroke="#aa9f8e", sw=1.1))
    g.append(roof.box(X0, 400, X1 - X0, 14, 26, "#d8cbb4"))
    for X in range(90 * math.ceil((X0 - 20) / 90) + 20, int(X1), 90):   # poteaux du garde-corps, sur le toit seulement
        x, y = roof.p(X, 400, 26)
        g.append(line(x, y, x, y - 34, sw=1.6))
    g.append(line(*roof.p(X0, 400, 60), *roof.p(X1, 400, 60), sw=2.2))
    return g


def roof_shared(roof):
    """Objets du toit à cheval sur les blocs 01 et 02."""
    x, y = roof.p(2190, 260)
    roof.add(320, roof.box(2150, 260, 330, 140, 170, "#e2d2b6") + rect(x, y - 120, 56, 120, "#8a6a4a", sw=1.8)
             + circle(x + 46, y - 60, 3, "#e9c46a", sw=1) + rect(x + 150, y - 130, 60, 40, "#cfe3e1", sw=1.8)
             + line(x + 180, y - 130, x + 180, y - 90, sw=1.4))
    x, y = roof.p(2470, 360, 170)
    roof.add(300, line(x, y, x, y - 90, sw=2.4) + path(f"M{x},{y-90} l-18,-14 M{x},{y-74} l18,-14 M{x},{y-60} l-14,-10", sw=1.6))


def slabs(x_from, x_to, levels=(ROOF_Y, N2_Y, N1_Y)):
    g = []
    for y in levels:
        g.append(rect(x_from, y, x_to - x_from, 36, "#cdbfa8", sw=2.2) + rect(x_from, y, x_to - x_from, 36, "url(#hatch)", sw=0))
    g.append(rect(x_from, BH - 22, x_to - x_from, 30, "#cdbfa8", sw=2.2))
    return g


def wall_section(x, y_top, y_bot, thick=40):
    return rect(x, y_top, thick, y_bot - y_top, "#cdbfa8", sw=2.2) + rect(x, y_top, thick, y_bot - y_top, "url(#hatch)", sw=0)


def doorway(r, X, Z0, Z1, h=210, col="#5a4632"):
    return poly([r.p(X, Z0), r.p(X, Z1), r.p(X, Z1, h), r.p(X, Z0, h)], col, sw=2)


# ------------------------------------------------------------------------------------------
# Objet de raccord blocs 02 | 03 : passerelle vitrée entre le bâtiment administratif et le centre de congrès
# ------------------------------------------------------------------------------------------
BRIDGE_X0, BRIDGE_X1 = OX + ADMIN_EAST_X + 45, 5515     # façade est de l'administratif → pignon ouest du congrès
BRIDGE_D, BRIDGE_H = 160, 260


def footbridge():
    """Renvoie (fond, devant) : on peut glisser des passants entre les deux. Sol au niveau de l'étage haut (N2_Y)."""
    x0, x1, y = BRIDGE_X0, BRIDGE_X1, N2_Y
    dx, dy = DX * BRIDGE_D, DY * BRIDGE_D
    yt = y - BRIDGE_H
    back = (poly([(x0 + dx, y - dy), (x1 + dx, y - dy), (x1 + dx, yt - dy), (x0 + dx, yt - dy)], "#e9e4d8", sw=1.6)   # paroi du fond
            + poly([(x0, y), (x1, y), (x1 + dx, y - dy), (x0 + dx, y - dy)], "#b9a98e", sw=1.6)                      # sol
            + poly([(x0, yt), (x1, yt), (x1 + dx, yt - dy), (x0 + dx, yt - dy)], "#cdbfa8", sw=2))                    # toit
    front = poly([(x0, yt), (x1, yt), (x1, y), (x0, y)], "#cfe3e1", sw=2, extra='fill-opacity="0.45"')
    for k in range(1, 6):
        xm = x0 + (x1 - x0) * k / 6
        front += line(xm, yt, xm, y, sw=1.8)
    front += line(x0, y - 70, x1, y - 70, sw=1.4)                                                                       # main courante
    front += rect(x0, y, x1 - x0, 36, "#cdbfa8", sw=2.2) + rect(x0, y, x1 - x0, 36, "url(#hatch)", sw=0)
    front += rect(x0, yt - 14, x1 - x0, 14, "#cdbfa8", sw=2)
    return back, front


# ------------------------------------------------------------------------------------------
# LE CORRUPTEUR — personnage récurrent des situations à risque (nom de code : « le Renard »)
# Invariants (jamais modifiés par un déguisement) : grand et mince, nez long et pointu,
# moustache en guidon, cheveux noirs gominés avec une mèche argentée (si visibles),
# pin's doré en tête de renard sur la poitrine.
# ------------------------------------------------------------------------------------------
FOX_HAIR = "#1f1a1c"
FOX_SKIN = "#eebf98"

DISGUISES = {
    # situation : tenue
    "fournisseur":   dict(top="#f1e3c8", jacket="#5c6b73", tie="#7a1f2b", bottom="#3b3f46"),                     # 01
    "partenaire":    dict(top="#f4efe6", jacket="#8a6a45", tie="#355c4b", bottom="#4a4036", glasses="#7a1f2b"),  # 02
    "transitaire":   dict(top="#5c6b73", vest=True, hat="cap", bottom="#2f3a4a"),                                # 03
    "delegue":       dict(top="#f4efe6", jacket="#2f4858", bowtie="#7a1f2b", bottom="#2f3a4a", glasses=True),    # 04
    "candidat":      dict(top="#9cb8b0", jacket="#4a4a52", bottom="#3b3b3b"),                                    # 05 (prestataire candidat)
    "consultant":    dict(top="#f1e3c8", jacket="#6b4e71", bottom="#2f3a4a", glasses=True),                      # 06
    "associatif":    dict(top="#7a1f2b", hat="beanie", scarf="#e9c46a", bottom="#5c6b73"),                       # 07
    "intermediaire": dict(top="#f4efe6", jacket="#22304a", tie="#c8a04a", bottom="#22304a", shades_up=True),    # 08
    "vendeur":       dict(top="#e0a458", jacket="#4a4036", bottom="#3b3f46"),                                    # 09 (fournisseur des achats fractionnés)
    "incognito":     dict(top="#b8a27a", outfit="coat", hat="fedora", bottom="#5c4a36"),                      # 10 (trench et chapeau)
}


def corrupter(disguise, arms="down", expr="sly", badge="#e07a2a", **kw):
    p = dict(hair="slick", hair_color=FOX_HAIR, skin=FOX_SKIN, nose="pointy", mustache="handlebar", streak=True, pin=True,
             body="lanky", head="long", height=1.0, shoes="#2a211c", badge=badge, arms=arms, expr=expr)
    p.update(DISGUISES[disguise])
    p.update(kw)
    return Person(9000 + list(DISGUISES).index(disguise), **p)


# ==========================================================================================
# LIGNES 2 ET 3 : bas des bâtiments, sol extérieur (repère global, raccords automatiques)
# ==========================================================================================
N0_Y = N1_Y + 576              # plancher de l'étage N0 (ligne 2)
G_Y = N0_Y + 576               # plancher du rez-de-chaussée = sol extérieur au droit des façades (Z = 0)
EXT = Room(0, G_Y, 0)          # sol extérieur : X = x écran à Z = 0 ; Z < 0 vers le spectateur
Z_WALK = (0, -90)              # trottoir le long des bâtiments
Z_PROM = (-760, -900)          # allée principale, à cheval sur les lignes 2 et 3
Z_ROAD = (-2700, -3000)        # route de service, en bas du master
GRASS, STONE, ASPHALT = "#a9c47f", "#e2d6bf", "#6b6b70"


def zy(Z):
    """Ordonnée écran d'une profondeur Z du sol extérieur."""
    return G_Y - DY * Z


def _hill(x):
    return 2110 - 38 * math.sin(x / 700) - 22 * math.sin(x / 290 + 1)


def landscape(x0, x1):
    """Arrière-plan de la ligne 2 (entre les bâtiments) : ciel, collines, rideau d'arbres, prairie.
    Fonction pure du x global : deux blocs voisins dessinent la même chose de part et d'autre de la couture."""
    o = rect(x0, BH, x1 - x0, G_Y - BH, "#d6e6e0", sw=0)
    xs = list(range(int(x0) - 40, int(x1) + 60, 20))
    o += path("M" + " L".join(f"{x},{_hill(x):.1f}" for x in xs) + f" L{xs[-1]},{G_Y} L{xs[0]},{G_Y} Z", "#b9cfa8", sw=1.6)
    for gx in range(90 * (int(x0) // 90 - 3), int(x1) + 270, 90):
        rr = random.Random(gx * 31 + 7)
        cx = gx + rr.uniform(-20, 20)
        o += circle(cx, _hill(cx) + 4, rr.uniform(24, 40), rr.choice(["#8fae7f", "#7fa868", "#9cbb88"]), sw=1.4)
    o += rect(x0, 2200, x1 - x0, G_Y - 2200, GRASS, sw=0) + line(x0, 2200, x1, 2200, stroke="#8fae6a", sw=1.2)
    return o


def _band(x0, x1, za, zb, fill, sw=1.6):
    return rect(x0, zy(za), x1 - x0, zy(zb) - zy(za), fill, sw=0) + line(x0, zy(za), x1, zy(za), sw=sw) + line(x0, zy(zb), x1, zy(zb), sw=sw)


def exterior(x0, x1, y0, y1):
    """Sol extérieur devant les bâtiments, entre les ordonnées y0 et y1 (fonction pure du repère global)."""
    y0 = max(y0, G_Y)
    o = rect(x0, y0, x1 - x0, y1 - y0, GRASS, sw=0)
    # touffes d'herbe sur une grille globale
    for cx in range(60 * (int(x0) // 60) - 60, int(x1) + 60, 60):
        for cy in range(40 * (int(y0) // 40), int(y1) + 40, 40):
            rr = random.Random(cx * 7919 + cy * 104729)
            if rr.random() < 0.5:
                tx, ty = cx + rr.uniform(0, 50), cy + rr.uniform(0, 30)
                o += path(f"M{tx-4:.1f},{ty:.1f} l3,-7 l2,6 l3,-8 l2,9", stroke="#86a862", sw=1.1)
    # trottoir le long des façades
    o += _band(x0, x1, *Z_WALK, "#d8cbb4")
    for X in range(80 * (int(x0) // 80) - 80, int(x1) + 160, 80):
        o += line(*EXT.p(X, Z_WALK[0]), *EXT.p(X, Z_WALK[1]), stroke="#b9ab92", sw=1)
    # allée principale
    o += _band(x0, x1, *Z_PROM, STONE)
    for X in range(120 * (int(x0) // 120) - 240, int(x1) + 360, 120):
        o += line(*EXT.p(X, Z_PROM[0]), *EXT.p(X, Z_PROM[1]), stroke="#c9bca3", sw=1.1)
    o += line(x0, zy((Z_PROM[0] + Z_PROM[1]) / 2), x1, zy((Z_PROM[0] + Z_PROM[1]) / 2), stroke="#c9bca3", sw=1.1)
    # route de service, bas-côté et clôture
    if y1 > zy(Z_ROAD[0]):
        o += _band(x0, x1, *Z_ROAD, ASPHALT, sw=2)
        ym = zy((Z_ROAD[0] + Z_ROAD[1]) / 2)
        for X in range(160 * (int(x0) // 160) - 160, int(x1) + 160, 160):
            o += line(X, ym, X + 80, ym, stroke="#f4f1ea", sw=3)
        for Z in (Z_ROAD[0] - 12, Z_ROAD[1] + 12):
            o += line(x0, zy(Z), x1, zy(Z), stroke="#f4f1ea", sw=2)
        yf = zy(Z_ROAD[1] - 140)
        for X in range(120 * (int(x0) // 120) - 120, int(x1) + 120, 120):
            o += line(X, yf, X, yf - 60, stroke="#7a6a55", sw=3)
        o += line(x0, yf - 50, x1, yf - 50, stroke="#7a6a55", sw=2.2) + line(x0, yf - 22, x1, yf - 22, stroke="#7a6a55", sw=2.2)
    return o


def lower_slabs(x_from, x_to):
    """Ligne 2 : fin de la dalle sous l'étage N1 (commencée dans la ligne 1), dalle N0, seuil du rez-de-chaussée."""
    g = rect(x_from, BH - 22, x_to - x_from, 30, "#cdbfa8", sw=2.2)
    for y in (N0_Y,):
        g += rect(x_from, y, x_to - x_from, 36, "#cdbfa8", sw=2.2) + rect(x_from, y, x_to - x_from, 36, "url(#hatch)", sw=0)
    g += rect(x_from, G_Y, x_to - x_from, 22, "#cdbfa8", sw=2.2) + rect(x_from, G_Y, x_to - x_from, 22, "url(#hatch)", sw=0)
    return g


def lower_gable(x):
    return wall_section(x, BH - 22, G_Y + 22, 45)


def lower_facade(gb, col="#e2cfae", glass="#bcd6d9"):
    """Face extérieure d'un pignon est (vue en biais), de la ligne 1 jusqu'au sol, avec ses fenêtres."""
    o = poly([(gb, BH - 30), (gb + 100, BH - 30), (gb + 100, G_Y - 240), (gb, G_Y)], col, sw=2.2)
    for oy in (N0_Y, G_Y):
        for z0, z1 in ((60, 170), (230, 340)):
            P = [(gb + DX * z0, oy - DY * z0 - 150), (gb + DX * z1, oy - DY * z1 - 150),
                 (gb + DX * z1, oy - DY * z1 - 380), (gb + DX * z0, oy - DY * z0 - 380)]
            o += poly(P, glass, sw=2) + line((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2, (P[2][0] + P[3][0]) / 2, (P[2][1] + P[3][1]) / 2, sw=1.6)
        o += line(gb, oy + 18, gb + 100, oy + 18 - 240, stroke="#b8a586", sw=3)
    return o


def put_ext(person, X, Z, facing=1, extra=None, s=S):
    """Personnage sur le sol extérieur : renvoie (clé de profondeur, svg)."""
    x, y = EXT.p(X, Z)
    svg = person.render(x, y, facing, s)
    if extra:
        svg += extra(person.screen_hands, x, y)
    return svg


def bench_ext(X, Z, w=120, col="#a77b52"):
    """Banc de jardin (assise + dossier), vu de face."""
    x, y = EXT.p(X, Z)
    return (rect(x - w / 2, y - 44, w, 8, col, sw=1.6) + rect(x - w / 2, y - 76, w, 18, col, sw=1.6)
            + line(x - w / 2 + 8, y - 36, x - w / 2 + 8, y, sw=2.4) + line(x + w / 2 - 8, y - 36, x + w / 2 - 8, y, sw=2.4))


def street_lamp(X, Z):
    x, y = EXT.p(X, Z)
    return (line(x, y, x, y - 230, stroke="#4a4a52", sw=4) + path(f"M{x},{y-230} q0,-20 24,-20", stroke="#4a4a52", sw=3)
            + path(f"M{x+12},{y-246} L{x+36},{y-246} L{x+30},{y-234} L{x+18},{y-234} Z", "#e9c46a", sw=1.4))


def shrub(X, Z, r=26, seed=0):
    rr = random.Random(seed)
    x, y = EXT.p(X, Z)
    return "".join(circle(x + rr.uniform(-r * 0.6, r * 0.6), y - r * 0.6 - rr.uniform(0, r * 0.5), r * rr.uniform(0.5, 0.75),
                          rr.choice(["#6f9a5a", "#5f8a4a", "#7fa868"]), sw=1.4) for _ in range(5))


# Objet de raccord blocs 06 | 10 : parvis dallé devant le hall d'accueil (de la façade à l'allée principale)
PARVIS_X = (2980, 4640)        # X du sol extérieur (x écran à Z = 0)


def parvis():
    x0, x1 = PARVIS_X
    za, zb = Z_WALK[1], Z_PROM[0]
    o = poly([EXT.p(x0, za), EXT.p(x1, za), EXT.p(x1, zb), EXT.p(x0, zb)], "#e6dcc8", sw=1.8)
    for X in range(x0 + 80, x1, 80):
        o += line(*EXT.p(X, za), *EXT.p(X, zb), stroke="#cdbf9e", sw=1)
    for Z in range(za - 60, zb, -60):
        o += line(*EXT.p(x0, Z), *EXT.p(x1, Z), stroke="#cdbf9e", sw=1)
    return o


# Personnage récurrent des gags (cherche son badge) : béret, écharpe orange, cheveux roux
REC = dict(hair="afro", hair_color=HAIR["roux"], skin=SKIN[1], top="#d9a032", bottom="#2f6b6b", scarf="#e2552b", hat="beret")


def recurrent(**kw):
    return Person(24, **dict(REC, **kw))


# Passants de l'allée principale : l'allée (y 3090–3174) est dans la ligne 3, mais les personnages et les
# réverbères montent dans la ligne 2. Objets de raccord : les blocs des deux lignes appellent promenade_life(),
# qui dessine tout ce qui touche leur emprise (fonction pure du repère global).
PROM_WALKERS = [   # (X, Z, graine, sens, options)
    (600, -830, 910, 1, dict(walk=1, outfit="tshirt", arms="down", expr="smile", badge=None, top="#e07a2a")),
    (1700, -860, 911, -1, dict(walk=1, arms="phone", expr="talk")),
    (2350, -800, 912, 1, dict(walk=1, arms="carry", expr="neutral")),
    (3400, -840, 913, -1, dict(walk=1, arms="hold_doc", expr="smile")),
    (4300, -820, 914, 1, dict(walk=1, outfit="tshirt", arms="down", expr="laugh", top="#4f8a5a", badge=None)),
    (5600, -850, 915, -1, dict(walk=1, arms="down", expr="neutral", stetho=True, badge="#4f8a5a")),
    (6500, -830, 916, 1, dict(walk=1, arms="phone", expr="talk", badge="#e07a2a")),
    (7600, -860, 917, -1, dict(walk=1, arms="carry", expr="smile")),
    (8700, -820, 918, 1, dict(walk=1, arms="down", expr="neutral", vest=True, top="#e9b23a", hat="cap", badge=None)),
    (9800, -850, 919, -1, dict(walk=1, arms="hold_doc", expr="talk")),
]


def promenade_life(E, x0, x1):
    """Réverbères (grille de 650) et passants de l'allée principale qui touchent [x0, x1]."""
    for X in range(500, 10400 + 650, 650):
        x = X + DX * Z_PROM[1]
        if x0 - 80 <= x <= x1 + 80:
            E.add(Z_PROM[1] - 10, street_lamp(X, Z_PROM[1] - 10))
    for X, Z, seed, fc, kw in PROM_WALKERS:
        x = X + DX * Z
        if x0 - 100 <= x <= x1 + 100:
            p = rand_person(seed, **kw)
            extra = None
            if kw.get("arms") == "phone":
                extra = lambda hds, x, y: rect(hds["R"][0] - 4, hds["R"][1] - 10, 8, 14, "#2e2e36", sw=1, rx=1.5)
            elif kw.get("arms") == "hold_doc":
                extra = lambda hds, x, y: doc(hds["R"][0] - 8, hds["R"][1] - 18, 20, 26)
            elif kw.get("arms") == "carry":
                extra = lambda hds, x, y: briefcase((hds["L"][0] + hds["R"][0]) / 2 - 14, hds["R"][1] - 4)
            E.add(Z, put_ext(p, X, Z, fc, extra=extra))


def road_trees(x0, x1, skip=()):
    """Alignement d'arbres le long de la route de service, côté campus (grille globale)."""
    o = ""
    for X in range(200, 10400 + 400, 400):
        rr = random.Random(X)
        x = X + DX * (Z_ROAD[0] + 90)
        if x0 - 200 <= x <= x1 + 200 and not any(a <= x <= b for a, b in skip):
            o += tree(x, zy(Z_ROAD[0] + 90), rr.uniform(240, 300), X)
    return o
