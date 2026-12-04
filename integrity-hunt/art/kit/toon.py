"""Personnages « dessinés », construits comme le pen CSS Cartoon d'Alvaro Montoro (MIT).

Différences avec le générateur paramétrique de kit.py :
- chaque personnage est une composition écrite à la main, pas un assemblage de formules ;
- les formes se chevauchent dans un ordre réfléchi et chaque contour est un trait ouvert, posé
  seulement là où il faut (pas de contour autour de chaque forme) ;
- les traits sont des aplats d'épaisseur variable (plus épais en bas et côté ombre) ;
- ombres en aplats à bord net, découpés par la forme qui les porte ;
- aucun filtre de tremblé : le dessin reste net.

Repère : la tête tient dans une boîte de 100 × 100 (celle du pen), personnage tourné vers la droite.
"""
import math
import re

INK = "#231c19"
WIDTH_K = 1.0     # multiplicateur des épaisseurs de trait (tête réduite à l'échelle d'une scène)


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def rotp(p, ang, c):
    r = math.radians(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(r) - y * math.sin(r), c[1] + x * math.sin(r) + y * math.cos(r))


def egg(cx, cy, rx, ryt, ryb=None, rot=0, about=None, t0=0, t1=360, n=120, rxl=None):
    """Ovale à demi-hauteurs différentes en haut (ryt) et en bas (ryb), éventuellement
    à demi-largeurs différentes à gauche (rxl) et à droite (rx). Arc de t0 à t1 (degrés, sens horaire écran)."""
    ryb = ryt if ryb is None else ryb
    rxl = rx if rxl is None else rxl
    about = about or (cx, cy)
    closed = (t1 - t0) >= 360
    m = n if closed else max(8, int(n * (t1 - t0) / 360))
    P = []
    for i in range(m if closed else m + 1):
        t = math.radians(t0 + (t1 - t0) * i / m)
        c, s = math.cos(t), math.sin(t)
        P.append(rotp((cx + (rx if c >= 0 else rxl) * c, cy + (ryt if s < 0 else ryb) * s), rot, about))
    return P


def bez(*segs, n=24):
    """Courbe de Bézier cubique par morceaux : bez(p0, c1, c2, p1, c3, c4, p2, ...)."""
    assert (len(segs) - 1) % 3 == 0, f"bez : {len(segs)} points (il en faut 1 + 3k)"
    P = [segs[0]]
    for k in range(1, len(segs) - 1, 3):
        p0, c1, c2, p1 = segs[k - 1], segs[k], segs[k + 1], segs[k + 2]
        for i in range(1, n + 1):
            t = i / n
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            P.append((a * p0[0] + b * c1[0] + c * c2[0] + d * p1[0], a * p0[1] + b * c1[1] + c * c2[1] + d * p1[1]))
    return P


def pts(P):
    return " ".join(f"{f(x)},{f(y)}" for x, y in P)


def shape(P, fill, extra=""):
    return f'<polygon points="{pts(P)}" fill="{fill}" {extra}/>'


def brush(P, w, color=INK, extra="", hl=False, taper=(True, True)):
    """Trait d'épaisseur variable le long de la polyligne P. w : nombre, ou fonction de u ∈ [0, 1].
    Les extrémités s'effilent légèrement, comme un trait de feutre.
    hl=True : reflet ou détail de couleur (pas un trait de contour) : les tests de jonction l'ignorent.
    taper : effiler (ou non) le début et la fin ; un bout qui s'appuie franchement sur un autre trait reste plein."""
    if len(P) < 2:
        return ""
    w0 = w
    wf = (lambda u: w0(u) * WIDTH_K) if callable(w0) else (lambda u: w0 * WIDTH_K)
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + math.dist(P[i], P[i - 1]))
    tot = L[-1] or 1
    left, right = [], []
    for i, (x, y) in enumerate(P):
        j0, j1 = max(0, i - 1), min(len(P) - 1, i + 1)
        dx, dy = P[j1][0] - P[j0][0], P[j1][1] - P[j0][1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        u = L[i] / tot
        tu = min(u if taper[0] else 1, 1 - u if taper[1] else 1)
        taper_k = min(1.0, 0.35 + 0.65 * tu / 0.08)
        h = wf(u) * taper_k / 2
        left.append((x + nx * h, y + ny * h))
        right.append((x - nx * h, y - ny * h))
    closed = math.dist(P[0], P[-1]) < 1e-6
    ends = "" if closed else f' data-e="{f(P[0][0])} {f(P[0][1])} {f(P[-1][0])} {f(P[-1][1])}"'
    return f'<polygon class="ln{" hl" if hl else ""}"{ends} points="{pts(left + right[::-1])}" fill="{color}" {extra}/>'


def ramp(*stops):
    """Épaisseur interpolée : ramp((0, 0.8), (0.5, 1.4), (1, 0.6))."""
    def w(u):
        for (u0, w0), (u1, w1) in zip(stops, stops[1:]):
            if u <= u1:
                return w0 + (w1 - w0) * (u - u0) / ((u1 - u0) or 1)
        return stops[-1][1]
    return w


class Canvas:
    """Accumule les calques et les définitions (dégradés, découpes) d'un personnage, avec un préfixe d'id unique."""

    def __init__(self, prefix):
        self.prefix, self.defs, self.n = prefix, [], 0
        self.meta = {}      # géométrie clé (yeux, verres, mains…), relevée pour les tests

    def note(self, key, value):
        self.meta.setdefault(key, []).append(value)

    def uid(self, k):
        self.n += 1
        return f"{self.prefix}-{k}{self.n}"

    def clip(self, P):
        i = self.uid("c")
        self.defs.append(f'<clipPath id="{i}"><polygon points="{pts(P)}"/></clipPath>')
        return f'clip-path="url(#{i})"'

    def hide(self, svg):
        """Masque qui cache tout ce que couvre le dessin `svg` (sa surface et ses traits) : pour un objet qui passe derrière."""
        i = self.uid("m")
        black = re.sub(r'(fill|stroke)="(?!none)[^"]*"', r'\1="#000"', re.sub(r'\s(class|opacity|fill-opacity)="[^"]*"', "", svg))
        self.defs.append(f'<mask id="{i}" maskUnits="userSpaceOnUse" x="-100" y="-100" width="300" height="300">'
                         f'<rect x="-100" y="-100" width="300" height="300" fill="#fff"/>{black}</mask>')
        return f'mask="url(#{i})"'

    def lin(self, x1, y1, x2, y2, stops):
        i = self.uid("g")
        s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}">{s}</linearGradient>')
        return f"url(#{i})"

    def rad(self, cx, cy, r, stops):
        i = self.uid("r")
        s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}">{s}</radialGradient>')
        return f"url(#{i})"


