"""Tests des personnages de scène du nouveau générateur (kit/toonperson.py) et du bloc 01 qui les utilise.

- toutes les poses (ARMS), assis, de dos, en marche, fauteuil, sieste, coiffures, chapeaux : SVG valide, net
  (aucun filtre), d'un seul tenant ;
- jonctions : contours fermés, aucun trait qui sort du dessin ;
- perspective : pied du fond plus haut, ombre au sol projetée comme le sol de la pièce ;
- lumière : ombre propre du côté droit de l'écran, quel que soit le sens du personnage ;
- nez et lunettes : de trois quarts, le nez passe devant le verre du fond et derrière le verre proche ;
- blocs : tous les personnages viennent du nouveau générateur ; décor et personnages nets (pas de tremblé).
"""
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np
import pytest

from conftest import ART, render, components, nose_and_lenses
from lines import Lines

sys.path.insert(0, os.path.join(ART, "kit"))
import kit  # noqa: E402
import toonperson  # noqa: E402
from toonperson import ToonPerson, shadow_floor  # noqa: E402

BG = (0, 255, 0)
HAIRS = ["short", "long", "bob", "bun", "ponytail", "afro", "bald", "receding", "spiky", "hijab", "slick"]
POSES = ([dict(arms=a) for a in kit.ARMS]
         + [dict(hair=h, arms="down") for h in HAIRS]
         + [dict(sit=True, arms="type"), dict(sit=True, back=True, arms="type"), dict(walk=1, arms="carry"),
            dict(sit=True, wheelchair=True, arms="type"), dict(sit=True, sleep=True, head_tilt=22, arms="down"),
            dict(back=True, arms="cheer"), dict(look=-1, arms="offer"), dict(lean=28, arms="down")]
         + [dict(hat=h) for h in ("party", "beret", "fedora", "cap", "beanie")]
         + [dict(glasses=True, beard=True, jacket="#2f4858", tie="#a44a3f", badge="#3d5a80", scarf="#e2552b"),
            dict(outfit="tshirt", arms="point"), dict(outfit="labcoat"), dict(outfit="sweater"), dict(outfit="cardigan"),
            dict(legwear="skirt", outfit="dress"), dict(vest=True, hat="cap"), dict(bowtie="#7a1f2b", pin=True),
            dict(stetho=True, badge="#4f8a5a"), dict(stetho=True, outfit="labcoat", arms="explain"), dict(glasses_up=True, arms="chin")])
IDS = [",".join(f"{k}={v}" for k, v in p.items()) for p in POSES]


def person(i, **kw):
    base = dict(hair="short", hair_color="#4d311f", skin=kit.SKIN[2], top="#c8553d", bottom="#2f3a4a", shoes="#2a211c")
    base.update(kw)
    return ToonPerson(500 + i, **base)


def doc(body, w=120, h=200, ox=-60, oy=-185, px=4):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{ox} {oy} {w} {h}" width="{w * px}" height="{h * px}">'
            f'<rect class="bg" x="{ox}" y="{oy}" width="{w}" height="{h}" fill="rgb{BG}"/>{body}</svg>')


def no_shadow(svg):
    """Retire l'ombre au sol (elle n'est pas cernée) pour les tests de contour."""
    return re.sub(r'<g transform="scale\(-?1,1\)"><polygon[^>]*opacity="0.13"/></g>', "", svg)


@pytest.mark.parametrize("i,kw", list(enumerate(POSES)), ids=IDS)
def test_svg_valide_net_et_d_un_seul_tenant(i, kw):
    p = person(i, **kw)
    svg = p.render(0, 0, 1 if i % 2 else -1, 1.0)
    assert not re.search(r"nan|inf", svg, re.I)
    assert "filter" not in svg, "un personnage du nouveau générateur ne doit pas être filtré"
    ET.fromstring(doc(svg))
    assert set(p.screen_hands) == {"L", "R"}
    img = render(doc(no_shadow(svg), px=3), f"tp_bloc_{i}", 1)
    parts = components(img, BG)
    assert len(parts) == 1, f"{IDS[i]} : {len(parts)} morceaux séparés {parts[:5]}"


