"""Accessoires des blocs des lignes 2 et 3 (coordonnées écran). Aucun texte, sauf des montants en chiffres."""
import math
import random

from kit import *  # noqa
from campus import FOX_SKIN, FOX_HAIR


def amount(x, y, txt, size=11, col=INK, anchor="middle"):
    """Montant en chiffres (sans séparateur de milliers, cf. PLAN §4.3)."""
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="Georgia,serif" font-size="{size}" font-weight="bold" '
            f'text-anchor="{anchor}" fill="{col}">{txt}</text>')


def tiny_head(cx, cy, r, skin, hair, fox=False):
    """Petite tête de photo (r ≈ 5) ; fox=True : les invariants du corrupteur (moustache en guidon, nez pointu, mèche)."""
    o = circle(cx, cy, r, skin, sw=0.9)
    o += path(f"M{cx-r},{cy-1} q{r*0.2},{-r*1.3} {r},{-r} q{r*0.8},{-0.3*r} {r},{r*0.9} q{-r*0.6},{-r*0.7} {-r*1.6},{-r*0.2} Z",
              hair, sw=0.8)
    o += circle(cx - r * 0.35, cy, 0.7, INK, sw=0) + circle(cx + r * 0.35, cy, 0.7, INK, sw=0)
    if fox:
        o += path(f"M{cx-r*0.1},{cy-r*0.55} q{r*0.4},{-0.15*r} {r*0.5},{-0.3*r}", stroke="#cfd2d4", sw=1)
        o += path(f"M{cx},{cy+r*0.1} l{r*0.55},{r*0.35} l{-r*0.55},{r*0.05}", skin, sw=0.7)
        o += path(f"M{cx-r*0.7},{cy+r*0.35} q{r*0.35},{r*0.45} {r*0.7},{r*0.1} q{r*0.35},{r*0.35} {r*0.7},{-r*0.1}", stroke=INK, sw=1.2)
    else:
        o += path(f"M{cx-r*0.35},{cy+r*0.45} q{r*0.35},{r*0.3} {r*0.7},0", stroke=INK, sw=0.7)
    return o


def holiday_photo(x, y, w=48, h=46, a=("#eebf98", "#7b4a2a"), fox=True, b=None, frame=True):
    """Photo de vacances (plage, palmier, soleil) : deux têtes côte à côte. fox=True : la seconde est le corrupteur.
    b = (peau, cheveux) de la seconde tête quand ce n'est pas lui."""
    o = rect(x, y, w, h, "#fbfaf6", sw=1.3, rx=1) if frame else ""
    m = 3 if frame else 0
    ix, iy, iw, ih = x + m, y + m, w - 2 * m, h - (4 * m if frame else 0)
    o += rect(ix, iy, iw, ih * 0.55, "#9fd0e6", sw=0) + rect(ix, iy + ih * 0.55, iw, ih * 0.18, "#4f9fc0", sw=0)
    o += rect(ix, iy + ih * 0.73, iw, ih * 0.27, "#f0d9a0", sw=0)
    o += circle(ix + iw - 7, iy + 7, 4, "#f4c542", sw=0.8)
    px, py = ix + 6, iy + ih
    o += path(f"M{px},{py} q3,{-ih*0.4} 1,{-ih*0.75}", stroke="#7a5a3a", sw=1.8)
    tx, ty = px + 1, py - ih * 0.75
    for dx, dy in ((-7, 3), (7, 2), (-4, -4), (5, -4), (0, 5)):
        o += path(f"M{tx},{ty} q{dx*0.5},{dy-3} {dx},{dy}", stroke="#4f8a4a", sw=1.6)
    r = max(3.5, iw * 0.11)
    o += path(f"M{ix+iw*0.34},{iy+ih} q{r*0.2},{-r*1.6} {r*1.2},{-r*1.7} q{r},0 {r*1.2},{r*1.7} Z", "#e07a2a", sw=0.8)
    o += path(f"M{ix+iw*0.62},{iy+ih} q{r*0.2},{-r*1.6} {r*1.2},{-r*1.7} q{r},0 {r*1.2},{r*1.7} Z", "#3d5a80", sw=0.8)
    o += tiny_head(ix + iw * 0.34 + r * 0.8, iy + ih - r * 2.6, r, a[0], a[1])
    bs, bh = (FOX_SKIN, FOX_HAIR) if fox else (b or ("#c48c5f", "#2b1d14"))
    o += tiny_head(ix + iw * 0.62 + r * 0.8, iy + ih - r * 2.7, r, bs, bh, fox=fox)
    if frame:
        o += rect(x, y, w, h, "none", sw=1.3, rx=1)
    return o