# --------------------------------------------------------------------------------------------
# Tête : la construction du pen (crâne, visage, yeux, nez, bouche, sourcils, oreilles, cou)
# --------------------------------------------------------------------------------------------
EAR = egg(15, 61.7, 9.76, 11.7, 18, rot=-12, about=(15, 65))     # oreille avant (repère de la tête)

LIDS = {   # paupière supérieure : (y à gauche, y à droite) du trait, sur la boîte des yeux 31.7 → 68.3
    "calme": (44, 44), "rusé": (47.5, 46), "surpris": None, "sourire": (43, 43), "inquiet": (45.5, 41.5),
}


def neck_shape(cv, skin, skin_dark, nl, nr, bottom=112):
    """Cou : traits gauche et droit seulement, ombre portée du menton à droite."""
    neck = [(nl, 72), (nr, 72), (nr + 1, bottom), (nl - 1, bottom)]
    return (shape(neck, skin)
            + shape(neck, cv.rad(nl + 0.83 * (nr - nl), 81.25, 18.7, [(0, skin_dark, 1), (0.86, skin_dark, 1), (1, skin_dark, 0)]))
            + brush(NECK_L(nl, bottom), 1.25) + brush([(nr, 80), (nr + 0.8, bottom)], 0.94))


def NECK_L(nl, bottom):
    """Trait gauche du cou : il commence sous l'oreille, que son contour vient rejoindre."""
    return [(nl + 0.25, 64), (nl - 0.6, bottom)]


def head(cv, skin, skin_dark, eyes="calme", mouth="sourire", brows="calme", nose="rond", face=None,
         pupils=(6, 0), hair_back="", hair_front="", extra_face="", extra_top="", eye_x=(41, 59), eye_r=(10.6, 10.6), eye_y=50):
    """Tête de trois quarts tournée vers la droite, dans la boîte 100 × 100 du pen."""
    face = face or {}
    o = []
    if 'class="far-lens"' in extra_top and nose:
        # de trois quarts, le nez avance devant l'œil du fond : il cache la partie du verre du fond qu'il recouvre
        extra_top = extra_top.replace('<g class="far-lens">', f'<g class="far-lens" {cv.hide(nose)}>')
    # oreille du fond (dépasse à droite, derrière le visage)
    o.append(hair_back)
    ear_b = egg(62, 57.7, 9.76, 11.7, 18, rot=10, about=(62, 61))
    ear_b = [(124 - x, y) for x, y in ear_b]       # miroir : ear-back du pen
    o.append(shape(ear_b, skin) + brush(ear_b + ear_b[:1], 0.94))
    if face.get("with_neck", True):
        o.append(neck_shape(cv, skin, skin_dark, *face.get("neck", (20, 50))))
    # crâne (« forehead ») : contour complet
    fx, fy, frx, fry = face.get("forehead", (41, 43.5, 28.5, 30))
    fh = egg(fx, fy, frx, fry)
    o.append(shape(fh, skin) + brush(fh + fh[:1], 0.94))
    cv.note("skull", fh)
    # visage : œuf penché, plus haut que large ; trait seulement à droite et en bas, plus épais en bas
    cx, cy, rx, ryt, ryb, rot_ = face.get("jaw", (45, 69, 25, 36, 24, -15))
    fc = egg(cx, cy, rx, ryt, ryb, rot=rot_, about=(cx, cy - 6))
    o.append(shape(fc, skin))
    cv.note("face", fc)
    o.append(shape(egg(cx + 2.5, cy + 24, 29, 29, rot=rot_, about=(cx, cy - 6)), "#000", f'opacity="0.075" {cv.clip(fc)}'))
    o.append(brush(egg(cx, cy, rx, ryt, ryb, rot=rot_, about=(cx, cy - 6), t0=-38, t1=150), ramp((0, 0.7), (0.35, 1.1), (0.7, 1.35), (1, 0.5))))
    o.append(extra_face)
    # yeux : deux globes qui se chevauchent, pupilles vers l'avant, paupière en bande de peau
    px, py = pupils
    (x1, x2), (r1, r2), ey = eye_x, eye_r, eye_y
    for ex, er in ((x2, r2), (x1, r1)):
        e_ = egg(ex, ey, er, er)
        o.append(shape(e_, "#fffdf8") + brush(e_ + e_[:1], 0.8))
        cv.note("eyes", (ex, ey, er))
    pr = 1.6 if eyes == "surpris" else 2.2
    for ex in (x1, x2):
        o.append(f'<circle cx="{f(ex + px)}" cy="{f(ey + py)}" r="{pr}" fill="{INK}"/>')
        o.append(f'<circle cx="{f(ex + px + 0.7)}" cy="{f(ey + py - 0.8)}" r="0.55" fill="#fff"/>')
        cv.note("pupils", (ex + px, ey + py, pr))
    lid = LIDS.get(eyes)
    if lid:
        a, b = lid
        xa, xb = x1 - r1 - 0.6, x2 + r2 + 0.6
        band = [(xa, 34), (xb, 34), (xb, b), (xa, a)]
        both = cv.clip(egg(x1, ey, r1 + 0.6, r1 + 0.6) + egg(x2, ey, r2 + 0.6, r2 + 0.6))
        o.append(f'<g {both}>' + shape(band, skin) + brush([(xa, a), (xb, b)], 0.95) + "</g>")
        cv.note("lid", ((xa, a), (xb, b)))
    # nez : par-dessus les yeux, dégradé vers l'ombre, pas de trait à gauche
    o.append(nose)
    # bouche
    o.append(mouth)
    # cheveux, puis sourcils par-dessus (convention cartoon : un sourcil levé peut mordre sur la frange)
    o.append(hair_front)
    o.append(brows)
    if face.get("no_ear"):
        o.append(extra_top)
        return "".join(o)
    ear = EAR
    o.append(shape(ear, skin))
    nl = face.get("neck", (20, 50))[0]
    rim = meet(egg(15, 61.7, 9.76, 11.7, 18, rot=-12, about=(15, 65), t0=0, t1=340), NECK_L(nl, 120), "start")
    if face.get("hair_edge") and hits(rim, face["hair_edge"]):
        rim = meet(rim, face["hair_edge"], "end", over=0.8)
    o.append(brush(rim, ramp((0, 1.2), (0.3, 1.4), (1, 0.7)), taper=(False, True)))
    cv.note("joins", ("oreille → cou", rim[0], NECK_L(nl, 120)))
    o.append(shape(egg(17.5, 64, 4.5, 6.5, rot=-12), cv.rad(17.5, 64, 7, [(0, skin_dark, 1), (0.6, skin_dark, 0.8), (1, skin_dark, 0)])))
    # hélix et petite boucle du lobe d'un seul trait (pas de raccord à rater)
    helix = egg(15, 65.6, 7, 9, 9, rot=-12, about=(15, 65), t0=-150, t1=40)
    hx, hy = helix[-1]
    helix += bez((hx, hy), (hx - 0.3, hy + 2.2), (hx - 3.6, hy + 3.4), (hx - 5, hy + 0.6), n=10)[1:]
    o.append(brush(helix, ramp((0, 0.4), (0.3, 0.95), (0.75, 0.8), (1, 0.6))))
    o.append(extra_top)
    return "".join(o)


