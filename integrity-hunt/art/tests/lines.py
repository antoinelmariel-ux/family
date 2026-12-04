"""Analyse des traits d'un personnage rendu : contours ouverts, traits qui dépassent, raccords ratés.

On rend trois fois le même SVG (kit/inspect.js) : tout, traits seuls, aplats seuls. Les traits sont les
polygones « .ln » produits par toon.brush() (et les contours stroke= des formes).
"""
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from conftest import ART, OUT

BG = np.array([0, 255, 0])


def inspect(svg, name, scale=2):
    os.makedirs(OUT, exist_ok=True)
    src, pre = os.path.join(OUT, name + ".svg"), os.path.join(OUT, name)
    open(src, "w").write(svg)
    subprocess.run(["node", os.path.join(ART, "kit", "inspect.js"), src, pre, str(scale)], check=True, capture_output=True)
    load = lambda k: np.asarray(Image.open(f"{pre}.{k}.png").convert("RGB")).astype(int)
    return load("full"), load("ink"), load("fill"), json.load(open(pre + ".json"))


def not_bg(img, tol=60):
    return np.abs(img - BG).sum(axis=2) > tol


def dilate(m, r):
    m = m.copy()
    for _ in range(r):
        n = m.copy()
        n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
        m = n
    return m


def blobs(mask, min_px):
    """Composantes 8-connexes d'un masque : liste de (nombre de pixels, x moyen, y moyen)."""
    seen = np.zeros_like(mask)
    H, W = mask.shape
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, px = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            px.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
        if len(px) >= min_px:
            a = np.array(px)
            out.append((len(px), a[:, 1].mean(), a[:, 0].mean()))
    return out