@pytest.mark.parametrize("i,kw", list(enumerate(POSES)), ids=IDS)
def test_jonctions(i, kw):
    """Contours fermés et aucun trait qui sort du dessin (rendu ×8 : 8 pixels par unité du squelette)."""
    p = person(i, **kw)
    svg = no_shadow(p.render(0, 0, 1, 1.0))
    L = Lines(doc(svg), f"tp_traits_{i}", 4, 2)
    at = lambda x, y: f"({x / L.u - 60:.1f}, {y / L.u - 185:.1f})"
    bad = L.open_contours(min_len=1.0)
    assert not bad, f"{IDS[i]} : contour ouvert en " + ", ".join(f"{at(x, y)} sur {n:.1f}" for n, x, y in bad)
    bad = L.overshoots(reach=1.0, min_len=0.6)
    assert not bad, f"{IDS[i]} : trait qui sort du dessin en " + ", ".join(at(x, y) for _, x, y in bad)


def test_pied_du_fond_plus_haut():
    """Projection oblique : le pied du fond (plus loin dans la pièce) est plus haut et un peu à droite."""
    p = person(0, arms="down")
    p.render(0, 0, 1, 1.0)
    (aL, aR) = p.legs["L"][2], p.legs["R"][2]
    assert aL[1] < aR[1] - 2, f"pied du fond pas plus haut : {aL} / {aR}"


def test_ombre_au_sol_projetee():
    """L'ombre est un disque du sol projeté : son point le plus loin (le plus haut) est décalé vers la droite
    de DX/DY fois sa hauteur, comme les lignes de fuite de la pièce."""
    P = [tuple(map(float, q.split(","))) for q in re.search(r'points="([^"]+)"', shadow_floor()).group(1).split()]
    top = min(P, key=lambda q: q[1])
    bottom = max(P, key=lambda q: q[1])
    slope = (top[0] - bottom[0]) / (bottom[1] - top[1])
    assert abs(slope - toonperson.DX / toonperson.DY) < 0.05, f"ombre non projetée (pente {slope:.2f})"


