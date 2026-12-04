"""Personnages de scène dessinés avec la construction du nouveau générateur (kit/toon.py).

ToonPerson reprend l'interface de kit.Person (mêmes paramètres, mêmes gestes ARMS, même squelette :
assis, en marche, de dos, fauteuil roulant…) pour remplacer l'ancien dessin bloc par bloc, mais dessine :
- la tête avec la construction du pen (toon.head) : crâne, visage, yeux, nez, bouche, oreille, cou ;
- chaque membre d'un seul tenant (épaule → coude → main, hanche → genou → cheville) avec un contour
  continu : aucun raccord à rater au coude ou au genou ;
- les traits qui s'appuient sur un autre (cordon de badge, cravate…) coupés pile dessus (toon.meet) ;
- la perspective de la pièce : pied du fond un peu plus haut (projection oblique, profondeur vers le
  haut-droite), ombre au sol = disque du sol projeté (ellipse cisaillée), membres du fond plus sombres
  et dessinés derrière ;
- une lumière unique, venue du haut à gauche de la scène, quel que soit le sens du personnage.
Aucun filtre de tremblé : les personnages restent nets (voir campus.ink_wrap).

Usage : appeler use_toon() avant de créer les personnages d'un bloc.
"""
import math
import random

import kit
from kit import Person, ARMS, BODY, HEADS, HEAD_K, HAIR, SKIN, shade, ik, rot
import toon
from toon import (Canvas, INK, f, pts, egg, bez, shape, brush, ramp, meet, hits, bend, offsets, unloop,
                  head as toon_head, nose_shape, mouth_shape, glasses, brow, neck_shape, hand as toon_hand, rotp, LIDS)

DX, DY = kit.DX, kit.DY   # projection oblique de la pièce
LW = 1.25          # épaisseur du contour du corps (unités du squelette)
HEAD_LINE_K = 1.9  # les traits de la tête, réduite à l'échelle de la scène, sont épaissis d'autant
_count = [0]

LIDS.setdefault("dort", (59.5, 59.5))


def _uid():
    _count[0] += 1
    return f"tp{_count[0]}"


def touch(P, Q, end="start", over=0.0):
    """meet() quand le trait P croise bien Q ; sinon P tel quel (pose où les deux ne se rencontrent pas)."""
    return meet(P, Q, end, over) if hits(P, Q) else P


def loop(P, w=LW, color=INK):
    """Contour fermé, d'épaisseur constante, sans bout effilé (aucune jonction).
    Aux angles vifs (poignet, revers…), un point rond fait la jointure : le coin de l'aplat ne dépasse pas."""
    o = brush(P + P[:1], w, color, taper=(False, False))
    n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        nu, nv = math.hypot(*u), math.hypot(*v)
        if nu < 1e-6 or nv < 1e-6:
            continue
        if (u[0] * v[0] + u[1] * v[1]) / (nu * nv) < 0.5:      # virage de plus de 60°
            o += f'<circle class="ln" cx="{f(b[0])}" cy="{f(b[1])}" r="{f(w * toon.WIDTH_K / 2)}" fill="{color}"/>'
    return o


def shadow_floor(r=21, n=40):
    """Ombre portée : un disque posé sur le sol, projeté comme le sol de la pièce (X → x, Z → x + DX·Z, y − DY·Z)."""
    P = []
    for i in range(n):
        t = 2 * math.pi * i / n
        X, Z = r * math.cos(t), r * 0.9 * math.sin(t)
        P.append((X + DX * Z, -DY * Z))
    return shape(P, INK, 'opacity="0.13"')


def limb(a, e, b, w0, w1, r=3.0):
    """Membre plié d'un seul tenant : axe arrondi au coude, bords sans boucle, bout arrondi en a.
    Renvoie (polygone fermé, bord gauche, bord droit)."""
    if math.dist(a, e) < 1 or math.dist(e, b) < 1:
        axis = [a, b]
        axis = [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for i in range(13)]
    else:
        ang = math.degrees(math.acos(max(-1, min(1, ((e[0] - a[0]) * (b[0] - e[0]) + (e[1] - a[1]) * (b[1] - e[1]))
                                                / (math.dist(a, e) * math.dist(e, b))))))
        axis = bend(a, e, b, min(r, 0.45 * min(math.dist(a, e), math.dist(e, b))), n=36) if ang > 4 else \
            [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for i in range(13)]
    left, right = offsets(axis, w0, w1)
    left, right = unloop(left), unloop(right)
    # bout arrondi côté a (épaule / hanche) : demi-cercle de right[0] à left[0], à l'opposé du membre
    d = (axis[1][0] - axis[0][0], axis[1][1] - axis[0][1])
    base = math.degrees(math.atan2(d[1], d[0]))
    cap = [(a[0] + w0 / 2 * math.cos(math.radians(base + 90 + 180 * i / 10)),
            a[1] + w0 / 2 * math.sin(math.radians(base + 90 + 180 * i / 10))) for i in range(1, 10)]
    return left + right[::-1] + cap, left, right


def near_shoulder(left, right, reach):
    """Pour le contour renvoyé par limb() : le point i est-il à moins de `reach` de l'épaule, le long du bras ?"""
    def along(E):
        L = [0.0]
        for a, b in zip(E, E[1:]):
            L.append(L[-1] + math.dist(a, b))
        return L
    Ll, Lr = along(left), along(right)
    nl, nr = len(left), len(right)

    def near(i):
        # un bord replié au coude (bras ramené au menton) est très court : on garde toujours son bout côté main
        if i < nl:
            return Ll[i] < reach and Ll[-1] - Ll[i] > reach
        if i < nl + nr:
            j = nr - 1 - (i - nl)
            return Lr[j] < reach and Lr[-1] - Lr[j] > reach
        return True          # bout arrondi de l'épaule
    return near