class Lines:
    def __init__(self, svg, name, unit, scale=2):
        """unit : pixels de l'image par unité de dessin (largeur image / largeur viewBox × échelle)."""
        self.full, self.ink, self.fill, self.strokes = inspect(svg, name, scale)
        self.u = unit * scale
        self.name = name
        self.F = not_bg(self.fill)
        # trait visible : présent dans le rendu « traits seuls » et qui change le rendu complet par
        # rapport aux aplats seuls (un trait recouvert par un aplat ne change rien)
        self.I = not_bg(self.ink) & (np.abs(self.full - self.fill).sum(axis=2) > 30)
        self.B = ~not_bg(self.full)
        self.D = (self.fill @ np.array([0.3, 0.59, 0.11]) < 50) & self.F

    def where(self, x, y):
        return f"({x / self.u:.1f}, {y / self.u:.1f})"

    def open_contours(self, min_len=1.5):
        """Aplat qui touche le fond sans trait entre les deux, sur plus de min_len unités."""
        touch = self.F & ~dilate(self.I, 1) & dilate(self.B, 1)
        return [(n / self.u, x, y) for n, x, y in blobs(touch, int(min_len * self.u))]

    def overshoots(self, reach=1.3, min_len=0.8):
        """Trait qui sort de la silhouette des aplats de plus de reach unités (pointe, crochet, bavure)."""
        stray = self.I & ~dilate(self.F, int(round(reach * self.u)))
        return [(n, x, y) for n, x, y in blobs(stray, int((min_len * self.u) ** 2 / 4))]

    def _gap(self, k, p, R):
        """Distance (unités) d'un point au trait visible le plus proche autre que le trait k, dans un rayon R."""
        x, y = p
        r = int(math.ceil(R * self.u)) + 2
        H, W = self.I.shape
        x0, y0, x1, y1 = max(0, int(x) - r), max(0, int(y) - r), min(W, int(x) + r + 1), min(H, int(y) + r + 1)
        own = Image.new("1", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(own).polygon([(a - x0, b - y0) for a, b in self.strokes[k]["poly"]], fill=1)
        # cible : un trait visible, ou un aplat très sombre (cheveux, sourcil, moustache) qui fait office de trait
        m = (self.I | self.D)[y0:y1, x0:x1] & ~dilate(np.asarray(own, dtype=bool), 2)
        ys, xs = np.nonzero(m)
        if not len(xs):
            return math.inf
        # écart mesuré depuis le bord de l'encre du trait k (demi-largeur à ce bout + l'épaississement de 2 px)
        P = self.strokes[k]["poly"]
        a, b = (P[0], P[-1]) if math.dist(P[0], p) < math.dist(P[len(P) // 2 - 1], p) else (P[len(P) // 2 - 1], P[len(P) // 2])
        half = math.dist(a, b) / 2
        return max(0.0, float(np.sqrt((xs + x0 - x) ** 2 + (ys + y0 - y) ** 2).min()) - half - 2) / self.u

    def near_misses(self, lo=0.25, hi=1.5):
        """Extrémité de trait visible qui s'arrête juste avant un autre trait visible (raccord raté) :
        écart (entre les bords des deux encres) de lo à hi unités : ni collé (jonction) ni franchement libre."""
        bad = []
        for k, s in enumerate(self.strokes):
            if not s["ends"] or s["hl"]:
                continue
            for e in s["ends"]:
                if not self._visible(e):
                    continue    # extrémité cachée sous un aplat : pas visible, pas de raccord à juger
                g = self._gap(k, e, hi + 0.5)
                if lo < g < hi:
                    bad.append((g, *e))
        return bad

    # --- analyse le long des traits -----------------------------------------------------------
    def _centre(self, s, step=0.15):
        """Axe du trait, rééchantillonné tous les `step` unités (pour ne sauter aucun trait fin croisé)."""
        P = np.array(s["poly"])
        n = len(P) // 2
        C = (P[:n] + P[::-1][:n]) / 2
        out = [C[0]]
        for a, b in zip(C, C[1:]):
            k = max(1, int(np.ceil(np.hypot(*(b - a)) / (step * self.u))))
            out += [a + (b - a) * i / k for i in range(1, k + 1)]
        return np.array(out)

    def _inside_other(self, k, pts, polys):
        """Pour chaque point : est-il sur un autre trait, et ce trait est-il visible à cet endroit
        (pas recouvert par un aplat dessiné après lui) ? On regarde l'encre visible du trait j autour du
        point, hors du trait k lui-même."""
        out = []
        r = int(round(1.2 * self.u))
        H, W = self.I.shape
        for p in pts:
            hit = False
            for j, P in enumerate(polys):
                if j == k or poly_dist(p, P) > 0:
                    continue
                x0, y0 = max(0, int(p[0]) - r), max(0, int(p[1]) - r)
                x1, y1 = min(W, int(p[0]) + r + 1), min(H, int(p[1]) + r + 1)
                mj, mk = Image.new("1", (x1 - x0, y1 - y0), 0), Image.new("1", (x1 - x0, y1 - y0), 0)
                ImageDraw.Draw(mj).polygon([(a - x0, b - y0) for a, b in P], fill=1)
                ImageDraw.Draw(mk).polygon([(a - x0, b - y0) for a, b in polys[k]], fill=1)
                # (le trait k est un peu épaissi : son anticrénelage ne doit pas compter comme encre de j)
                if (np.asarray(mj, dtype=bool) & ~dilate(np.asarray(mk, dtype=bool), 2) & self.I[y0:y1, x0:x1]).any():
                    hit = True
                    break
            out.append(hit)
        return np.array(out)

    def _visible(self, p):
        x, y = int(round(p[0])), int(round(p[1]))
        H, W = self.I.shape
        return 0 <= y < H and 0 <= x < W and self.I[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()

    def tails(self, stub=(0.6, 8.0), hook=(0.5, 4.0), touch=0.25):
        """Défauts aux extrémités des traits, en suivant chaque trait depuis son bout :
        - « bout qui dépasse » : le trait croise un autre trait puis le dépasse d'un bout visible
          (stub unités, et au plus 30 % de sa longueur) au lieu de s'arrêter dessus ;
        - « crochet » : un trait de contour (qui borde le fond) se termine par un petit retour vers
          l'intérieur (hook unités) qui ne s'appuie sur aucun autre trait."""
        polys = [np.array(s["poly"]) for s in self.strokes]
        Bd = dilate(self.B, int(round(1.0 * self.u)))
        H, W = self.B.shape
        on_edge = lambda p: 0 <= int(p[1]) < H and 0 <= int(p[0]) < W and Bd[int(p[1]), int(p[0])]
        out = []
        for k, s in enumerate(self.strokes):
            if not s["ends"] or s["hl"]:
                continue
            C = self._centre(s)
            for C_end in (C, C[::-1]):
                if not self._visible(C_end[0]):
                    continue
                if self._gap(k, C_end[0], 1.0) <= touch:
                    continue    # s'arrête sur un autre trait : jonction
                seg = np.sqrt((np.diff(C_end, axis=0) ** 2).sum(axis=1))
                L = np.concatenate([[0], np.cumsum(seg)]) / self.u
                inside = self._inside_other(k, C_end[L <= min(stub[1], 0.3 * L[-1]) + 3], polys)
                hit = np.nonzero(inside)[0]
                # le trait croise l'autre puis CONTINUE au-delà (sinon c'est un trait qui s'arrête dessus)
                crosses = len(hit) and not inside[hit[0]:].all() and L[-1] - L[hit[0]] > 2 * L[hit[0]]
                if crosses and stub[0] < L[hit[0]] <= min(stub[1], 0.3 * L[-1]):
                    tail = C_end[:hit[0]]
                    if all(self._visible(p) for p in tail[::4]):
                        out.append(("bout qui dépasse", L[hit[0]], *C_end[0]))
                        continue
                edge = np.array([on_edge(p) for p in C_end])
                # seulement pour un vrai trait de contour (qui borde le fond sur au moins 3 unités)
                if edge.sum() * 0.15 >= 3 and not edge[0]:
                    first = np.nonzero(edge)[0][0]
                    if hook[0] < L[first] <= hook[1]:
                        out.append(("crochet", L[first], *C_end[0]))
        return out


def poly_dist(p, P):
    """Distance d'un point à un polygone plein (0 à l'intérieur)."""
    x, y = p
    A, Bp = P, np.roll(P, -1, axis=0)
    d = Bp - A
    t = np.clip(((x - A[:, 0]) * d[:, 0] + (y - A[:, 1]) * d[:, 1]) / np.maximum((d ** 2).sum(axis=1), 1e-9), 0, 1)
    proj = A + d * t[:, None]
    dist = np.sqrt(((proj - [x, y]) ** 2).sum(axis=1)).min()
    cross = ((A[:, 1] > y) != (Bp[:, 1] > y)) & (x < (Bp[:, 0] - A[:, 0]) * (y - A[:, 1]) / np.where(Bp[:, 1] == A[:, 1], 1e-9, Bp[:, 1] - A[:, 1]) + A[:, 0])
    return 0.0 if cross.sum() % 2 else dist