def phone(x, y, w=8, h=14, screen="#9cc5c9"):
    return rect(x, y, w, h, "#2e2e36", sw=1, rx=1.5) + rect(x + 1.2, y + 1.6, w - 2.4, h - 3.6, screen, sw=0)


def tablet_photo(x, y, w=40, h=30, **kw):
    """Tablette tenue à l'horizontale, écran tourné vers le spectateur, qui montre une photo de vacances."""
    return rect(x, y, w, h, "#2e2e36", sw=1.3, rx=3) + holiday_photo(x + 3, y + 3, w - 6, h - 6, frame=False, **kw)


def tablet_speech(x, y, w=46, h=34):
    """Tablette, écran tourné vers le spectateur : vidéo d'une prise de parole du corrupteur (pupitre, micro),
    avec une bulle « cœur + fiole » : il vient de parler en faveur du laboratoire."""
    o = rect(x, y, w, h, "#2e2e36", sw=1.3, rx=3)
    ix, iy, iw, ih = x + 3, y + 3, w - 6, h - 6
    o += rect(ix, iy, iw, ih, "#e8eef2", sw=0)
    r = ih * 0.16
    hx, hy = ix + iw * 0.3, iy + ih * 0.5
    o += path(f"M{hx-r*1.6},{iy+ih} q0,{-r*2.2} {r*1.6},{-r*2.2} q{r*1.6},0 {r*1.6},{r*2.2} Z", "#3a3a42", sw=0.7)  # épaules
    o += tiny_head(hx, hy, r, FOX_SKIN, FOX_HAIR, fox=True)
    o += path(f"M{hx-r*1.3},{iy+ih} l{r*0.4},{-r*1.7} l{r*1.8},0 l{r*0.4},{r*1.7} Z", "#8a6a4a", sw=0.8)            # pupitre
    o += line(hx + r * 0.4, iy + ih - r * 1.7, hx + r * 0.9, hy + r * 1.3, stroke=INK, sw=0.8) + circle(hx + r * 0.95, hy + r * 1.2, 1.1, INK, sw=0)
    bx, by, bw, bh = ix + iw * 0.55, iy + 2, iw * 0.42, ih * 0.5                                                      # bulle
    o += rect(bx, by, bw, bh, "#ffffff", sw=0.8, rx=3) + path(f"M{bx+4},{by+bh} l-3,4 l7,-4 Z", "#ffffff", sw=0.8)
    cx, cy, k = bx + bw * 0.3, by + bh * 0.52, bh * 0.16
    o += path(f"M{cx},{cy+k*1.6} l{-k*1.5},{-k*1.5} a{k*0.75},{k*0.75} 0 0 1 {k*1.5},{-k*1.1} a{k*0.75},{k*0.75} 0 0 1 {k*1.5},{k*1.1} Z",
              "#e10943", sw=0.6)                                                                                       # cœur
    fx, fy = bx + bw * 0.72, by + bh * 0.25
    o += path(f"M{fx-1},{fy} l0,{bh*0.2} l{-bh*0.15},{bh*0.3} l{bh*0.3+2},0 l{-bh*0.15},{-bh*0.3} l0,{-bh*0.2} Z", "#9fd0e6", sw=0.6)  # fiole
    return o + rect(x, y, w, h, "none", sw=1.3, rx=3)


def scissors(x, y, s=1.0, ang=0, col="#c8553d"):
    g = (path("M0,0 L30,-6 L31,-4 L3,2 Z", "#d5dadf", sw=1.1) + path("M0,0 L30,6 L31,4 L3,-2 Z", "#c3c9cf", sw=1.1)
         + ellipse(-9, -6, 7, 4.5, "none", stroke=col, sw=3) + ellipse(-9, 6, 7, 4.5, "none", stroke=col, sw=3)
         + circle(1, 0, 1.6, "#8a8f96", sw=0.6))
    return f'<g transform="translate({f(x)},{f(y)}) rotate({ang}) scale({s})">{g}</g>'


def request_form(x, y, w=32, h=40, txt="19000 €", logo=("sq", "#e0a458"), rot=0):
    """Demande d'achat : logo du vendeur, lignes, montant en gras."""
    g = doc(x, y, w, h, logo, lines=3) + amount(x + w / 2, y + h - 5, txt, size=7)
    return f'<g transform="rotate({rot} {f(x + w / 2)} {f(y + h / 2)})">{g}</g>' if rot else g