def nose_shape(cv, skin, skin_dark, kind="rond", far_eye=(59, 50, 10.6)):
    if kind == "pointu":   # le nez du corrupteur : long, pointu, bout arrondi
        P = bez((50, 57.5), (55, 53.8), (70, 55.5), (84, 61.5), (87.5, 63.5), (87, 67), (83, 67.6), (74, 69), (64, 70.5), (57, 69.2),
                (52.5, 68.6), (49, 64.5), (50, 57.5), n=16)
        g = cv.lin(52, 0, 88, 0, [(0, skin, 1), (0.45, skin, 1), (1, skin_dark, 1)])
        line = P[5:3 * 16 + 4]                       # du dessus (départ libre dans la joue) au-dessous, par le bout
        under = P[2 * 16:3 * 16 + 1]
        nostril = brush(meet(meet(bez((65.5, 71), (66.5, 65.8), (71, 65.6), (72.5, 70.5), n=12), under, "start"), under, "end"), 0.7)
        cv.note("nose", P)
        return ('<g class="nose">' + shape(P, g) + brush(line, ramp((0, 0.4), (0.3, 0.85), (0.6, 1.0), (0.8, 1.3), (1, 0.6)))
                + nostril + "</g>")
    P = egg(55.5, 58, 7.5, 5, 5, rot=-15, rxl=8.5)
    g = cv.lin(48, 0, 63, 0, [(0, skin, 1), (1, skin_dark, 1)])
    ex, ey, er = far_eye
    edge = meet(egg(55.5, 58, 7.5, 5, 5, rot=-15, rxl=8.5, t0=-150, t1=150), egg(ex, ey, er, er), "start")
    cv.note("nose", P)
    return '<g class="nose">' + shape(P, g) + brush(edge, ramp((0, 0.6), (0.4, 0.94), (0.75, 0.94), (1, 0.4))) + "</g>"


def mouth_shape(kind="sourire", dy=0):
    if dy:
        return f'<g transform="translate(0,{dy})">' + mouth_shape(kind) + "</g>"
    if kind == "sourire":   # arc bas + fossette à gauche (le ::after du pen)
        dimple = egg(44.6, 74, 2.4, 3, rot=15, t0=110, t1=250)
        return (brush(meet(egg(52, 66, 15, 10, rot=10, t0=40, t1=150), dimple, "end"), ramp((0, 0.3), (0.5, 0.7), (1, 0.45)))
                + brush(dimple, 0.9))
    if kind == "rictus":    # sourire en coin du corrupteur
        lip = bez((47, 77), (52, 79), (58, 79.5), (66.5, 74.5), n=20)
        arc = egg(64.4, 74.1, 2, 2.6, rot=-20, t0=-70, t1=80)
        lip, dimple = meet(lip, arc, "end"), meet(arc, lip, "end")       # les deux s'arrêtent au même point
        return brush(lip, ramp((0, 0.4), (0.6, 0.85), (1, 0.5))) + brush(dimple, ramp((0, 0.5), (1, 0.9)))
    if kind == "o":
        return f'<ellipse class="lnk" cx="54" cy="73" rx="3.4" ry="4.4" fill="#6d2a25" stroke="{INK}" stroke-width="0.9"/>'
    if kind == "moue":
        return brush(bez((47, 74), (51, 72), (56, 72.5), (60, 74.5), n=16), ramp((0, 0.4), (0.5, 0.8), (1, 0.4)))
    return ""


def glasses(cv, frame, eye_x, eye_r, eye_y=50, rim=1.2, gap_min=1.5, tuck=None):
    """Lunettes rondes vues de trois quarts : verre proche rond, verre du fond un peu écrasé, pont, branche.
    Les verres ne se chevauchent jamais : on le vérifie ici et dans les tests.
    tuck : contour des cheveux sous lequel la branche disparaît (sinon elle s'arrête sur l'oreille)."""
    (x1, x2), (r1, r2) = eye_x, eye_r
    L = (x1, eye_y, r1 + rim, r1 + rim)
    R = (x2, eye_y, r2 + rim * 0.4, r2 + rim)
    gap = (R[0] - R[2]) - (L[0] + L[2])
    assert gap >= gap_min, f"verres qui se chevauchent (écart {gap:.1f})"
    far, o = "", ""
    for cx, cy, rx, ry in (L, R):
        lens = egg(cx, cy, rx, ry)
        g = shape(lens, "#ffffff", 'fill-opacity="0.12"') + brush(lens + lens[:1], 1.6, frame)
        if (cx, cy, rx, ry) == R:
            far = '<g class="far-lens">' + g + "</g>"
        else:
            o += g
        cv.note("lenses", (cx, cy, rx, ry))
    bl, br = (L[0] + L[2], eye_y - 2), (R[0] - R[2], eye_y - 2)
    o += brush(bez(bl, (bl[0] + 0.6, bl[1] - 1.6), (br[0] - 0.6, br[1] - 1.6), br, n=8), 1.3, frame)
    cv.note("bridge", (bl, br))
    stop = tuck if tuck and hits([(L[0] - L[2], eye_y - 2), (12, eye_y + 4.5)], tuck) else EAR
    temple = meet(meet([(L[0] - L[2] + 1.5, eye_y - 2), (12, eye_y + 4.5)], egg(*L[:3], L[3]), "start"), stop, "end")
    o += brush(temple, 1.3, frame, taper=(False, False))
    cv.note("joins", ("branche → cheveux ou oreille", temple[-1], stop))
    o += f'<path d="M{f(x1 - 6)},{f(eye_y - 6)} q3,-2.6 6.5,-1.4" stroke="#fff" stroke-width="1.1" fill="none" opacity="0.7" stroke-linecap="round"/>'
    return far + '<g class="near-lens">' + o + "</g>"


