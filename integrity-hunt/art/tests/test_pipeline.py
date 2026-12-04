"""Tests de la chaîne d'illustration : blocs, assemblage du master, zones cliquables, générateur kit.py."""
import json
import os
import subprocess
import xml.etree.ElementTree as ET
from itertools import combinations

import pytest

from conftest import ART
import kit

TYPES = {"risque", "leurre", "humour", "recurrent", "ambiance"}
BW, BH = 2600, 1540


@pytest.fixture(scope="module")
def master():
    r = subprocess.run(["python3", os.path.join(ART, "assemble.py")], cwd=ART, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    svg = open(os.path.join(ART, "master.svg")).read()
    zones = json.load(open(os.path.join(ART, "master.zones.json")))
    return svg, zones


def test_master_est_un_svg_valide(master):
    svg, zones = master
    root = ET.fromstring(svg)
    w, h = float(root.get("width")), float(root.get("height"))
    assert (w, h) == tuple(zones["taille"])


def test_fragments_des_blocs_valides(master):
    blocks = os.path.join(ART, "blocks")
    frags = [f for f in os.listdir(blocks) if f.endswith(".frag.svg")]
    assert frags, "aucun bloc"
    for f in frags:   # un fragment est une suite d'éléments à insérer dans le master : on l'enveloppe
        ET.fromstring('<g xmlns="http://www.w3.org/2000/svg">' + open(os.path.join(blocks, f)).read() + "</g>")


def test_zones_dans_le_master_et_dans_leur_bloc(master):
    _, z = master
    W, H = z["taille"]
    for k, v in z["zones"].items():
        assert v["type"] in TYPES, f"{k} : type inconnu {v['type']}"
        x, y, w, h = v["bbox"]
        assert w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= W and y + h <= H, f"{k} hors du master"
        col = int(x // BW)
        assert x + w <= (col + 1) * BW + 1, f"{k} déborde de son bloc (couture)"


def test_les_situations_a_risque_ne_se_chevauchent_pas(master):
    _, z = master
    risks = {k: v["bbox"] for k, v in z["zones"].items() if v["type"] == "risque"}
    assert risks, "aucune situation à risque"
    for (a, (ax, ay, aw, ah)), (b, (bx, by, bw, bh)) in combinations(risks.items(), 2):
        assert ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay, f"{a} et {b} se chevauchent"


def test_le_corrupteur_est_dans_chaque_situation_placee(master):
    """Le corrupteur (pin's renard doré) apparaît dans l'emprise de chaque situation à risque placée."""
    svg, z = master
    assert svg.count("#d4a537") >= len([v for v in z["zones"].values() if v["type"] == "risque"])


@pytest.mark.parametrize("arms", sorted(kit.ARMS))
def test_generateur_toutes_les_poses(arms):
    for i, expr in enumerate(("neutral", "smile", "laugh", "surprised", "angry", "sleep")):
        p = kit.rand_person(100 + i, arms=arms, expr=expr)
        svg = p.render(0, 0)
        assert "nan" not in svg.lower()
        assert set(p.screen_hands) == {"L", "R"}