def threshold_memo(x, y, w=54, h=44):
    """Note de procédure : au-delà de 20000 €, deux signatures (deux paraphes)."""
    return (rect(x, y, w, h, "#fff7d6", sw=1.4) + circle(x + w / 2, y + 3, 3, "#c8553d", sw=0.8)
            + amount(x + w / 2, y + 17, "≥ 20000 €", size=8)
            + path(f"M{x+6},{y+32} q4,-8 8,0 q3,6 6,-2 l4,3", stroke="#3d5a80", sw=1.2)
            + path(f"M{x+w/2+4},{y+32} q4,-8 8,0 q3,6 6,-2 l4,3", stroke="#3d5a80", sw=1.2)
            + line(x + 5, y + 36, x + w / 2 - 4, y + 36, stroke="#9c8f7c", sw=0.8)
            + line(x + w / 2 + 3, y + 36, x + w - 5, y + 36, stroke="#9c8f7c", sw=0.8))


def watering_can(x, y, s=1.0, col="#4f8a5a", drops=True, ang=0):
    g = (path("M-10,-14 L10,-14 L12,0 L-12,0 Z", col, sw=1.3) + path("M10,-6 L26,-18 L28,-15 L12,-2", col, sw=1.2)
         + path("M-8,-14 q8,-12 16,0", stroke=INK, sw=1.6))
    if drops:
        g += "".join(path(f"M{30+i*5},{-12+i*7} q1.5,3 0,4 q-1.5,-1 0,-4 Z", "#6fb7d6", sw=0.6) for i in range(3))
    return f'<g transform="translate({f(x)},{f(y)}) rotate({ang}) scale({s})">{g}</g>'


def painted_plant(x, y, w=70, h=90):
    """Affiche encadrée représentant une plante en pot (trompe-l'œil)."""
    return (rect(x, y, w, h, "#8a6a4a", sw=1.8) + rect(x + 5, y + 5, w - 10, h - 10, "#f3ead6", sw=1.1)
            + plant(x + w / 2, y + h - 12, 0.95, pot="#c8553d", seed=77)
            + line(x + 8, y + h - 12, x + w - 8, y + h - 12, stroke="#cdbf9e", sw=1))


def pigeonholes(r, X, Z, w=150, h=170, cols=5, rows=6, seed=0):
    """Casiers à courrier contre le mur."""
    rr = random.Random(seed)
    o = r.box(X, Z, w, 34, h, "#c9a27a")
    for i in range(1, cols):
        o += line(*r.p(X + i * w / cols, Z, 6), *r.p(X + i * w / cols, Z, h - 6), stroke="#7a5a3a", sw=1.2)
    for j in range(1, rows):
        o += line(*r.p(X, Z, j * h / rows), *r.p(X + w, Z, j * h / rows), stroke="#7a5a3a", sw=1.2)
    for i in range(cols):
        for j in range(rows):
            if rr.random() < 0.55:
                x, y = r.p(X + i * w / cols + 5, Z, j * h / rows + 3)
                o += rect(x, y - 12, w / cols - 10, 10, rr.choice(["#fbf7ee", "#e6d9bf", "#f3d6a8"]), sw=0.9)
    return o


def mail_cart(x, y):
    return (rect(x - 30, y - 50, 60, 36, "#5c6b73", sw=1.6, rx=2) + line(x - 30, y - 38, x + 30, y - 38, stroke="#3e4a52", sw=1)
            + "".join(rect(x - 24 + i * 12, y - 62, 10, 14, c, sw=0.9) for i, c in enumerate(("#fbf7ee", "#e6d9bf", "#f3d6a8", "#fbf7ee")))
            + path(f"M{x+30},{y-50} l12,-22", stroke=INK, sw=2) + circle(x - 20, y - 6, 6, "#3a3a42", sw=1.2)
            + circle(x + 20, y - 6, 6, "#3a3a42", sw=1.2))


def screen_slide(x, y, w=200, h=110, logo="#a37a45"):
    """Écran mural avec une diapositive : logo, courbe montante, puces."""
    return (rect(x, y, w, h, "#2e2e36", sw=1.8, rx=3) + rect(x + 6, y + 6, w - 12, h - 12, "#f4f1ea", sw=0)
            + poly([(x + 18, y + 34), (x + 36, y + 34), (x + 27, y + 18)], logo, sw=1)
            + path(f"M{x+60},{y+h-22} l30,-14 l26,6 l40,-34", stroke="#4f8a5a", sw=3)
            + "".join(circle(x + 20, y + 52 + k * 14, 2.4, "#9c8f7c", sw=0) + line(x + 28, y + 52 + k * 14, x + 52, y + 52 + k * 14, stroke="#9c8f7c", sw=1.3)
                      for k in range(3)))


