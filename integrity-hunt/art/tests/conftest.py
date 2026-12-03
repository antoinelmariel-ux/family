"""Outils communs aux tests de l'illustration."""
import os
import subprocess
import sys
from collections import deque

import numpy as np
import pytest
from PIL import Image

ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ART, "kit"))
OUT = os.path.join(ART, "tests", "_out")          # images produites par les tests (ignorées par git)
BASE = os.path.join(ART, "tests", "baselines")    # images de référence (régénérer : UPDATE_BASELINES=1)


def render(svg, name, scale=1.0):
    """Rend un SVG en PNG avec le Chromium de Playwright (kit/render.js) et renvoie l'image RGB."""
    os.makedirs(OUT, exist_ok=True)
    src, png = os.path.join(OUT, name + ".svg"), os.path.join(OUT, name + ".png")
    open(src, "w").write(svg)
    subprocess.run(["node", os.path.join(ART, "kit", "render.js"), src, png, str(scale)], check=True, capture_output=True)
    return Image.open(png).convert("RGB")


def components(img, bg, tol=60, min_px=6):
    """Morceaux d'un dessin posé sur un fond uni : composantes connexes (8-voisinage) des pixels ≠ fond."""
    a = np.asarray(img).astype(int)
    fg = np.abs(a - np.array(bg)).sum(axis=2) > tol
    h, w = fg.shape
    seen = np.zeros_like(fg)
    sizes = []
    for y0, x0 in zip(*np.nonzero(fg)):
        if seen[y0, x0]:
            continue
        n, q = 0, deque([(y0, x0)])
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and fg[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        q.append((yy, xx))
        sizes.append(n)
    return sorted((s for s in sizes if s >= min_px), reverse=True)


def compare_to_baseline(img, name, mean_tol=0.3, frac_tol=0.001, px_tol=8):
    """Régression visuelle : écart moyen et part de pixels très différents par rapport à la référence."""
    ref_path = os.path.join(BASE, name + ".png")
    if os.environ.get("UPDATE_BASELINES") or not os.path.exists(ref_path):
        os.makedirs(BASE, exist_ok=True)
        img.save(ref_path)
        pytest.skip(f"référence {name} (re)créée")
    ref = Image.open(ref_path).convert("RGB")
    assert ref.size == img.size, f"{name} : taille {img.size} au lieu de {ref.size}"
    d = np.abs(np.asarray(img).astype(int) - np.asarray(ref).astype(int))
    mean, frac = d.mean(), (d.max(axis=2) > px_tol).mean()
    if mean > mean_tol or frac > frac_tol:
        Image.fromarray((np.clip(d * 4, 0, 255)).astype("uint8")).save(os.path.join(OUT, name + ".diff.png"))
    assert mean <= mean_tol and frac <= frac_tol, (
        f"{name} a changé : écart moyen {mean:.2f}, {frac:.2%} de pixels différents. "
        f"Voir tests/_out/{name}.diff.png ; si le changement est voulu : UPDATE_BASELINES=1 pytest")