def _inside(p, P):
    x, y = p
    c = False
    for (x1, y1), (x2, y2) in zip(P, P[1:] + P[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1:
            c = not c
    return c


def sleeve_outline(poly, S, rad, torso, w=LW, near=None):
    """Contour d'un bras posé sur le buste : on retire la partie du contour qui tombe dans le buste
    autour de l'épaule (sinon : anneaux de traits à l'emmanchure). Les bords restants partent du buste.
    near(i) : vrai si le point i du contour est près de l'épaule (le long du bras, pas à vol d'oiseau :
    une main ramenée au menton ne doit pas perdre son poignet)."""
    near = near or (lambda i: math.dist(poly[i], S) < rad)
    keep = [not (near(i) and _inside(p, torso)) for i, p in enumerate(poly)]
    if all(keep):
        return loop(poly)
    i0 = keep.index(False)
    Q, K = poly[i0:] + poly[:i0], keep[i0:] + keep[:i0]
    out, run = "", []
    for p, k in zip(Q + Q[:1], K + K[:1]):
        if k:
            run.append(p)
        elif run:
            out += brush(run, w, taper=(False, False)) if len(run) > 1 else ""
            run = []
    if run and len(run) > 1:
        out += brush(run, w, taper=(False, False))
    return out


class ToonPerson(Person):
    """Même interface que kit.Person ; dessin du nouveau générateur."""

    # -- tête ------------------------------------------------------------------------------
    def _hair(self, cv, hc):
        """(arrière, avant, bord des cheveux, oreille visible) dans la boîte 100 × 100 du pen."""
        h = self.hair
        back, front, edge, ear = "", "", None, True
        dark = shade(hc, 0.8)
        mass = bez((13, 66), (6, 50), (8, 24), (30, 15), (48, 9), (68, 14), (70, 25), (70.5, 28.5), (67, 29.5), (63, 27),
                   (57, 23), (48, 23), (41, 25.5), (36, 28), (31, 32), (29, 39), (26, 46), (24, 54), (21, 60), (18, 62), (15, 65), (13, 66), n=16)
        short = bez((15, 60), (6, 48), (8, 24), (30, 15), (48, 9), (68, 14), (70, 24), (70, 27), (66, 27.5), (62, 25.5),
                    (56, 22), (47, 22.5), (40, 25), (34, 29), (30, 34), (28, 42), (26, 48), (24, 54), (22, 56), (20, 58), (17, 59.5), (15, 60), n=16)
        slick = bez((14, 64), (8, 48), (9, 22), (30, 13), (44, 7), (64, 10), (71, 24), (72, 28), (68, 30), (63, 28),
                    (56, 25), (44, 26), (35, 33), (30, 37), (27, 46), (24, 58), (22, 62), (18, 66), (14, 64), n=16)

        def solid(P, col=hc):
            return shape(P, col) + loop(P, 1.0)

        if h in ("short", "bun", "ponytail", "long", "bob", "slick", "spiky", "afro"):
            P = {"slick": slick, "short": short, "spiky": short}.get(h, mass)
            if h == "spiky":   # mèches en pointes sur le dessus
                top = [(10, 36), (12, 22), (18, 14), (22, 6), (28, 13), (34, 4), (40, 11), (47, 3), (52, 11), (60, 6), (63, 15), (71, 14), (70, 27)]
                P = top + short[short.index(min(short[len(short) // 2:], key=lambda q: abs(q[0] - 66) + abs(q[1] - 27.5))):]
            if h == "afro":
                back += solid(egg(38, 36, 36, 30, 32))
            if h == "bun":
                front += solid(egg(28, 13, 12, 10))
            if h == "ponytail":
                tail = bez((16, 34), (2, 40), (-2, 62), (4, 84), (10, 74), (13, 56), (16, 34), n=12)
                back += solid(tail) + brush(bez((8, 44), (4, 56), (4, 68), (6, 78), n=8), 0.6, dark, hl=True)
            if h == "long":
                back += solid(bez((20, 26), (2, 36), (0, 80), (4, 104), (14, 108), (24, 106), (26, 96), (22, 70), (24, 40), (20, 26), n=14))
            if h == "bob":
                back += solid(bez((18, 26), (3, 36), (2, 66), (8, 86), (18, 90), (26, 86), (26, 76), (22, 56), (24, 38), (18, 26), n=14))
            front += shape(P, hc) + loop(P, 1.0)
            front += brush(bez((22, 30), (30, 21), (42, 18), (52, 19), n=12), 1.4, shade(hc, 1.45), 'opacity="0.7"', hl=True)
            if self.streak:
                front += shape(bez((34, 20), (44, 12), (58, 11), (68, 21), (60, 17), (50, 17), (42, 22), (38, 25), (33, 27), (30, 29), n=12), "#cfd2d4")
            edge = P
        elif h in ("bald", "receding"):
            ring = (bez((14, 66), (6, 52), (8, 34), (16, 26), (20, 32), (17, 44), (21, 56), (19, 64), (17, 66), (14, 66), n=12) if h == "bald" else
                    bez((14, 66), (5, 48), (10, 22), (34, 14), (32, 20), (24, 28), (20, 44), (21, 58), (17, 64), (14, 66), n=12))
            front += solid(ring)
            edge = ring
        elif h == "hijab":
            back += shape(egg(40, 50, 34, 42, 52), hc) + loop(egg(40, 50, 34, 42, 52), 1.1)
            band = bez((26, 24), (40, 10), (64, 12), (72, 30), (66, 26), (52, 22), (40, 26), (32, 34), (28, 50), (28, 80),
                       (22, 96), (18, 86), (20, 60), (22, 40), (24, 30), (26, 24), n=12)
            front += shape(band, hc) + loop(band, 1.0) + brush(bez((30, 40), (34, 30), (48, 24), (62, 25), n=10), 0.7, dark, hl=True)
            ear = False
        return back, front, edge, ear

    def _expr(self, cv, bc, eyes_xy):
        """Expression de kit.Person → paupières, bouche et sourcils du pen."""
        e = "sleep" if self.sleep else self.expr
        (x1, x2) = eyes_xy
        lift = {"surprised": -5, "o": -5, "shocked": -6, "worried": -2, "nervous": -2, "sad": -2, "angry": 0}.get(e, -3)
        eyes = {"laugh": "sourire", "grin": "sourire", "wink": "sourire", "sly": "rusé", "worried": "inquiet", "nervous": "inquiet",
                "sad": "inquiet", "surprised": "surpris", "o": "surpris", "shocked": "surpris", "sleep": "dort", "tired": "rusé"}.get(e, "calme")
        mouth = {"smile": "sourire", "laugh": "rire", "grin": "rire", "talk": "parle", "o": "o", "surprised": "o", "shocked": "o",
                 "worried": "moue", "nervous": "moue", "sad": "moue", "sly": "rictus", "wink": "sourire", "thinking": "moue",
                 "yawn": "o"}.get(e, "neutre")
        if e == "neutral" and self.neutral_smile:
            mouth = "sourire"
        y0 = 38 + (2 if e == "angry" else 0)
        if e in ("worried", "nervous", "sad"):
            b = brow(cv, bc, x1 - 10, y0, x1 + 5, y0 - 4.5, -2, 2.4) + brow(cv, bc, x2 - 6, y0 - 4.5, x2 + 9, y0, -2, 2.2)
        elif e == "angry":
            b = brow(cv, bc, x1 - 10, y0 - 3, x1 + 5, y0 + 1, -1.5, 2.6) + brow(cv, bc, x2 - 6, y0 + 1, x2 + 9, y0 - 3, -1.5, 2.4)
        else:
            dy = 4 if e in ("surprised", "o", "shocked") else 0
            b = brow(cv, bc, x1 - 10, y0 - dy, x1 + 5, y0 - 1 - dy, lift, 2.4) + brow(cv, bc, x2 - 6, y0 - 1 - dy, x2 + 9, y0 - dy, lift, 2.2)
        return eyes, mouth, b

    def _toon_head(self, cv):
        sk = self.skin
        skd = shade(sk, 0.86)
        hc = self.hair_color
        light = hc in (HAIR.get("blanc"), HAIR.get("gris"), "#e6dfd2")
        bc = "#6e665c" if light else shade(hc, 0.8)
        if self.hair == "hijab":
            bc = "#3a2a22"
        if self.back:
            return self._back_head(sk, hc)
        hair_back, hair_front, edge, ear = self._hair(cv, hc)
        gl = self.glasses
        eye_x, eye_r = ((39.5, 61), (8.6, 8.0)) if gl else ((41, 59), (10.6, 10.6))
        eyes, mouth_k, brows = self._expr(cv, bc, eye_x)
        dy = 5 if self.mustache else 0
        mouth = mouth_shape(mouth_k, dy) if mouth_k in ("sourire", "rictus", "o", "moue") else extra_mouth(mouth_k, dy)
        extra_face, extra_top = "", ""
        if self.beard_style and self.hair != "hijab":
            extra_face += beard(cv, self.beard_style, hc)
        if self.mustache:
            mouth += handlebar(hc)
        if gl:
            frame = gl if isinstance(gl, str) else "#3a3a42"
            extra_top += glasses(cv, frame, eye_x, eye_r, tuck=edge)
        if self.glasses_up and not gl:   # lunettes remontées sur la tête (et cherchées partout…)
            for cx_ in (37, 55):
                ring = egg(cx_, 22, 7, 5.2)
                extra_top += shape(ring, "#ffffff", 'fill-opacity="0.25"') + loop(ring, 1.4, "#3a3a42")
            extra_top += brush([(44, 21.5), (48, 21.5)], 1.3, "#3a3a42", taper=(False, False))
        if self.hat:
            extra_top += hat(self.hat)
        nose = nose_shape(cv, sk, skd, "pointu" if self.nose == "pointy" else "rond", (eye_x[1], 50, eye_r[1]))
        face = {"jaw": (45, 69, 25, 36, 24, -15), "neck": (22, 48), "with_neck": False, "hair_edge": edge, "no_ear": not ear}
        if self.nose == "pointy":
            face["jaw"] = (45, 70, 23.5, 36, 26, -15)
        pup = (6, 0) if not gl else (4, 0.5)
        if self.expr == "thinking":
            pup = (pup[0] - 1, -3)
        return toon_head(cv, sk, skd, eyes=eyes, mouth=mouth, brows=brows, nose=nose, face=face, pupils=pup,
                         hair_back=hair_back, hair_front=hair_front, extra_face=extra_face, extra_top=extra_top,
                         eye_x=eye_x, eye_r=eye_r)

    def _back_head(self, sk, hc):
        """Tête vue de dos : crâne, nuque, oreilles, cheveux (ou foulard)."""
        o = ""
        for ex in (14, 70):
            ear = egg(ex, 62, 7, 9)
            o += shape(ear, sk) + loop(ear, 1.0)
        skull = egg(42, 52, 29, 34, 38)
        o += shape(skull, sk) + loop(skull, 1.2)
        h = self.hair
        if h == "hijab":
            P = egg(42, 54, 33, 40, 50)
            return shape(P, hc) + loop(P, 1.2)
        if h == "afro":
            P = egg(42, 40, 36, 32, 34)
            return o + shape(P, hc) + loop(P, 1.2)
        if h in ("bald", "receding"):
            P = bez((13, 62), (14, 74), (30, 78), (42, 78), (54, 78), (70, 74), (71, 62), (60, 70), (24, 70), (13, 62), n=12)
            return o + shape(P, hc) + loop(P, 1.0)
        low = {"long": 104, "bob": 86}.get(h, 74)
        P = bez((13, 60), (10, 30), (26, 16), (42, 16), (58, 16), (74, 30), (71, 60), (72, low - 6), (60, low), (42, low),
                (24, low), (12, low - 6), (13, 60), n=14)
        o += shape(P, hc) + loop(P, 1.2) + brush(bez((30, 26), (38, 22), (48, 22), (56, 26), n=8), 1.4, shade(hc, 1.45), 'opacity="0.7"', hl=True)
        if h == "bun":
            o += shape(egg(42, 18, 11, 9), hc) + loop(egg(42, 18, 11, 9), 1.0)
        if h == "ponytail":
            t = bez((36, 40), (30, 60), (34, 90), (42, 96), (50, 90), (52, 60), (46, 40), n=10)
            o += shape(t, hc) + loop(t, 1.0)
        return o

    # -- corps -------------------------------------------------------------------------------
    def _torso_pts(self):
        """Contour du buste dans le repère du squelette (avec l'inclinaison)."""
        B = self.B
        T, sh, wa, hi, be = B["T"], B["sh"], B["wa"], B["hi"], B["belly"]
        y0 = -T
        o = self.outfit
        hem = {"labcoat": B["th"] * 1.1, "coat": B["th"] * 1.15, "cardigan": 9}.get(o, 7 if self.jacket else 2)
        fl = 6 if hem > 20 else 0
        P = bez((-sh + 6, y0 - 1), (-2, y0 - 2.5), (2, y0 - 2.5), (sh - 6, y0 - 1),
                (sh, y0 + 0.5), (sh + 0.5, y0 + 5), (sh, y0 + 10),
                (sh, y0 + 0.45 * T), (wa + be, y0 + 0.66 * T), (hi + fl, hem),
                (hi * 0.3, hem + 1.5), (-hi * 0.3, hem + 1.5), (-hi - fl, hem),
                (-wa - be * 0.25, y0 + 0.66 * T), (-sh, y0 + 0.45 * T), (-sh, y0 + 10),
                (-sh - 0.5, y0 + 5), (-sh, y0 + 0.5), (-sh + 6, y0 - 1), n=10)
        return [self._tw(p) for p in P], hem

    def _body(self, cv, light):
        """Buste : aplat, ombre propre du côté opposé à la lumière, encolure, cravate, badge…"""
        B = self.B
        T, sh = B["T"], B["sh"]
        y0 = -T
        P, hem = self._torso_pts()
        self.torso_poly = P
        col = "#f4f2ec" if self.outfit == "labcoat" else (self.jacket or self.top)
        o = shape(P, col)
        # ombre propre : bande du côté opposé à la lumière (lumière en haut à gauche de la scène)
        sd = light   # +1 : ombre à droite dans le repère du personnage
        band = [self._tw(p) for p in bez((sd * (sh - 8), y0 + 4), (sd * (sh - 10), y0 + 0.5 * T), (sd * (sh - 8), y0 + 0.8 * T),
                                         (sd * (sh - 6), hem + 4), (sd * (sh + 6), hem + 4), (sd * (sh + 6), y0 + 4), (sd * (sh - 8), y0 + 4), n=8)]
        o += shape(band, shade(col, 0.84), cv.clip(P))
        tw = self._tw
        if self.back:
            return o + loop(P)
        outfit = self.outfit
        open_front = outfit in ("labcoat", "coat", "cardigan") or self.jacket
        if open_front:
            inner = self.top if (self.jacket or outfit != "labcoat") else "#cfe3e1"
            vb = y0 + (24 if outfit != "cardigan" else hem - y0 - 2)
            V = [tw((-5, y0 - 1.5)), tw((5, y0 - 1.5)), tw((1.5, vb))]
            o += shape(V, inner)
            if self.tie:
                tie = [tw(p) for p in bez((-1.6, y0 + 1), (0, y0), (0, y0), (1.6, y0 + 1), (2.6, y0 + 12), (2.8, y0 + 19), (0.2, y0 + 25), (-2.4, y0 + 19), (-2.2, y0 + 12), (-1.6, y0 + 1), n=6)]
                o += shape(tie, self.tie) + loop(tie, 0.7)
            for sg in (-1, 1):   # revers : du col au bas du V, ils s'arrêtent sur le contour
                lap = [tw(p) for p in bez((sg * 5, y0 - 4), (sg * 9, y0 + 8), (sg * 6, y0 + 14), (sg * 1.5, vb), n=8)]
                o += shape(lap + [tw((sg * 5, vb)), tw((sg * 7, y0 - 1.5))], col) + brush(touch(lap, P, "start", over=0.5), 0.9, taper=(False, True))
            if hem > 20:
                o += brush([tw((1.5, vb)), tw((2.5, hem + 1))], 0.9, taper=(False, False))
        elif outfit == "sweater":
            nk = [tw(p) for p in bez((-6, y0 - 1.5), (-3, y0 + 4.5), (3, y0 + 4.5), (6, y0 - 1.5), n=8)]
            o += shape(nk + [tw((0, y0 - 3))], shade(col, 0.88)) + brush(nk, 0.9)
            o += brush([tw((-B["hi"] + 1, hem - 4)), tw((B["hi"] - 1, hem - 4))], 0.8, shade(col, 0.7), hl=True)
        else:   # chemise / t-shirt : petit col
            for sg in (-1, 1):
                c = [tw((sg * 6.5, y0 - 1.5)), tw((0, y0 + 3.5)), tw((sg * 1.5, y0 + 8)), tw((sg * 6.5, y0 - 1.5))]
                o += shape(c, shade(col, 1.12)) + loop(c[:-1], 0.8)
        if self.scarf:
            sc = [tw(p) for p in bez((-9, y0 - 1), (0, y0 + 7), (9, y0 - 1), (8, y0 + 4), (0, y0 + 12), (-8, y0 + 4), (-9, y0 - 1), n=6)]
            end = [tw(p) for p in bez((3, y0 + 5), (8, y0 + 12), (9, y0 + 22), (5, y0 + 27), (2, y0 + 20), (1, y0 + 12), (3, y0 + 5), n=6)]
            o += shape(end, self.scarf) + loop(end, 0.8) + shape(sc, self.scarf) + loop(sc, 0.8)
        if self.vest:
            for sg in (-1, 1):
                pv = [tw(p) for p in ((sg * (sh - 0.5), y0 + 6), (sg * 5, y0), (sg * 4, hem - 1), (sg * (B["hi"] - 0.5), hem - 1))]
                o += shape(pv, "#d6df3c", cv.clip(P)) + brush([tw((sg * (sh - 1), y0 + 0.6 * T)), tw((sg * 5, y0 + 0.6 * T))], 2.4, "#f4f4f0", hl=True)
        if self.bowtie:
            bw = [tw(p) for p in ((0, y0 + 2), (-6, y0 - 1), (-6, y0 + 5))], [tw(p) for p in ((0, y0 + 2), (6, y0 - 1), (6, y0 + 5))]
            o += "".join(shape(q, self.bowtie) + loop(q, 0.7) for q in bw)
        if self.pin:
            px_, py_ = sh * 0.6, y0 + 13
            fox = [tw(p) for p in ((px_ - 3.5, py_), (px_ + 3.5, py_), (px_, py_ + 5.5))]
            o += shape(fox, "#d4a537") + loop(fox, 0.6)
        if self.stetho:   # stéthoscope autour du cou : signe des professionnels de santé
            for a, m, b in (((-7, y0 - 6), (-7.5, y0 + 6), (-5, y0 + 15)), ((7.5, y0 - 6), (8, y0 + 8), (5, y0 + 19))):
                tube = bez(tw(a), tw(m), tw(m), tw(b), n=10)
                if hits(tube, P):
                    o += brush(meet(tube, P, "start"), 1.3, "#3a3a42", taper=(False, False))
            ear = [tw(p) for p in ((-6.4, y0 + 14), (-3.6, y0 + 14), (-3.6, y0 + 16.4), (-6.4, y0 + 16.4))]
            disc = egg(*tw((5, y0 + 21.5)), 2.8, 2.8)
            o += shape(ear, "#3a3a42") + shape(disc, "#c9ccd1") + loop(disc, 0.8)
        if self.badge:
            for a, b in (((-6, y0 - 6), (1.5, y0 + 26)), ((7, y0 - 6), (2.5, y0 + 26))):
                lan = [tw(a), tw(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 2)), tw(b)]
                lan = bez(lan[0], lan[1], lan[1], lan[2], n=10)
                if hits(lan, P):
                    o += brush(meet(lan, P, "start"), 1.2, self.badge, taper=(False, False))
            card = [tw(p) for p in ((-2.5, y0 + 25), (7.5, y0 + 25), (7.5, y0 + 36), (-2.5, y0 + 36))]
            o += shape(card, "#fbf6ec") + shape(card[:2] + [tw((7.5, y0 + 29)), tw((-2.5, y0 + 29))], self.badge) + loop(card, 0.8)
        return o + loop(P)

    def _legs_toon(self, light):
        """Jambes d'un seul tenant (hanche → genou → cheville), chaussures cernées ; jupe ou bassin."""
        B, out = self.B, []
        lw = B["lw"]
        pants = self.legwear != "skirt"
        hx, hy = self.hip
        for side in ("L", "R"):   # L : jambe du fond, dessinée d'abord, plus sombre
            Hj, K, A, a2 = self.legs[side]
            if side == "L" and not self.sit and not self.walk:
                # pied du fond : plus loin dans la pièce → plus haut et un peu à droite (projection oblique)
                dz = 5.0
                A = (A[0] + DX * dz, A[1] - DY * dz)
                K = (K[0] + DX * dz * 0.5, K[1] - DY * dz * 0.5)
                self.legs[side] = (Hj, K, A, a2)
            dark = side == "L"
            col = self.bottom if pants else self.skin
            col = shade(col, 0.82) if dark else col
            w0, w1 = (lw * 1.15, lw * 0.8) if pants else (lw * 0.75, lw * 0.52)
            poly, l, r = limb(Hj, K, A, w0, w1, r=2.5)
            out.append(shape(poly, col) + loop(poly))
            sh_c = shade(self.shoes, 0.85) if dark else self.shoes
            rr = max(0, -a2) * 0.5 if not self.sit else 0
            shoe = [rot(p, rr) for p in bez((-5, -2.5), (-6.5, 4), (-1, 6), (6, 6), (12, 6), (14.5, 3), (12.5, -0.5), (9, -3), (2, -4.5), (-5, -2.5), n=8)]
            shoe = [(A[0] + x, A[1] + y) for x, y in shoe]
            out.append(shape(shoe, sh_c) + loop(shoe, 1.0) + brush([(A[0] + 1, A[1] - 1.5), (A[0] + 7, A[1] - 0.5)], 0.6, shade(sh_c, 1.6), hl=True))
        hi, T = B["hi"], B["T"]
        tw = self._tw
        if pants:
            P = [tw(p) for p in bez((-hi, -6), (-hi * 0.3, -7), (hi * 0.3, -7), (hi, -6), (hi * 1.02, 0), (hi * 0.97, 5), (hi * 0.95, 8),
                                    (hi * 0.3, 15), (-hi * 0.3, 15), (-hi * 0.95, 8), (-hi * 0.97, 5), (-hi * 1.02, 0), (-hi, -6), n=6)]
            out.append(shape(P, self.bottom) + loop(P))
        elif self.sit:
            K = self.legs["R"][1]
            P = [tw((-hi, -6)), tw((hi, -6)), (K[0] + 7, K[1] - 3), (K[0] + 8, K[1] + 9), tw((-hi, 10))]
            out.append(shape(P, self.bottom) + loop(P))
        else:
            P = [tw(p) for p in bez((-hi, -8), (0, -9), (0, -9), (hi, -8), (hi + 3, 8), (hi + 6, 22), (hi + 7, 30), (0, 33), (0, 33), (-hi - 7, 30),
                                    (-hi - 6, 22), (-hi - 3, 8), (-hi, -8), n=8)]
            out.append(shape(P, self.bottom) + loop(P))
        return "".join(out)

    def _arm_toon(self, side, light):
        """Bras d'un seul tenant + main ; reprend la cinématique de kit.Person._arm."""
        B = self.B
        sj = B["sj"]
        S = self._tw((-sj if side == "L" else sj, -B["T"] + 7))
        e_old, h_old = self.arms[side]
        S_old = (-13 if side == "L" else 13, -105)
        k = (B["au"] + B["af"]) / 43.0
        swing = 0
        if self.walk and self.arms_name == "down":
            swing = (14 if side == "L" else -14) * self.walk
        tgt = (S[0] + (h_old[0] - S_old[0]) * k, S[1] + (h_old[1] - S_old[1]) * k)
        hint = (S[0] + (e_old[0] - S_old[0]) * k, S[1] + (e_old[1] - S_old[1]) * k)
        sg = -1 if side == "L" else 1
        if tgt[1] > S[1] + 18 and (tgt[0] - self.hip[0]) * sg < B["sh"] + 2.5 and (h_old[0] - S_old[0]) * sg > -6:
            tgt = (self.hip[0] + sg * (B["sh"] + 2.5), tgt[1])
            hint = (self.hip[0] + sg * (B["sh"] + 4.5), hint[1])
        if swing:
            tgt = rot(tgt, -swing, S)
            hint = rot(hint, -swing, S)
        E, H = ik(S, tgt, B["au"], B["af"], hint)
        if self.arms_name == "chin" and side == "R":
            # main au menton : coude baissé devant le buste (bras raccourci par la perspective),
            # plutôt que le coude à l'horizontale que donne la cinématique dans le plan
            E = (S[0] + sg * 1.5, S[1] + B["au"] * 0.6)
        self.hands[side] = H
        col = "#f4f2ec" if self.outfit == "labcoat" else (self.jacket or self.top)
        skin = self.skin
        if side == "L":
            col, skin = shade(col, 0.86), shade(skin, 0.92)
        aw = B["aw"]
        o = ""
        if self.outfit == "tshirt" and not self.jacket:
            poly, _, _ = limb(S, E, H, aw * 1.0, aw * 0.72)
            o += shape(poly, skin) + loop(poly)
            # manche courte : bras court d'un seul tenant (épaule → mi-bras), par-dessus
            mid = (S[0] + (E[0] - S[0]) * 0.55, S[1] + (E[1] - S[1]) * 0.55)
            sl, le, ri = limb(S, ((S[0] + mid[0]) / 2, (S[1] + mid[1]) / 2), mid, aw * 1.25, aw * 1.1)
            o += shape(sl, col)
            o += (sleeve_outline(sl, S, aw * 1.3, self.torso_poly, near=near_shoulder(le, ri, aw * 1.2))
                  if side == "R" and not self.back else loop(sl))
        else:
            poly, le, ri = limb(S, E, H, aw * 1.15, aw * 0.85)
            o += shape(poly, col)
            o += (sleeve_outline(poly, S, aw * 1.3, self.torso_poly, near=near_shoulder(le, ri, aw * 1.2))
                  if side == "R" and not self.back else loop(poly))
        kind = self.hand_kinds[0 if side == "L" else 1]
        if self.back and kind in ("relaxed", "hold", "pen"):
            kind = "relaxed"
        if kind != "hidden":
            ang = math.degrees(math.atan2(H[1] - E[1], H[0] - E[0]))
            o += hand_toon(H, ang, kind, self.skin if side == "R" else shade(self.skin, 0.92))
        return o

    def render(self, x, y, facing=1, s=1.0):
        s = s * self.height
        self.hip, self.legs, self.lean_eff = self._rig()
        cv = Canvas(_uid())
        light = facing   # lumière en haut à gauche de la scène : ombre propre à droite à l'écran
        parts = []
        if not self.sit:
            parts.append(f'<g transform="scale({facing},1)">' + shadow_floor() + "</g>")
        if self.wheelchair:
            ro, ri = egg(-6, -24, 24, 24, n=72), egg(-6, -24, 20, 20, n=72)
            frame = [(-24, -90), (-20, -90), (-20, -52), (17, -52), (24, -10), (20, -9), (14.5, -48), (-24, -48)]
            parts.append(f'<path d="M{pts(ro)}Z M{pts(ri[::-1])}Z" fill="#2a2a30" fill-rule="evenodd"/>' + loop(ro, 0.8) + loop(ri, 0.8)
                         + "".join(shape(sp, "#8a8a8a") + loop(sp, 0.4) for sp in (
                             [rot(q, a, (-6, -24)) for q in ((-6.6, -24), (-5.4, -24), (-5.4, -3.5), (-6.6, -3.5))] for a in (0, 120, 240)))
                         + shape(egg(-6, -24, 3, 3), "#8a8a8a") + loop(egg(-6, -24, 3, 3), 0.6)
                         + shape(frame, "#3c3c46") + loop(frame, 0.8)
                         + shape(egg(22, -6, 6, 6), "#3c3c46") + loop(egg(22, -6, 6, 6), 1.0))
        legs = self._legs_toon(light)
        body = self._body(cv, light)
        arm_l, arm_r = self._arm_toon("L", light), self._arm_toon("R", light)
        head = self._head_group(cv)
        if self.back:
            content = legs + arm_l + arm_r + body + head
        else:
            content = legs + arm_l + head[0] + body + head[1] + arm_r
        parts.append(content)
        g = (f'<g class="toon"><defs>{"".join(cv.defs)}</defs>'
             f'<g transform="translate({f(x)},{f(y)}) scale({f(s * facing)},{f(s)})">{"".join(parts)}</g></g>')
        self.screen_hands = {k: (x + v[0] * s * facing, y + v[1] * s) for k, v in self.hands.items()}
        self._place = (x, y, facing, s)
        return "<!--toon-->" + g + "<!--/toon-->"

    def head_at(self, hx, hy):
        """Position à l'écran d'un point de la boîte 100 de la tête (après render) : pour poser un accessoire
        (masque, casque, voile…) sur la tête quelle que soit sa pose. Repères : yeux (41..59, 50), front (44, 30),
        haut du crâne (41, 14), bouche (54, 74)."""
        r, bx, by, cx, cy, le, kx, ky, m = self._head_tf
        x, y, facing, s = self._place
        if m:
            hx = 88 - hx
        p = rot(((hx - 44) * kx, (hy - 56) * ky), le)
        p = rot((p[0] + cx, p[1] + cy), r, (bx, by))
        return (x + p[0] * s * facing, y + p[1] * s)

    def _head_group(self, cv):
        """(cou, tête) placés sur le buste. La tête du pen (boîte 100) est ramenée à l'échelle du squelette."""
        B = self.B
        sx, sy = HEADS[self.headshape]
        hs = B["hs"] * HEAD_K
        k = 0.44 * hs
        cx, cy = self._tw((2, -B["T"] - 19 - 15.5 * (hs * sy - 1) * 0.8))
        r = -self.lean_eff * 0.6 + (self.htilt if not self.sleep else 0) * 0.6 + (self.head_tilt or 0)
        # point (44, 56) de la boîte ↦ centre de la tête
        top_local = self._tw((0, -B["T"] + 4))
        nb = 56 + (top_local[1] - cy) / (k * sy)     # bas du cou, dans la boîte, sous le haut du buste
        old_k = toon.WIDTH_K
        toon.WIDTH_K = HEAD_LINE_K
        try:
            neck = "" if self.back else neck_shape(cv, self.skin, shade(self.skin, 0.86), 22, 48, nb)
            neck = neck if not self.back else ""
            hd = self._toon_head(cv)
        finally:
            toon.WIDTH_K = old_k
        mirror = ' translate(88,0) scale(-1,1)' if (self.look == -1 and not self.back) else ""
        # la tête pivote à la base du cou (posée sur le buste) : le bas du cou reste caché dans le col,
        # et cou + tête gardent le même repère (l'oreille reste accrochée au trait du cou)
        bx, by = self._tw((1, -B["T"] + 2))
        tr = (f'rotate({f(r)} {f(bx)} {f(by)}) translate({f(cx)},{f(cy)}) rotate({f(self.lean_eff)}) '
              f'scale({f(k * sx)},{f(k * sy)}) translate(-44,-56)')
        self._head_tf = (r, bx, by, cx, cy, self.lean_eff, k * sx, k * sy, bool(mirror))
        neck_g = f'<g transform="{tr}{mirror}">{neck}</g>' if neck else ""
        head_g = f'<g transform="{tr}{mirror}">{hd}</g>'
        if self.back:
            return neck_g + head_g
        return neck_g, head_g


# --------------------------------------------------------------------------------------------
# Pièces de tête et mains supplémentaires (boîte 100 du pen)
# --------------------------------------------------------------------------------------------
def extra_mouth(kind, dy=0):
    g = f'<g transform="translate(0,{dy})">' if dy else "<g>"
    if kind == "rire":     # bouche ouverte en D
        P = bez((44, 70), (50, 72.5), (58, 72.5), (64, 69), (63, 77), (57, 81), (51, 80), (46, 77), (44.5, 73), (44, 70), n=12)
        return g + shape(P, "#7a2f2a") + shape(bez((47, 75.5), (51, 74), (57, 74), (61, 76), (57, 80), (51, 80), (47, 75.5), n=8), "#c8655a") + loop(P, 0.9) + "</g>"
    if kind == "parle":
        P = egg(54, 74, 3.6, 2.4, 3.2)
        return g + shape(P, "#7a2f2a") + loop(P, 0.9) + "</g>"
    # neutre : petit trait légèrement relevé
    return g + brush(bez((47, 74), (51, 75.2), (56, 75), (60, 73.6), n=12), ramp((0, 0.4), (0.5, 0.75), (1, 0.4))) + "</g>"


def handlebar(m):
    P1 = bez((57, 71), (52, 74.5), (44, 74.5), (39, 70), (37, 67.5), (37.5, 65), (40, 65.5), (41, 68.5), (46, 70.5), (52, 69.5), (55, 68.5), (57, 69), (57, 71), n=12)
    P2 = bez((57, 71), (63, 74.5), (72, 74), (76, 69.5), (78, 67), (77.5, 64.5), (75.5, 65.5), (74.5, 68.5), (68, 70.5), (62, 69.5), (59, 68.5), (57, 69), (57, 71), n=12)
    return "".join(shape(P, m) + loop(P, 0.6) for P in (P1, P2))


def beard(cv, style, hc):
    jaw = egg(45, 69, 25, 36, 24, rot=-15, about=(45, 63))
    if style == "goatee":
        P = egg(53, 86, 6, 5, 6)
        return shape(P, hc) + loop(P, 0.6)
    region = bez((20, 70), (30, 78), (44, 80), (56, 79), (66, 77), (74, 72), (76, 66), (80, 80), (70, 100), (46, 102), (24, 92), (21, 80), (20, 70), n=12)
    op = 'opacity="0.35"' if style == "stubble" else ""
    out = shape(region, hc, f'{op} {cv.clip(jaw)}')
    if style == "short":
        out = shape(region, hc, f'opacity="0.75" {cv.clip(jaw)}')
    return out


def hat(kind):
    if kind == "party":
        P = [(36, 18), (58, 16), (49, -16)]
        return (shape(P, "#e9c46a") + loop(P, 1.0) + brush([(40, 8), (55, 5)], 2.2, "#c8553d", hl=True)
                + brush([(44, -2), (52, -4)], 2.0, "#c8553d", hl=True) + shape(egg(49, -18, 3.6, 3.6), "#c8553d") + loop(egg(49, -18, 3.6, 3.6), 0.8))
    if kind == "beret":
        P = bez((8, 30), (8, 6), (62, 0), (74, 22), (60, 20), (30, 22), (8, 30), n=12)
        return shape(egg(40, 5, 2.4, 2.4), "#6b2f4a") + loop(egg(40, 5, 2.4, 2.4), 0.8) + shape(P, "#6b2f4a") + loop(P, 1.0)
    if kind == "fedora":
        crown = bez((16, 26), (16, -4), (70, -6), (68, 24), n=12)
        brim = egg(42, 26, 38, 6)
        return (shape(crown + [(16, 26)], "#4a3f3a") + loop(crown + [(16, 26)], 1.0) + shape([(16, 18), (68, 16), (68, 23), (16, 25)], "#7a1f2b")
                + shape(brim, "#4a3f3a") + loop(brim, 1.0))
    if kind == "cap":
        crown = bez((10, 32), (8, 4), (66, 0), (72, 26), n=12)
        visor = bez((66, 22), (80, 22), (92, 28), (90, 31), (80, 31), (68, 30), (66, 22), n=6)
        return shape(crown + [(10, 32)], "#7a1f2b") + loop(crown + [(10, 32)], 1.0) + shape(visor, "#5e1520") + loop(visor, 1.0)
    if kind == "beanie":
        crown = bez((10, 30), (8, 0), (70, -4), (72, 28), n=12)
        rim = [(8, 22), (73, 20), (74, 30), (9, 32)]
        return (shape(crown + [(10, 30)], "#7a1f2b") + loop(crown + [(10, 30)], 1.0) + shape(rim, "#9b2a38") + loop(rim, 1.0)
                + shape(egg(40, 1, 6, 6), "#7a1f2b") + loop(egg(40, 1, 6, 6), 0.8))
    return ""


def hand_toon(H, ang, kind, skin):
    """Main du pen à l'échelle du squelette, au bout de l'avant-bras (H), orientée selon l'avant-bras."""
    s = 0.48
    a = math.radians(ang)
    cx, cy = H[0] + math.cos(a) * 3.2, H[1] + math.sin(a) * 3.2
    tk = {"relaxed": "rest", "fist": "rest", "hold": "hold", "pen": "hold", "shake": "hold", "palmup": "open",
          "open": "open", "point": "rest", "shush": "rest", "thumbsup": "rest"}.get(kind, "rest")
    angle = ang - 90 if tk == "rest" else (ang - 40 if tk == "open" else ang)
    g = toon_hand(cx, cy, skin, angle, tk, s)
    if kind in ("point", "shush", "thumbsup"):
        # doigt (ou pouce) tendu, dessiné d'un seul contour fermé
        d = {"point": 0, "shush": -90, "thumbsup": -90}[kind]
        if kind == "thumbsup":
            dx, dy = 0, -1          # pouce vers le haut, quel que soit le bras
        else:
            dx, dy = math.cos(a + math.radians(d)), math.sin(a + math.radians(d))
        fx, fy = cx + dx * 5, cy + dy * 5
        fing = egg(fx, fy, 3.6, 1.4, rot=math.degrees(math.atan2(dy, dx)))
        g += shape(fing, skin) + loop(fing, 0.7)
    if kind == "pen":
        pen = [(cx + 1.4, cy + 1.6), (cx + 2.6, cy + 2.4), (cx + 9.8, cy - 6.8), (cx + 8.6, cy - 7.6)]
        g += shape(pen, "#2f4858") + loop(pen, 0.5)
    return g


# --------------------------------------------------------------------------------------------
def use_toon():
    """Les personnages créés ensuite (Person, rand_person, corrupter, workstation) sont des ToonPerson."""
    import campus
    kit.Person = ToonPerson
    campus.Person = ToonPerson
    return ToonPerson