def big_cheque(x, y, w=110, h=48, txt="20000 €"):
    """Chèque géant : bandeau, montant, signature."""
    return (rect(x, y, w, h, "#f2f7e6", sw=1.8, rx=3) + rect(x, y, w, 10, "#4f8a5a", sw=0) + rect(x, y, w, h, "none", sw=1.8, rx=3)
            + amount(x + w * 0.62, y + 30, txt, size=13)
            + path(f"M{x+w*0.55},{y+h-8} q5,-8 10,0 q4,6 8,-2 l6,2", stroke="#3d5a80", sw=1.2)
            + line(x + 8, y + 22, x + w * 0.35, y + 22, stroke="#9c8f7c", sw=1) + line(x + 8, y + 30, x + w * 0.3, y + 30, stroke="#9c8f7c", sw=1))


def purchase_order(x, y, w=30, h=38, col="#e0a458", rot=0):
    """Bon de commande (logo de l'entreprise, lignes de quantités, signature)."""
    g = (rect(x, y, w, h, "#fbf7ee", sw=1.3, rx=1) + rect(x, y, w, 8, col, sw=0) + rect(x, y, w, h, "none", sw=1.3, rx=1)
         + "".join(line(x + 4, y + 13 + k * 5, x + w - 4, y + 13 + k * 5, stroke="#9c8f7c", sw=0.9) for k in range(4))
         + path(f"M{x+w-16},{y+h-6} q3,-5 6,0 q3,4 5,-1", stroke="#3d5a80", sw=1))
    return f'<g transform="rotate({rot} {f(x + w / 2)} {f(y + h / 2)})">{g}</g>' if rot else g


def trophy(x, y, s=1.0):
    g = (path("M-10,-34 L10,-34 Q10,-16 0,-12 Q-10,-16 -10,-34 Z", "#e9c46a", sw=1.3)
         + path("M-10,-30 q-8,0 -6,8 q2,4 8,2 M10,-30 q8,0 6,8 q-2,4 -8,2", stroke=INK, sw=1.3)
         + rect(-2, -12, 4, 6, "#d4a537", sw=1) + rect(-8, -6, 16, 6, "#7a5a3a", sw=1.2))
    return f'<g transform="translate({f(x)},{f(y)}) scale({s})">{g}</g>'


def parcel(x, y, w=26, h=18, col="#c9a06a", tape=True, arrows=None):
    """Carton vu de face ; arrows = 'up' ou 'down' : pictogramme « haut » (deux flèches)."""
    o = (poly([(x, y), (x + w, y), (x + w + 6, y - 5), (x + 6, y - 5)], shade(col, 1.15), sw=1.2)
         + poly([(x + w, y), (x + w + 6, y - 5), (x + w + 6, y + h - 5), (x + w, y + h)], shade(col, 0.82), sw=1.2)
         + rect(x, y, w, h, col, sw=1.4))
    if tape:
        o += rect(x + w / 2 - 2.5, y, 5, h, "#e8d9b4", sw=0)
    if arrows:
        d = -1 if arrows == "up" else 1
        for k in (-4, 4):
            ax, ay = x + w * 0.28 + k, y + h / 2
            o += line(ax, ay - 4 * d, ax, ay + 4 * d, stroke=INK, sw=1.1) + path(f"M{ax-2.5},{ay-1.5*d} L{ax},{ay-4.5*d} L{ax+2.5},{ay-1.5*d}", stroke=INK, sw=1.1)
    return o


def banknotes(x, y, n=4, ang=-10, s=1.0):
    g = "".join(rect(i * 2.2, -i * 2.6, 26, 13, "#9cc08a", sw=1, rx=1) + circle(13 + i * 2.2, 6.5 - i * 2.6, 3.4, "#d8ecc8", sw=0.7)
                for i in range(n))
    return f'<g transform="translate({f(x)},{f(y)}) rotate({ang}) scale({s})">{g}</g>'