def brow(cv, color, x0, y0, x1, y1, lift=-4, thick=2.8):
    """Sourcil en croissant (la box-shadow du pen) : épais au milieu, effilé aux deux bouts."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + lift
    top = bez((x0, y0), (x0 + (mx - x0) * 0.5, my - 1), (x1 - (x1 - mx) * 0.5, my - 1), (x1, y1), n=20)
    bot = bez((x1, y1), (x1 - (x1 - mx) * 0.5, my - 1 + thick * 1.5), (x0 + (mx - x0) * 0.5, my - 1 + thick * 1.5), (x0, y0), n=20)
    return shape(top + bot[1:], color)


# --------------------------------------------------------------------------------------------
# Les deux personnages
# --------------------------------------------------------------------------------------------
FOX = dict(skin="#f2c39b", skin_dark="#e0a47c", hair="#1f1a1c", streak="#cfd2d4")


def corrupter_head(cv, expr="rusé", with_neck=True):
    c = FOX
    hair = c["hair"]
    # cheveux gominés : une masse plaquée vers l'arrière, prolongée sur la nuque
    back = bez((14, 64), (8, 48), (9, 22), (30, 13), (44, 7), (64, 10), (71, 24), (72, 28), (68, 30), (63, 28),
               (56, 25), (44, 26), (35, 33), (30, 37), (27, 46), (24, 58), (22, 62), (18, 66), (14, 64), n=20)
    gloss = cv.lin(20, 10, 60, 40, [(0, "#3b3236", 1), (0.5, hair, 1), (1, hair, 1)])
    hair_front = shape(back, gloss) + brush(back[:3 * 20 + 1], ramp((0, 0.7), (0.5, 1.25), (1, 1.0)))
    hair_front += brush(back[3 * 20:], ramp((0, 1.0), (1, 0.6)))
    # mèche argentée
    hair_front += shape(bez((34, 20), (44, 12), (58, 11), (68, 21), (60, 17), (50, 17), (42, 22), (38, 25), (33, 27), (30, 29), n=16), c["streak"])
    hair_front += brush(bez((18, 40), (20, 30), (28, 22), (38, 18), n=16), 0.6, "#4a4246", hl=True)
    # moustache en guidon, sous le nez
    m = c["hair"]
    must = (shape(bez((57, 71), (52, 74.5), (44, 74.5), (39, 70), (37, 67.5), (37.5, 65), (40, 65.5), (41, 68.5), (46, 70.5), (52, 69.5), (55, 68.5), (57, 69), (57, 71), n=14), m)
            + shape(bez((57, 71), (63, 74.5), (72, 74), (76, 69.5), (78, 67), (77.5, 64.5), (75.5, 65.5), (74.5, 68.5), (68, 70.5), (62, 69.5), (59, 68.5), (57, 69), (57, 71), n=14), m))
    must = must.replace("/>", f' stroke="{INK}" stroke-width="0.6" stroke-linejoin="round"/>')
    if expr == "surpris":
        eyes, mouth, b = "surpris", mouth_shape("o", 6), (brow(cv, hair, 31, 36, 46, 34, -4, 2.4) + brow(cv, hair, 53, 34, 68, 36, -4, 2.2))
    elif expr == "sourire":
        eyes, mouth, b = "sourire", mouth_shape("sourire", 5), (brow(cv, hair, 31, 38, 46, 37, -3, 2.4) + brow(cv, hair, 53, 37, 68, 38.5, -3, 2.2))
    else:   # rusé : paupières lourdes, un sourcil levé, rictus
        eyes, mouth, b = "rusé", mouth_shape("rictus"), (brow(cv, hair, 31, 41.5, 46, 40.5, -1.5, 2.4) + brow(cv, hair, 53, 37, 68, 35, -4.5, 2.2))
    return head(cv, c["skin"], c["skin_dark"], eyes=eyes, mouth=mouth + must, brows=b,
                nose=nose_shape(cv, c["skin"], c["skin_dark"], "pointu"), pupils=(6.5, 1) if expr == "rusé" else (6, 0),
                face={"jaw": (45, 70, 23.5, 36, 26, -15), "neck": (24, 46), "with_neck": with_neck, "hair_edge": back},
                hair_front=hair_front)


BUYER = dict(skin="#b97a52", skin_dark="#a2653f", hair="#2b1a14", frame="#c8553d")


def buyer_head(cv, expr="calme", with_neck=True):
    c = BUYER
    hair = c["hair"]
    # chignon haut + frange arrondie
    bun = shape(egg(30, 14, 13, 11), hair) + brush(egg(30, 14, 13, 11, t0=150, t1=390), ramp((0, 0.8), (0.5, 1.2), (1, 0.8)))
    bun += brush(egg(30, 14, 8, 6, t0=200, t1=330), 0.6, "#4a3027", hl=True)
    mass = bez((13, 66), (6, 50), (8, 24), (30, 15), (48, 9), (68, 14), (70, 25), (70.5, 28.5), (67, 29.5), (63, 27),
               (57, 23), (48, 23), (41, 25.5), (36, 28), (31, 32), (29, 39), (26, 46), (24, 54), (21, 60), (18, 62), (15, 65), (13, 66), n=20)
    hair_front = bun + shape(mass, hair) + brush(mass[:3 * 20 + 1], ramp((0, 0.7), (0.5, 1.3), (1, 0.9)))
    hair_front += brush(mass[3 * 20:], ramp((0, 0.9), (1, 0.5)))
    hair_front += brush(bez((22, 30), (30, 21), (42, 18), (52, 19), n=14), 1.4, "#5a3a2e", 'opacity="0.9"', hl=True)
    # lunettes rondes, monture rouge, par-dessus les yeux
    eye_x, eye_r = (39.5, 61), (8.6, 8.0)
    gl = glasses(cv, c["frame"], eye_x, eye_r, tuck=mass)
    # boucle d'oreille
    lobe = rotp((15, 79.7), -12, (15, 65))       # bas du lobe de l'oreille avant
    ring = (lobe[0], lobe[1] + 2.3, 2.4)
    ro, ri = egg(ring[0], ring[1], ring[2] + 0.75, ring[2] + 0.75, n=48), egg(ring[0], ring[1], ring[2] - 0.75, ring[2] - 0.75, n=48)
    ear_ring = (f'<path d="M{pts(ro)}Z M{pts(ri[::-1])}Z" fill="#d4a537" fill-rule="evenodd"/>'
                + brush(ro + ro[:1], 0.45) + brush(ri + ri[:1], 0.35))
    cv.note("attach", ("lobe → boucle d'oreille", lobe, (ring[0], ring[1] - ring[2]), 0.6))
    if expr == "surpris":
        eyes, mouth, b = "surpris", mouth_shape("o"), (brow(cv, hair, 30, 33, 45, 31.5, -4, 2.6) + brow(cv, hair, 54, 31.5, 67, 33.5, -4, 2.4))
    elif expr == "inquiet":
        eyes, mouth, b = "inquiet", mouth_shape("moue"), (brow(cv, hair, 30, 38, 45, 33.5, -2, 2.6) + brow(cv, hair, 54, 33.5, 69, 38, -2, 2.4))
    else:
        eyes, mouth, b = "sourire" if expr == "sourire" else "calme", mouth_shape("sourire"), (brow(cv, hair, 30, 37, 45, 36, -3, 2.6) + brow(cv, hair, 54, 36, 69, 37, -3, 2.4))
    return head(cv, c["skin"], c["skin_dark"], eyes=eyes, mouth=mouth, brows=b,
                nose=nose_shape(cv, c["skin"], c["skin_dark"], "rond", (eye_x[1], 50, eye_r[1])), pupils=(4, 0.5), eye_x=eye_x, eye_r=eye_r,
                face={"jaw": (45, 68, 25, 35, 23, -15), "neck": (21, 48), "with_neck": with_neck, "hair_edge": mass},
                hair_front=hair_front, extra_top=gl + ear_ring)


def render_head(prefix, fn, expr, x, y, s):
    cv = Canvas(prefix)
    g = fn(cv, expr)
    return f'<defs>{"".join(cv.defs)}</defs><g transform="translate({f(x)},{f(y)}) scale({f(s)})">{g}</g>'


# --------------------------------------------------------------------------------------------
# Corps
# --------------------------------------------------------------------------------------------
# --- géométrie des jonctions : couper un trait exactement là où il en rencontre un autre ------
def _seg_hit(p1, p2, q1, q2):
    d1x, d1y, d2x, d2y = p2[0] - p1[0], p2[1] - p1[1], q2[0] - q1[0], q2[1] - q1[1]
    den = d1x * d2y - d1y * d2x
    if abs(den) < 1e-12:
        return None
    t = ((q1[0] - p1[0]) * d2y - (q1[1] - p1[1]) * d2x) / den
    u = ((q1[0] - p1[0]) * d1y - (q1[1] - p1[1]) * d1x) / den
    return (t, (p1[0] + t * d1x, p1[1] + t * d1y)) if 0 <= t <= 1 and 0 <= u <= 1 else None


def hits(P, Q):
    """Intersections de la polyligne P avec la polyligne Q : [(position le long de P en i + t, point)]."""
    out = []
    for i in range(len(P) - 1):
        for j in range(len(Q) - 1):
            h = _seg_hit(P[i], P[i + 1], Q[j], Q[j + 1])
            if h:
                out.append((i + h[0], h[1]))
    return sorted(out)


def sub(P, a=0.0, b=None):
    """Morceau de la polyligne P entre les positions a et b (indices fractionnaires)."""
    b = len(P) - 1 if b is None else b
    def point(s):
        i = min(int(s), len(P) - 2)
        t = s - i
        return (P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t)
    return [point(a)] + [P[i] for i in range(int(a) + 1, int(math.ceil(b)))] + [point(b)]


def meet(P, Q, end="start", over=0.0):
    """Raccourcit le trait P pour qu'il commence (end="start") ou finisse (end="end") pile sur le trait Q :
    on coupe à l'intersection la plus proche de ce bout. Erreur si P ne croise pas Q.
    over : on garde en plus ce petit bout (en fraction de segment) au-delà, pour passer sous un trait
    en partie recouvert et bien le toucher."""
    H = hits(P, Q)
    assert H, "le trait ne rencontre pas celui sur lequel il doit s'appuyer"
    return sub(P, max(0, H[0][0] - over)) if end == "start" else sub(P, 0, min(len(P) - 1, H[-1][0] + over))


def unloop(P):
    """Supprime les boucles d'une polyligne qui se recoupe (côté intérieur d'un coude) : angle net."""
    P = list(P)
    i = 0
    while i < len(P) - 3:
        for j in range(len(P) - 2, i + 1, -1):
            h = _seg_hit(P[i], P[i + 1], P[j], P[j + 1])
            if h:
                P = P[:i + 1] + [h[1]] + P[j + 1:]
                break
        i += 1
    return P


def bend(a, b, c, r, n=40):
    """Ligne a → b → c avec un coude arrondi de rayon r en b (axe d'un membre plié)."""
    def towards(p, q, d):
        L = math.dist(p, q)
        return (p[0] + (q[0] - p[0]) * d / L, p[1] + (q[1] - p[1]) * d / L)
    b1, b2 = towards(b, a, r), towards(b, c, r)
    k = max(2, n // 4)
    corner = [((1 - t) ** 2 * b1[0] + 2 * (1 - t) * t * b[0] + t * t * b2[0],
               (1 - t) ** 2 * b1[1] + 2 * (1 - t) * t * b[1] + t * t * b2[1]) for t in (i / k for i in range(k + 1))]
    la = max(2, int(n * math.dist(a, b1) / (math.dist(a, b) + math.dist(b, c))))
    lc = max(2, int(n * math.dist(b2, c) / (math.dist(a, b) + math.dist(b, c))))
    A = [towards(a, b1, math.dist(a, b1) * i / la) for i in range(la)]
    C = [towards(b2, c, math.dist(b2, c) * i / lc) for i in range(1, lc + 1)]
    return A + corner + C


def offsets(P, w0, w1):
    """Les deux bords (gauche, droite) d'un membre d'axe P, de largeur w0 → w1."""
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + math.dist(P[i], P[i - 1]))
    tot = L[-1] or 1
    left, right = [], []
    for i, (x, y) in enumerate(P):
        j0, j1 = max(0, i - 1), min(len(P) - 1, i + 1)
        dx, dy = P[j1][0] - P[j0][0], P[j1][1] - P[j0][1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        h = (w0 + (w1 - w0) * L[i] / tot) / 2
        left.append((x + nx * h, y + ny * h))
        right.append((x - nx * h, y - ny * h))
    return left, right


def sleeve(axis, w0, w1, color, body, seam_dx=3.0, w_out=None, w_in=None):
    """Bras plié d'un seul tenant (épaule → coude → poignet), qui sort du vêtement `body` (contour du buste).
    - bord extérieur (côté fond) : continu de l'épaule au poignet, il part pile du contour du buste ;
    - bord côté buste : relié en haut au contour du buste par une couture d'emmanchure ;
    - au coude, le bord intérieur se recoupe : on retire la boucle (angle net), l'autre bord s'arrondit.
    Renvoie (svg, bord extérieur, bord côté buste) pour les raccords suivants (manchette, main)."""
    left, right = offsets(axis, w0, w1)
    left, right = unloop(left), unloop(right)
    turn = sum((axis[i][0] - axis[i - 1][0]) * (axis[i + 1][1] - axis[i][1]) - (axis[i][1] - axis[i - 1][1]) * (axis[i + 1][0] - axis[i][0])
               for i in range(1, len(axis) - 1))
    out_, in_ = (right, left) if turn < 0 else (left, right)
    out_line = meet(out_, body, "start")
    # couture : du contour du buste (au-dessus du départ du bord côté buste) jusqu'à ce bord
    s0 = in_[0]
    d = (in_[3][0] - s0[0], in_[3][1] - s0[1])
    dl = math.hypot(*d) or 1
    d = (d[0] / dl, d[1] / dl)
    top = (s0[0] + seam_dx, s0[1] - 14)
    probe = [(top[0], top[1] - 6), (top[0], top[1] + 14)]
    top = hits(probe, body)[0][1]
    seam = bez(top, (top[0] - 0.4, top[1] + 4), (s0[0] - d[0] * 5, s0[1] - d[1] * 5), s0, n=10)
    in_line = seam + in_[1:]
    w_out = w_out or ramp((0, 0.9), (0.3, 1.3), (1, 1.2))
    w_in = w_in or ramp((0, 0.5), (0.25, 1.0), (0.6, 1.4), (1, 1.2))
    svg = shape(left + right[::-1], color) + brush(out_line, w_out) + brush(in_line, w_in)
    return svg, out_line, in_line


def tube(P, w0, w1, color, sw=(1.1, 1.4), lr=(0, 1), rr=(0, 1)):
    """Membre : remplissage + deux traits latéraux (le côté droit, à l'ombre, est plus épais)."""
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + math.dist(P[i], P[i - 1]))
    tot = L[-1] or 1
    left, right = [], []
    for i, (x, y) in enumerate(P):
        j0, j1 = max(0, i - 1), min(len(P) - 1, i + 1)
        dx, dy = P[j1][0] - P[j0][0], P[j1][1] - P[j0][1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        h = (w0 + (w1 - w0) * L[i] / tot) / 2
        left.append((x + nx * h, y + ny * h))
        right.append((x - nx * h, y - ny * h))
    n = len(P) - 1
    cut = lambda Q, r: Q[int(r[0] * n):int(r[1] * n) + 1]
    return shape(left + right[::-1], color) + brush(cut(left, lr), sw[0]) + brush(cut(right, rr), sw[1])


def hand(x, y, skin, ang=0, kind="hold", s=1.0):
    """Main en moufle avec pouce, dessinée vers la droite puis tournée de ang degrés."""
    g = f'<g transform="translate({f(x)},{f(y)}) rotate({f(ang)}) scale({f(s)})">'
    if kind == "hold":    # tient un objet par-dessous : paume, doigts groupés, pouce par-devant
        palm = bez((-6, -3), (-7, 3), (-2, 6), (4, 5.5), (9, 5), (12, 2), (11.5, -1.5), (11, -4), (7, -5), (2, -4.5),
                   (-2, -4), (-5, -5), (-6, -3), n=12)
        g += shape(palm, skin) + brush(palm, ramp((0, 0.9), (0.4, 1.3), (1, 0.9)))
        for fl in (bez((6, 0.2), (7.5, 0.6), (9.5, 0.5), (13, -0.3), n=8), bez((8.2, 3.0), (9, 3.2), (10, 3.2), (12.5, 2.6), n=8)):
            g += brush(meet(fl, palm, "end"), ramp((0, 0.3), (1, 0.7)))
        thumb = bez((-3, -4), (-1, -9.5), (4, -10.5), (6.2, -8), (7.2, -6.6), (5.4, -4.6), (1, -3.6), n=10)
        g += shape(thumb, skin) + brush(meet(thumb, palm, "end"), 0.9)
    elif kind == "open":  # paume levée, doigts écartés
        g += shape(egg(0, 0, 6.5, 6), skin) + brush(egg(0, 0, 6.5, 6, t0=60, t1=300), 1.1)
        for k, (dx, dy, a) in enumerate(((5.5, -6.5, -55), (8.5, -2.8, -22), (9, 1.6, 6), (7.4, 5.4, 32))):
            fp = egg(dx, dy, 4.8, 2.3, rot=a, about=(dx, dy))
            g += shape(fp, skin) + brush(fp + fp[:1], 0.9)
        th = egg(-1, -7.5, 1.9, 4, rot=-20)
        g += shape(th, skin) + brush(th + th[:1], 0.9)
        g += shape(egg(0, 0, 5.6, 5.1), skin)
    else:                 # main au repos
        pa = egg(0, 0, 6, 7, 7.5)
        g += shape(pa, skin) + brush(pa + pa[:1], 1.1) + brush(bez((-1, 3), (1, 5.5), (3, 6), (4.5, 4), n=8), 0.7)
    return g + "</g>"


def corrupter_full(cv, expr="rusé"):
    c = FOX
    sk, skd = c["skin"], c["skin_dark"]
    suit, suit_d, suit_l = "#5d6b75", "#46525b", "#71808a"
    o = []
    # jambes (pantalon) et chaussures pointues
    for (hx, kx, ax, col) in ((26, 22, 20, suit_d), (46, 50, 54, suit)):
        o.append(tube(bez((hx, 205), (hx - 1, 240), (kx, 268), (kx, 290), (kx, 305), (ax, 320), (ax, 334), n=12), 19, 14, col))
    for (ax, col) in ((20, "#1e1716"), (54, "#2a211c")):
        sh = bez((ax - 9, 333), (ax - 9, 340), (ax + 6, 342), (ax + 22, 341), (ax + 26, 340.5), (ax + 26, 337), (ax + 20, 335),
                 (ax + 10, 330), (ax, 328), (ax - 9, 333), n=10)
        o.append(shape(sh, col) + brush(sh, 1.2) + brush([(ax + 4, 332), (ax + 14, 334.5)], 0.6, "#6b5a50", hl=True))
    o.append(f'<g transform="translate(0,8)">' + neck_shape(cv, sk, skd, 24, 46, 112) + "</g>")
    # veste : silhouette, revers, chemise, cravate
    jacket = bez((24, 109), (14, 110), (6, 114), (4, 126), (2, 160), (3, 190), (6, 214), (25, 219), (46, 220), (62, 214),
                 (66, 190), (68, 160), (66, 124), (64, 114), (56, 110), (46, 108), (36, 107.5), (30, 108), (24, 109), n=16)
    o.append(shape(jacket, suit))
    o.append(shape(bez((4, 126), (2, 160), (3, 190), (6, 214), (12, 216), (14, 190), (13, 150), (13, 140), (14, 124), (4, 126), n=12), suit_d))
    o.append(shape(bez((50, 112), (62, 116), (66, 140), (66, 170), (64, 150), (60, 128), (50, 112), n=12), suit_l, 'opacity="0.7"'))
    o.append(brush(jacket[:16 * 3 + 1], ramp((0, 0.9), (0.4, 1.2), (1, 1.5)), taper=(False, False)) + brush(jacket[16 * 3:], ramp((0, 1.5), (0.5, 1.6), (1, 0.9)), taper=(False, False)))
    shirt = [(27, 109), (45, 108), (37, 152)]
    o.append(shape(shirt, "#f4f1ea") + shape([(27, 109), (45, 108), (36, 116)], "#000", 'opacity="0.08"'))
    tie = bez((34, 112), (36, 111), (38, 111), (40, 112), (42, 130), (43, 142), (40, 150), (38.5, 152), (35.5, 152), (34, 150), (32, 142), (33, 130), (34, 112), n=8)
    o.append(shape(tie, "#7a1f2b") + brush(tie, 0.8) + shape([(34, 111), (40, 111), (39, 117), (35, 117)], "#691a25"))
    for side in (-1, 1):
        lp = [(36 + side * 9, 108), (36 + side * 17, 124), (36 + side * 12, 128), (37 + side * 3, 155)] if side > 0 else \
             [(36 - 10, 109), (36 - 17, 125), (36 - 12, 129), (37 - 1, 155)]
        lap = bez(lp[0], lp[1], lp[1], lp[1], lp[2], lp[2], lp[2], lp[3], lp[3], lp[3], n=6)
        o.append(shape(lap + [(37, 152)], suit_l if side > 0 else suit) + brush(lap, 1.0))
    for by in (166, 188):
        o.append(f'<circle cx="38" cy="{by}" r="1.6" fill="#2a211c"/>')
    # cordon orange (visiteur) et badge ; pin's renard doré au revers
    for lan in (bez((24.8, 104), (26, 130), (32, 150), (33, 160), n=12), bez((47.2, 104), (46, 130), (40, 150), (38, 160), n=12)):
        o.append(brush(meet(lan, jacket, "start"), 1.6, "#e07a2a", taper=(False, True)))
    o.append(f'<rect x="29" y="159" width="14" height="17" rx="1.5" fill="#fbf6ec" stroke="{INK}" stroke-width="1"/><rect x="29" y="159" width="14" height="5" rx="1.5" fill="#e07a2a"/>')
    fox = [(42.5, 127), (48.5, 127), (45.5, 132)]
    o.append(shape(fox, "#d4a537") + brush(fox + fox[:1], 0.6) + shape([(42.5, 127), (43.1, 124), (44.5, 127)], "#d4a537") + shape([(46.5, 127), (47.9, 124), (48.5, 127)], "#d4a537"))
    # tête
    o.append(f'<g transform="translate(0,8)">' + corrupter_head(cv, expr, with_neck=False) + "</g>")
    # bras avant d'un seul tenant : il sort de l'épaule de la veste et tend le cadeau
    axis = bend((53, 119), (76, 158), (101, 154), 4)
    arm, arm_out, arm_in = sleeve(axis, 15, 11.5, suit, jacket)
    o.append(arm)
    cv.note("joins", ("épaule : bord du bras → veste", arm_out[0], jacket))
    cv.note("joins", ("emmanchure → veste", arm_in[0], jacket))
    wrist, ang = (101, 154), math.degrees(math.atan2(154 - 158, 101 - 76))
    cuff = egg(wrist[0] - 0.5, wrist[1], 2.6, 6.4, rot=ang)
    o.append(shape(cuff, "#f4f1ea") + brush(cuff + cuff[:1], 0.9))
    gift = [(101, 131), (127, 131), (127, 153), (101, 153)]
    o.append(shape(gift, "#c8553d") + shape([(112, 131), (116, 131), (116, 153), (112, 153)], "#e9c46a"))
    o.append(shape([(101, 139), (127, 139), (127, 143), (101, 143)], "#e9c46a"))
    o.append(shape([(117, 131), (127, 131), (127, 153), (117, 153)], "#000", 'opacity="0.12"') + brush(gift + gift[:1], 1.2) + brush(gift[1:3], 1.6))
    for d in (-1, 1):
        lo = egg(114 + d * 5, 128.6, 5, 3.2, rot=d * 18)
        o.append(shape(lo, "#e9c46a") + brush(lo + lo[:1], 0.9))
    o.append(hand(107, 155, sk, -8, "hold"))
    cv.note("attach", ("poignet → main", (101, 154), (107, 155), 8))
    cv.note("attach", ("main → cadeau", (107, 155), (107, 153), 6))
    return "".join(o)


def shade_hex(c, k):
    c = c.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * k))) for v in (r, g, b))


