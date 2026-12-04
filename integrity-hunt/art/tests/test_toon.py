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

from conftest import render, components, compare_to_baseline, nose_and_lenses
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
def test_le_nez_passe_devant_le_verre_du_fond(name, expr):
    """De trois quarts, le nez cache la partie du verre du fond qu'il recouvre, et rien du verre proche."""
    cv, svg = build(name, expr)
    if "far-lens" not in svg:
        pytest.skip("pas de lunettes")
    over, hidden, near_hidden, near = nose_and_lenses(doc(svg, "".join(cv.defs)), f"nez_{name}_{expr}", 2)
    assert near > 200, "verre proche introuvable"
    assert over <= 3, f"le cercle du verre du fond passe sur le nez ({over} pixels)"
    assert hidden > 30, "le nez devrait recouvrir une partie du verre du fond"
    assert near_hidden <= 0.02 * near, f"le nez cache le verre proche ({near_hidden} pixels)"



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


# --- jonctions des traits ------------------------------------------------------------------
from lines import Lines

_LINES = {}


def lines_of(name, expr, part):
    """Analyse des traits (rendu ×8 : 8 pixels par unité), mise en cache par personnage."""
    key = (name, expr, part)
    if key not in _LINES:
        cv, body = build(name, expr, part, prefix="j")
        vb, w, h = ("-10 90 150 260", 150, 260) if part == "full" else ("-5 -5 110 125", 110, 125)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w * 4}" height="{h * 4}">'
               f'<defs>{"".join(cv.defs)}</defs><rect class="bg" x="-50" y="-50" width="400" height="500" fill="rgb{BG}"/>{body}</svg>')
        L = Lines(svg, f"traits_{name}_{expr}_{part}", 4, 2)
        L.origin = (-10, 90) if part == "full" else (-5, -5)
        _LINES[key] = L
    return _LINES[key]


JCASES = [(n, e, "head") for n, e in CASES] + [(n, CHARACTERS[n]["exprs"][0], "full") for n in CHARACTERS]


def _at(L, x, y):
    return f"({x / L.u + L.origin[0]:.1f}, {y / L.u + L.origin[1]:.1f})"


@pytest.mark.parametrize("name,expr,part", JCASES)
def test_contours_fermes(name, expr, part):
    """Un aplat ne touche jamais le fond sans trait entre les deux (contour ouvert, trou entre deux pièces)."""
    L = lines_of(name, expr, part)
    bad = [(n, x, y) for n, x, y in L.open_contours()
           if not (part == "head" and y / L.u + L.origin[1] > 104)]     # tête seule : le bas du cou est coupé
    assert not bad, f"{name}/{expr}/{part} : contour ouvert en " + ", ".join(f"{_at(L, x, y)} sur {n:.1f}" for n, x, y in bad)


@pytest.mark.parametrize("name,expr,part", JCASES)
def test_aucun_trait_ne_sort_du_dessin(name, expr, part):
    """Pas de pointe, de crochet ni de bavure de trait dans le vide."""
    L = lines_of(name, expr, part)
    bad = L.overshoots()
    assert not bad, f"{name}/{expr}/{part} : trait qui sort du dessin en " + ", ".join(_at(L, x, y) for _, x, y in bad)


@pytest.mark.parametrize("name,expr,part", JCASES)
def test_raccords_nets(name, expr, part):
    """Un trait qui finit près d’un autre doit le toucher : pas d’écart visible (0,25 à 1,5 unité entre les encres)."""
    L = lines_of(name, expr, part)
    bad = L.near_misses()
    assert not bad, f"{name}/{expr}/{part} : raccord raté en " + ", ".join(f"{_at(L, x, y)} (écart {g:.2f})" for g, x, y in bad)


@pytest.mark.parametrize("name,expr,part", JCASES)
def test_ni_bout_qui_depasse_ni_crochet(name, expr, part):
    """Un trait s'arrête sur celui qu'il rejoint (pas de petit bout au-delà) ; un contour ne finit pas
    par un petit retour vers l'intérieur qui ne s'appuie sur rien."""
    L = lines_of(name, expr, part)
    bad = L.tails()
    assert not bad, f"{name}/{expr}/{part} : " + ", ".join(f"{k} en {_at(L, x, y)} ({v:.1f})" for k, v, x, y in bad)


@pytest.mark.parametrize("name", CHARACTERS)
def test_jonctions_construites(name):
    """Les jonctions calculées (épaule, emmanchure, oreille → cou, branche de lunettes) tombent bien
    sur le trait visé."""
    for part in ("head", "full"):
        cv, _ = build(name, CHARACTERS[name]["exprs"][0], part)
        for label, p, Q in cv.meta.get("joins", []):
            d = min(dist_to_poly(p, [a, b]) for a, b in zip(Q, Q[1:]))
            assert d < 0.05, f"{name} : {label} tombe à {d:.2f} du trait visé"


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