def envelope(x, y, w=26, h=17, col="#f3e6c4", rot=0, thick=False):
    g = rect(x, y, w, h, col, sw=1.3, rx=1) + path(f"M{x},{y} L{x+w/2},{y+h*0.55} L{x+w},{y}", stroke=INK, sw=1.1)
    if thick:
        g += path(f"M{x+2},{y+h} q{w/2-2},5 {w-4},0", stroke=INK, sw=1)
    return f'<g transform="rotate({rot} {f(x + w / 2)} {f(y + h / 2)})">{g}</g>' if rot else g


def customs_stamp_picto(x, y, s=1.0, col="#a4303a"):
    """Pictogramme « douane » : tampon rond avec une barrière levée."""
    g = (circle(0, 0, 12, "none", stroke=col, sw=2) + circle(0, 0, 9, "none", stroke=col, sw=0.9)
         + line(-6, 5, -6, -4, stroke=col, sw=1.6) + line(-6, -2, 7, -7, stroke=col, sw=2) + line(-8, 5, 8, 5, stroke=col, sw=1.4))
    return f'<g transform="translate({f(x)},{f(y)}) scale({s})">{g}</g>'


def pizza_box(x, y, w=34, h=8):
    return (rect(x, y, w, h, "#f0e2c2", sw=1.3) + poly([(x, y), (x + w, y), (x + w + 5, y - 4), (x + 5, y - 4)], "#e8d6ae", sw=1.1)
            + circle(x + w / 2 + 2, y - 2, 2.4, "#c8553d", sw=0.6))


def pallet(x, y, w=110, h=12, col="#c9a06a"):
    o = rect(x, y - h, w, h * 0.35, col, sw=1.3) + rect(x, y - h * 0.3, w, h * 0.3, col, sw=1.3)
    for k in range(4):
        bx = x + k * (w - 14) / 3
        o += rect(bx, y - h * 0.65, 14, h * 0.35, shade(col, 0.8), sw=1)
    return o


def forklift(x, y, facing=1, fork_h=10, col="#e9b23a", driver=""):
    """Chariot élévateur vu de profil (x, y : point au sol sous le mât) ; driver : svg du conducteur dessiné dans la cabine."""
    k = facing
    def P(px, py):
        return f"{f(x + k * px)},{f(y + py)}"
    o = (f'<path d="M{P(-10,-14)} L{P(-10,-60)} L{P(-58,-60)} L{P(-74,-40)} L{P(-80,-14)} Z" fill="{col}" stroke="{INK}" stroke-width="1.8"/>'
         + f'<path d="M{P(-20,-60)} L{P(-24,-120)} L{P(-66,-120)} L{P(-66,-60)}" fill="none" stroke="{INK}" stroke-width="2.4"/>'
         + f'<path d="M{P(-70,-60)} L{P(-74,-96)} L{P(-88,-96)} L{P(-86,-44)} Z" fill="{shade(col, 0.8)}" stroke="{INK}" stroke-width="1.6"/>')
    o += driver
    o += (f'<path d="M{P(-6,-4)} L{P(-6,-150)}" stroke="#4a4a52" stroke-width="5" fill="none"/>'
          + f'<path d="M{P(2,-4)} L{P(2,-150)}" stroke="#4a4a52" stroke-width="3" fill="none"/>'
          + f'<path d="M{P(0,-fork_h)} L{P(56,-fork_h)} L{P(56,-fork_h-4)} L{P(4,-fork_h-4)} L{P(4,-fork_h-30)} L{P(0,-fork_h-30)} Z" fill="#6b6b70" stroke="{INK}" stroke-width="1.3"/>'
          + circle(x + k * -22, y - 12, 12, "#3a3a42", sw=1.6) + circle(x + k * -22, y - 12, 4, "#9c9ca4", sw=1)
          + circle(x + k * -66, y - 12, 12, "#3a3a42", sw=1.6) + circle(x + k * -66, y - 12, 4, "#9c9ca4", sw=1))
    return o


def rack(r, X, Z, w=300, levels=4, h=320, seed=0, cols=("#c9a06a", "#d8b07a", "#a37a45")):
    """Rayonnage à palettes (montants orange, lisses bleues) chargé de cartons."""
    rr = random.Random(seed)
    o = ""
    for Xp in (X, X + w):
        o += r.box(Xp, Z, 8, 60, h, "#e07a2a")
    for j in range(levels):
        Y = 10 + j * h / levels
        o += r.box(X, Z, w, 60, 7, "#3d5a80", Y=Y)
        if j < levels:
            nx = 3
            for i in range(nx):
                if rr.random() < 0.85:
                    bw = (w - 30) / nx
                    bx = X + 10 + i * (bw + 5)
                    o += r.box(bx, Z + 10, bw - 6, 40, rr.uniform(38, h / levels - 20), rr.choice(cols), Y=Y + 7)
    return o


