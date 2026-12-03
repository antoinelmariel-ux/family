"""Tests des personnages dessinés à la main (kit/toon.py).

Géométrie : yeux dans la tête, pupilles dans les yeux et sous la paupière, verres de lunettes qui ne se
chevauchent pas, mains et accessoires bien attachés.
SVG : document valide, ids uniques, références résolues, pas de filtre de tremblé, pas de NaN.
Rendu : pas de morceau qui flotte, pas de changement visuel non voulu (images de référence).
"""
import math
import re
import xml.etree.ElementTree as ET

import pytest

from conftest import render, components, compare_to_baseline
import toon
from toon import Canvas, CHARACTERS

CASES = [(n, e) for n, c in CHARACTERS.items() for e in c["exprs"]]
BG = (0, 255, 0)   # fond vert vif, absent des palettes


def build(name, expr, part="head", prefix="t"):
    cv = Canvas(prefix)
    svg = CHARACTERS[name][part](cv, expr)
    return cv, svg


def inside(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1:
            c = not c
    return c


def dist_to_poly(pt, poly):
    best = math.inf
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0, min(1, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / ((dx * dx + dy * dy) or 1e-9)))
        best = min(best, math.dist(pt, (x1 + t * dx, y1 + t * dy)))
    return best


def doc(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 360" width="480" height="1080">'
            f'<defs>{defs}</defs><rect width="160" height="360" fill="rgb{BG}"/>{body}</svg>')


# --- géométrie -------------------------------------------------------------------------------
@pytest.mark.parametrize("name,expr", CASES)
def test_les_yeux_sont_dans_la_tete(name, expr):
    cv, _ = build(name, expr)
    head_polys = cv.meta["skull"] + cv.meta["face"]
    for ex, ey, r in cv.meta["eyes"]:
        for k in range(24):
            p = (ex + r * math.cos(k * math.pi / 12), ey + r * math.sin(k * math.pi / 12))
            ok = any(inside(p, P) for P in head_polys) or min(dist_to_poly(p, P) for P in head_polys) < 1.5
            assert ok, f"{name}/{expr} : l'œil ({ex}, {ey}) déborde de la tête en {p}"


@pytest.mark.parametrize("name,expr", CASES)
def test_les_pupilles_sont_dans_les_yeux_et_visibles(name, expr):
    cv, _ = build(name, expr)
    eyes = sorted(cv.meta["eyes"])
    for (px, py, pr), (ex, ey, er) in zip(sorted(cv.meta["pupils"]), eyes):
        assert math.dist((px, py), (ex, ey)) + pr <= er - 0.4, f"{name}/{expr} : pupille hors de l'œil"
        for (xa, a), (xb, b) in cv.meta.get("lid", []):
            y_lid = a + (b - a) * (px - xa) / (xb - xa)
            assert py > y_lid + 0.5, f"{name}/{expr} : pupille cachée par la paupière"


@pytest.mark.parametrize("name,expr", CASES)
def test_les_verres_ne_se_chevauchent_pas(name, expr):
    cv, _ = build(name, expr)
    lenses = sorted(cv.meta.get("lenses", []))
    if not lenses:
        pytest.skip("pas de lunettes")
    for (x1, y1, rx1, ry1), (x2, y2, rx2, ry2) in zip(lenses, lenses[1:]):
        gap = (x2 - rx2) - (x1 + rx1)
        assert gap >= 1.0, f"{name}/{expr} : verres qui se chevauchent (écart {gap:.1f})"
    # chaque œil tient dans son verre
    for (ex, ey, er), (lx, ly, lrx, lry) in zip(sorted(cv.meta["eyes"]), lenses):
        for k in range(24):
            px, py = ex + er * math.cos(k * math.pi / 12), ey + er * math.sin(k * math.pi / 12)
            assert ((px - lx) / lrx) ** 2 + ((py - ly) / lry) ** 2 <= 1.0001, f"{name}/{expr} : l'œil dépasse du verre"
    # le pont relie les deux verres
    (bl, br), = cv.meta["bridge"]
    assert abs(bl[0] - (lenses[0][0] + lenses[0][2])) < 0.5 and abs(br[0] - (lenses[1][0] - lenses[1][2])) < 0.5


@pytest.mark.parametrize("name", CHARACTERS)
def test_mains_et_accessoires_attaches(name):
    for part in ("head", "full"):
        cv, _ = build(name, CHARACTERS[name]["exprs"][0], part)
        for label, a, b, tol in cv.meta.get("attach", []):
            assert math.dist(a, b) <= tol, f"{name} : {label} détaché ({math.dist(a, b):.1f} > {tol})"


# --- SVG -------------------------------------------------------------------------------------
@pytest.mark.parametrize("name,expr", CASES)
def test_svg_valide_sans_tremble(name, expr):
    for part in ("head", "full"):
        cv, svg = build(name, expr, part)
        assert not re.search(r"nan|inf", svg, re.I), f"{name}/{expr} : coordonnée invalide"
        assert "filter" not in svg, f"{name}/{expr} : filtre appliqué au personnage (le dessin doit rester net)"
        ET.fromstring(doc(svg, "".join(cv.defs)))


def test_ids_uniques_et_references_resolues():
    """Plusieurs personnages dans un même document : aucun id en double, chaque url(#…) existe."""
    body, defs = "", ""
    for i, (name, expr) in enumerate(CASES):
        for part in ("head", "full"):
            cv, svg = build(name, expr, part, prefix=f"p{i}{part}")
            body, defs = body + svg, defs + "".join(cv.defs)
    svg = doc(body, defs)
    ids = re.findall(r'\bid="([^"]+)"', svg)
    assert len(ids) == len(set(ids)), "ids en double"
    missing = set(re.findall(r"url\(#([^)]+)\)", svg)) - set(ids)
    assert not missing, f"références introuvables : {sorted(missing)[:5]}"


# --- rendu -----------------------------------------------------------------------------------
@pytest.mark.parametrize("name,expr", CASES)
def test_aucun_morceau_ne_flotte(name, expr):
    """Le personnage rendu seul forme un seul bloc : rien ne flotte (verre, boucle d'oreille, nœud…)."""
    for part, scale in (("head", 4), ("full", 3)):
        cv, svg = build(name, expr, part)
        img = render(doc(f'<g transform="translate(20,5)">{svg}</g>', "".join(cv.defs)), f"flotte_{name}_{expr}_{part}", 1)
        parts = components(img, BG)
        assert len(parts) == 1, f"{name}/{expr}/{part} : {len(parts)} morceaux séparés, tailles {parts[:6]}"


@pytest.mark.parametrize("name", CHARACTERS)
def test_pas_de_changement_visuel(name):
    c = CHARACTERS[name]
    body, defs = "", ""
    for i, e in enumerate(c["exprs"]):
        cv = Canvas(f"r{i}")
        body += f'<g transform="translate({i * 110},0)">{c["head"](cv, e)}</g>'
        defs += "".join(cv.defs)
    cv = Canvas("rf")
    body += f'<g transform="translate({len(c["exprs"]) * 110},5)">{c["full"](cv, c["exprs"][0])}</g>'
    defs += "".join(cv.defs)
    w = len(c["exprs"]) * 110 + 160
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 360" width="{w * 2}" height="720">'
           f'<defs>{defs}</defs><rect width="{w}" height="360" fill="#e9eef2"/>{body}</svg>')
    compare_to_baseline(render(svg, f"regression_{name}"), f"{name}")