def buyer_full(cv, expr="surpris"):
    c = BUYER
    sk, skd = c["skin"], c["skin_dark"]
    card, card_d, card_l = "#d9a03f", "#b9842f", "#e8b95a"
    skirt, skirt_d = "#2f5d62", "#244a4e"
    o = []
    # jambes et ballerines
    for (x0, x1, col) in ((30, 27, shade_hex(sk, 0.88)), (50, 54, sk)):
        o.append(tube(bez((x0, 240), (x0, 270), (x1, 297), (x1, 322), n=12), 12, 9, col))   # la ballerine recouvre le bas
    for (ax, col) in ((27, "#5a2f2a"), (54, "#7a3b33")):
        sh = bez((ax - 7, 318), (ax - 8, 325), (ax + 4, 327), (ax + 13, 326), (ax + 16, 325.5), (ax + 15, 321), (ax + 9, 320),
                 (ax + 4, 316), (ax - 3, 315), (ax - 7, 318), n=10)
        o.append(shape(sh, col) + brush(sh, 1.1))
    o.append(f'<g transform="translate(0,10)">' + neck_shape(cv, sk, skd, 21, 48, 108) + "</g>")
    # jupe
    sk_p = bez((15, 188), (10, 215), (8, 235), (10, 252), (30, 257), (52, 257), (70, 250), (68, 232), (64, 212), (61, 188),
               (50, 190), (26, 190), (15, 188), n=14)
    o.append(shape(sk_p, skirt) + shape(bez((10, 252), (16, 230), (18, 214), (20, 190), (16, 190), (12, 216), (10, 252), n=10), skirt_d)
             + brush(sk_p[:14 * 3 + 1], ramp((0, 1.0), (0.5, 1.5), (1, 1.2))))
    # chemisier + gilet ouvert
    blouse = bez((26, 112), (40, 109), (52, 112), (56, 118), (58, 150), (58, 180), (56, 200), (40, 203), (24, 200), (20, 160),
                 (22, 125), (26, 112), (26, 112), n=14)
    o.append(shape(blouse, "#f6f1e6") + brush(blouse, 1.0))
    cl = bez((24, 112), (16, 113), (8, 118), (6, 132), (4, 160), (6, 186), (10, 206), (16, 208), (26, 207), (30, 180),
             (30, 150), (28, 125), (24, 112), n=14)
    cr = bez((50, 111), (58, 112), (64, 118), (66, 132), (68, 160), (67, 186), (64, 204), (58, 207), (48, 207), (46, 180),
             (46, 150), (46, 126), (50, 111), n=14)
    o.append(shape(cl, card) + shape(bez((6, 132), (4, 160), (6, 186), (10, 206), (14, 206), (13, 180), (12, 150), (13, 140), (14, 130), (6, 132), n=10), card_d))
    o.append(brush(cl, ramp((0, 0.8), (0.5, 1.4), (1, 1.0))))
    o.append(shape(cr, card) + shape(bez((58, 116), (64, 124), (66, 150), (66, 178), (62, 160), (60, 135), (58, 116), n=10), card_l, 'opacity="0.8"'))
    o.append(brush(cr, ramp((0, 0.8), (0.5, 1.5), (1, 1.0))))
    for by in (150, 172, 194):
        o.append(f'<circle cx="49.5" cy="{by}" r="1.5" fill="#7a5a2a"/>')
    # cordon bleu (collaboratrice) qui passe sous le col claudine, puis le col, puis le badge
    o.append(brush(bez((27, 113), (28, 135), (33, 152), (35, 162), n=10), 1.6, "#3d5a80") + brush(bez((47, 112), (46, 135), (40, 152), (37, 162), n=10), 1.6, "#3d5a80"))
    for d in (-1, 1):
        col_ = egg(36 + d * 7, 115, 8, 4, 5, rot=d * 12)
        o.append(shape(col_, "#ffffff") + brush(col_ + col_[:1], 0.8))
    o.append(f'<rect x="29" y="161" width="14" height="17" rx="1.5" fill="#fbf6ec" stroke="{INK}" stroke-width="1"/><rect x="29" y="161" width="14" height="5" rx="1.5" fill="#3d5a80"/>')
    o.append(f'<g transform="translate(0,10)">' + buyer_head(cv, expr, with_neck=False) + "</g>")
    # bras avant d'un seul tenant : main levée, paume ouverte (« Oh ! »)
    elbow, wrist = (74, 166), (90, 139)
    arm, arm_out, arm_in = sleeve(bend((55, 124), elbow, wrist, 4), 15, 11.5, card, cr)
    o.append(arm)
    cv.note("joins", ("épaule : bord du bras → gilet", arm_out[0], cr))
    cv.note("joins", ("emmanchure → gilet", arm_in[0], cr))
    dx, dy = wrist[0] - elbow[0], wrist[1] - elbow[1]
    dl = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    cuff = egg(wrist[0], wrist[1], 2.6, 6.6, rot=ang)
    o.append(shape(cuff, "#f6f1e6") + brush(cuff + cuff[:1], 0.9))
    hc = (wrist[0] + dx / dl * 8, wrist[1] + dy / dl * 8)
    o.append(hand(hc[0], hc[1], sk, ang - 8, "open"))
    cv.note("attach", ("poignet → main", wrist, hc, 9))
    return "".join(o)


# Registre des personnages dessinés : chaque entrée est couverte automatiquement par tests/test_toon.py.
CHARACTERS = {
    "corrupteur": dict(head=corrupter_head, full=corrupter_full, exprs=("rusé", "sourire", "surpris")),
    "acheteuse": dict(head=buyer_head, full=buyer_full, exprs=("calme", "sourire", "inquiet", "surpris")),
}