def toque(p, col="#fbfaf6"):
    """Toque de cuisinier posée sur la tête d'un personnage déjà dessiné (utilise head_at)."""
    ax, ay = p.head_at(18, 18)
    bx, by = p.head_at(74, 18)
    w = abs(bx - ax)
    h = w * 0.32
    cx = (ax + bx) / 2
    top = min(ay, by) - h
    return (ellipse(cx, top - w * 0.3, w * 0.62, w * 0.42, col, sw=1.5)
            + poly([(ax, ay), (bx, by), (bx, top), (ax, top)], col, sw=1.5)
            + line(cx - w * 0.15, top, cx - w * 0.2, top - w * 0.35, stroke="#d9d4c8", sw=1.1)
            + line(cx + w * 0.15, top, cx + w * 0.2, top - w * 0.35, stroke="#d9d4c8", sw=1.1))


def plate(x, y, food="#e0a458", r=11):
    return ellipse(x, y, r, r * 0.36, "#fbfaf6", sw=1.2) + ellipse(x, y - 1, r * 0.6, r * 0.2, food, sw=0.6)


def fries(x, y):
    return (ellipse(x, y, 11, 4, "#fbfaf6", sw=1.2)
            + "".join(line(x - 6 + k * 3, y - 1, x - 8 + k * 3.4, y - 10 + (k % 2) * 2, stroke="#e9b23a", sw=2.2) for k in range(5)))


def tray(x, y, w=40, d=10, col="#5c8a8a", items=()):
    o = poly([(x, y), (x + w, y), (x + w + 4, y - d), (x + 4, y - d)], col, sw=1.3)
    for k, it in enumerate(items):
        o += it(x + 10 + k * 14, y - d / 2)
    return o


def menu_board(x, y, w=150, h=90):
    """Ardoise du menu en pictogrammes : poisson, carotte, part de gâteau, prix en chiffres."""
    o = rect(x, y, w, h, "#2f3a34", sw=2) + rect(x + 4, y + 4, w - 8, h - 8, "none", stroke="#a77b52", sw=1.4)
    o += path(f"M{x+14},{y+22} q12,-10 24,0 q-12,10 -24,0 Z M{x+38},{y+22} l8,-6 l0,12 Z", "#9cc5c9", sw=1)
    o += path(f"M{x+16},{y+50} l22,-6 l-18,14 Z", "#e07a2a", sw=1) + path(f"M{x+36},{y+44} l6,-6 M{x+38},{y+45} l7,-2", stroke="#4f8a4a", sw=1.4)
    o += path(f"M{x+16},{y+78} l24,0 l-6,-14 Z", "#f3d6a8", sw=1) + line(x + 18, y + 72, x + 36, y + 72, stroke="#c8553d", sw=1.4)
    for k, v in enumerate(("6", "4", "3")):
        o += amount(x + w - 26, y + 26 + k * 28, v + " €", size=12, col="#f4efe6")
        o += line(x + 56, y + 22 + k * 28, x + w - 46, y + 22 + k * 28, stroke="#7a8a80", sw=1, extra='stroke-dasharray="2 3"')
    return o


def parasol(x, y, h=200, col="#c8553d"):
    return (line(x, y, x, y - h, stroke="#7a6a55", sw=3)
            + path(f"M{x-80},{y-h+26} Q{x},{y-h-34} {x+80},{y-h+26} Z", col, sw=1.8)
            + "".join(path(f"M{x+k*40},{y-h+26} q20,8 40,0", "#f4efe6" if k % 2 else col, sw=1.2) for k in (-2, -1, 0, 1)))


def med_box(x, y, w=22, h=12, col="#3d5a80"):
    """Boîte de médicament (vue de face) : bande de couleur, croix."""
    return (poly([(x, y), (x + w, y), (x + w + 4, y - 3), (x + 4, y - 3)], "#eef2f2", sw=1)
            + rect(x, y, w, h, "#fbfdfd", sw=1.1) + rect(x, y + h - 4, w, 4, col, sw=0)
            + rect(x + 4, y + 2.5, 2, 6, col, sw=0) + rect(x + 2, y + 4.5, 6, 2, col, sw=0))