@pytest.mark.parametrize("facing", (1, -1))
def test_lumiere_venue_du_haut_a_gauche(facing):
    """L'ombre propre du buste est à droite de l'écran, que le personnage regarde à droite ou à gauche."""
    p = person(1, arms="down", top="#c8c8c8", badge=None, glasses=False)
    svg = p.render(0, 0, facing, 1.0)
    img = np.asarray(render(doc(svg, px=4), f"tp_lumiere_{facing}", 1)).astype(int)
    lum = img @ np.array([0.3, 0.59, 0.11])
    y = int((-75 + 185) * 4)          # à mi-hauteur du buste
    cloth = (np.abs(img[y] - img[y].mean(axis=0) * 0 - [200, 200, 200]).sum(axis=1) < 70) | (lum[y] > 140) & (img[y][:, 1] < 230)
    runs, start = [], None
    for x, c in enumerate(list(cloth) + [False]):
        if c and start is None:
            start = x
        elif not c and start is not None:
            runs.append((x - start, start, x))
            start = None
    w, a, b = max(runs)                 # le buste : la plus large plage de tissu sur la ligne
    assert w > 40, "buste introuvable"
    left, right = lum[y, a:a + w // 3].mean(), lum[y, b - w // 3:b].mean()
    assert right < left - 8, f"ombre propre du mauvais côté (gauche {left:.0f}, droite {right:.0f})"


@pytest.mark.parametrize("kw,facing", [(dict(), 1), (dict(), -1), (dict(lean=20), 1), (dict(look=-1, arms="offer"), 1),
                                       (dict(head_tilt=15), -1), (dict(sit=True, arms="type"), 1)])
def test_head_at_suit_la_tete(kw, facing):
    """head_at() (pour poser masque, casque, voile…) tombe bien sur la tête dessinée : le point (35, 50)
    est dans le blanc de l'œil proche, quelle que soit la pose."""
    p = person(3, **dict(dict(arms="down", glasses=False, expr="neutral"), **kw))
    svg = no_shadow(p.render(0, 0, facing, 1.0))
    x, y = p.head_at(35, 50)
    img = np.asarray(render(doc(svg, px=8), f"tp_head_at_{len(kw)}_{facing}_{sorted(kw)}", 1)).astype(int)
    c = img[int(round((y + 185) * 8)), int(round((x + 60) * 8))]
    assert (c > 235).all(), f"head_at(35, 50) n'est pas dans l'œil : couleur {c} en ({x:.1f}, {y:.1f})"


GLASSES = [dict(), dict(nose="pointy"), dict(expr="smile"), dict(expr="surprised"), dict(expr="worried"), dict(look=-1, arms="offer"),
           dict(lean=20), dict(head_tilt=15), dict(sit=True, arms="type"), dict(mustache="handlebar"), dict(hair="hijab"),
           dict(hat="fedora"), dict(beard=True, nose="pointy")]


@pytest.mark.parametrize("i,kw", list(enumerate(GLASSES)), ids=[",".join(f"{k}={v}" for k, v in p.items()) or "base" for p in GLASSES])
def test_le_nez_passe_devant_le_verre_du_fond(i, kw):
    """De trois quarts, le nez avance devant l'œil du fond : là où il recouvre le verre du fond, il le cache.
    Le verre proche, lui, est devant le nez : le nez n'en cache rien."""
    p = person(40 + i, **dict(dict(glasses=True, arms="down"), **kw))
    svg = no_shadow(p.render(0, 0, 1, 1.0))
    over, hidden, near_hidden, near = nose_and_lenses(doc(svg, px=8), f"tp_nez_{i}")
    assert near > 200, "verre proche introuvable"
    assert over <= 3, f"le cercle du verre du fond passe sur le nez ({over} pixels)"
    assert near_hidden <= 0.02 * near, f"le nez cache le verre proche ({near_hidden} pixels)"
    if i == 0:
        assert hidden > 30, "cas de base : le nez devrait recouvrir une partie du verre du fond"


BLOCKS = {"01": "bloc01_admin.py", "02": "bloc02_admin_est.py", "03": "bloc03_congres.py", "04": "bloc04_labo.py",
          "05": "bloc05_admin_bas.py", "06": "bloc06_admin_hall.py", "07": "bloc07_restaurant.py", "08": "bloc08_production.py",
          "09": "bloc09_allees.py", "10": "bloc10_jardins.py", "11": "bloc11_quai.py", "12": "bloc12_entrepot.py"}
MIN_TOONS = {"01": 40, "02": 40, "03": 40, "04": 40}     # lignes 2 et 3 : blocs plus aérés (cf. README, densité)


@pytest.fixture(scope="module", params=sorted(BLOCKS))
def bloc(request):
    n = request.param
    subprocess.run([sys.executable, os.path.join(ART, "blocks", BLOCKS[n])], check=True, capture_output=True)
    return n, open(os.path.join(ART, "blocks", f"bloc{n}.svg"), encoding="utf-8").read()


def test_bloc_nouveau_generateur_et_decor_net(bloc):
    """Tous les personnages d'un bloc viennent du nouveau générateur ; ni eux ni le décor ne sont tremblés."""
    n, svg = bloc
    root = ET.fromstring(svg)
    toons = [e for e in root.iter() if e.get("class") == "toon"]
    assert len(toons) >= MIN_TOONS.get(n, 15), f"bloc {n} : seulement {len(toons)} personnages du nouveau générateur"
    assert 'filter="url(#ink)"' not in svg, f"bloc {n} : il reste du trait tremblé"
    assert "<!--toon-->" in svg