def cleanroom_gear(p):
    """Masque chirurgical posé sur le visage d'un personnage dessiné en tenue de salle propre (head_at)."""
    P = [p.head_at(*q) for q in ((34, 58), (70, 58), (70, 78), (52, 84), (34, 76))]
    o = poly(P, "#cfe6ee", sw=1.2)
    a, b = p.head_at(22, 56), p.head_at(34, 62)
    return o + line(a[0], a[1], b[0], b[1], stroke="#9fb9c3", sw=1)


def truck(x, y, facing=1, col="#f4efe6", logo="#4f8a5a", length=300):
    """Camion de livraison vu de profil ; (x, y) : sol sous l'avant de la cabine."""
    k = facing
    X = lambda v: x - k * v
    box = [(X(70), y - 30), (X(70 + length), y - 30), (X(70 + length), y - 170), (X(70), y - 170)]
    o = poly(box, col, sw=2) + circle(X(70 + length * 0.5), y - 100, 26, logo, sw=1.6) + path(
        f"M{X(70 + length * 0.5) - 12},{y-92} q12,-30 24,-18 q-8,18 -24,18 Z", "#f4efe6", sw=1)
    cab = [(x, y - 30), (X(66), y - 30), (X(66), y - 130), (X(26), y - 130), (x, y - 80)]
    o += poly(cab, "#3d5a80", sw=2) + poly([(X(8), y - 84), (X(28), y - 122), (X(58), y - 122), (X(58), y - 84)], "#bcd6d9", sw=1.6)
    for v in (40, length * 0.8, length * 0.95):
        o += circle(X(v), y - 16, 16, "#3a3a42", sw=1.8) + circle(X(v), y - 16, 6, "#9c9ca4", sw=1)
    return o


def bicycle(x, y, col="#3d5a80", facing=1, s=1.0, front=True, back=True):
    """Vélo de profil ; (x, y) : sol sous le pédalier."""
    k = facing
    g = ""
    r = 20
    if back:
        g += circle(-34, -r, r, "none", sw=2.2) + circle(-34, -r, 2, INK, sw=0)
    if front:
        g += circle(34, -r, r, "none", sw=2.2) + circle(34, -r, 2, INK, sw=0)
    if back and front:
        g += path(f"M-34,{-r} L0,{-r} L22,{-r-26} L-8,{-r-26} Z M0,{-r} L-10,{-r-32} M22,{-r-26} L34,{-r} M22,{-r-26} L20,{-r-38} l8,-2",
                  stroke=col, sw=3)
        g += rect(-18, -r - 36, 16, 4, INK, sw=0, rx=2) + circle(0, -r, 4, "#8a8f96", sw=1)
    return f'<g transform="translate({f(x)},{f(y)}) scale({k * s},{s})">{g}</g>'


def bike_rack(x0, x1, y):
    o = ""
    for x in range(int(x0), int(x1), 50):
        o += path(f"M{x},{y} L{x},{y-26} q0,-12 12,-12 l6,0 q12,0 12,12 L{x+30},{y}", stroke="#8a8f96", sw=3)
    return o


def kiosk(x, y, w=150, col="#c8553d"):
    """Kiosque à café : comptoir, store rayé, machine."""
    o = rect(x, y - 110, w, 110, "#e8d5b0", sw=2) + rect(x, y - 118, w, 10, "#a77b52", sw=1.6)
    o += path(f"M{x-10},{y-200} L{x+w+10},{y-200} L{x+w+18},{y-160} L{x-18},{y-160} Z", col, sw=1.8)
    o += "".join(path(f"M{x - 18 + k * (w + 36) / 6},{y-160} q{(w + 36) / 12},14 {(w + 36) / 6},0", "#f4efe6" if k % 2 else col, sw=1.2) for k in range(6))
    o += line(x + 4, y - 160, x + 4, y - 118, sw=2.4) + line(x + w - 4, y - 160, x + w - 4, y - 118, sw=2.4)
    o += rect(x + 20, y - 150, 34, 32, "#5c6b73", sw=1.4) + circle(x + 37, y - 134, 6, "#9c9ca4", sw=1)
    o += "".join(coffee_cup(x + 80 + k * 14, y - 118) for k in range(4))
    o += circle(x + w / 2, y - 60, 16, "#f4efe6", sw=1.6) + path(f"M{x+w/2-7},{y-64} l14,0 l-2,10 l-10,0 Z", "#7a4a2a", sw=1)
    return o


def car(x, y, col="#c8553d", facing=1, s=1.0):
    g = (path("M-90,-18 L-90,-42 Q-86,-50 -70,-52 L-46,-54 L-26,-78 L34,-78 L56,-54 L82,-50 Q92,-46 92,-34 L92,-18 Z", col, sw=2)
         + path("M-20,-56 L-6,-72 L18,-72 L18,-56 Z M24,-56 L24,-72 L32,-72 L46,-56 Z", "#bcd6d9", sw=1.5)
         + circle(-56, -16, 16, "#3a3a42", sw=1.8) + circle(-56, -16, 6, "#9c9ca4", sw=1)
         + circle(58, -16, 16, "#3a3a42", sw=1.8) + circle(58, -16, 6, "#9c9ca4", sw=1)
         + rect(84, -44, 8, 6, "#f4e285", sw=0.8))
    return f'<g transform="translate({f(x)},{f(y)}) scale({facing * s},{s})">{g}</g>'


def hedge(x0, x1, y, h=50, seed=0):
    rr = random.Random(seed)
    o = rect(x0, y - h, x1 - x0, h, "#5f8a4a", sw=1.8, rx=10)
    for _ in range(int((x1 - x0) / 14)):
        cx = rr.uniform(x0 + 8, x1 - 8)
        o += circle(cx, y - h + rr.uniform(2, 10), rr.uniform(8, 14), rr.choice(["#6f9a5a", "#5f8a4a", "#7fa868"]), sw=1.2)
    return o


def duck(x, y, facing=1, s=1.0, badge=False):
    g = (path("M-18,-10 Q-22,-18 -14,-16 Q-2,-18 8,-12 Q16,-8 12,-2 Q0,2 -12,0 Q-18,-2 -18,-10 Z", "#fbfaf6", sw=1.4)
         + path("M4,-12 Q2,-20 6,-24", stroke=INK, sw=1.4, fill="#fbfaf6") + circle(9, -25, 7, "#fbfaf6", sw=1.4)
         + path("M-8,-10 q6,4 12,0", stroke="#c9c4b8", sw=1.1)
         + path("M15,-26 l9,1.5 l-9,3 Z", "#e9b23a", sw=1) + circle(10, -27, 1.3, INK, sw=0)
         + path("M-16,0 q12,5 30,0", stroke="#8fb7cc", sw=1.2))
    if badge:
        g += rect(22, -29, 13, 9, "#3d5a80", sw=0.9, rx=1) + rect(24, -27, 9, 3, "#f4efe6", sw=0)
    return f'<g transform="translate({f(x)},{f(y)}) scale({facing * s},{s})">{g}</g>'


def guard_booth(x, y, w=110, col="#e8e2d2"):
    return (rect(x, y - 190, w, 190, col, sw=2) + rect(x - 8, y - 204, w + 16, 16, "#5c6b73", sw=1.8)
            + rect(x + 12, y - 170, w - 24, 70, "#bcd6d9", sw=1.6) + line(x + w / 2, y - 170, x + w / 2, y - 100, sw=1.4)
            + rect(x - 6, y - 96, w + 12, 8, "#a77b52", sw=1.4))


def barrier(x, y, length=180, up=False):
    o = rect(x - 10, y - 60, 20, 60, "#e8e2d2", sw=1.6)
    if up:
        bar = f'<g transform="rotate(-70 {x} {y-50})">' + rect(x, y - 54, length, 8, "#f4efe6", sw=1.4) + "".join(
            rect(x + 10 + k * 40, y - 54, 20, 8, "#c8553d", sw=0) for k in range(int(length / 40))) + "</g>"
    else:
        bar = rect(x, y - 54, length, 8, "#f4efe6", sw=1.4) + "".join(rect(x + 10 + k * 40, y - 54, 20, 8, "#c8553d", sw=0) for k in range(int(length / 40)))
    return o + bar


def container(x, y, w=260, h=110, col="#3d5a80"):
    o = poly([(x, y), (x + w, y), (x + w + 40, y - 24), (x + 40, y - 24)], shade(col, 1.15), sw=1.6)
    o = poly([(x, y - h), (x + w, y - h), (x + w + 40, y - h - 24), (x + 40, y - h - 24)], shade(col, 1.15), sw=1.6)
    o += poly([(x + w, y), (x + w + 40, y - 24), (x + w + 40, y - h - 24), (x + w, y - h)], shade(col, 0.8), sw=1.6)
    o += rect(x, y - h, w, h, col, sw=1.8)
    o += "".join(line(x + k * 14, y - h + 4, x + k * 14, y - 4, stroke=shade(col, 0.8), sw=1.2) for k in range(1, int(w / 14)))
    return o
