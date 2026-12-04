"""Fabrique les images du jeu à partir de l'illustration (art/) :

- assets/campus.webp           illustration web, 7 800 px de large (environ 1,6 Mo)
- assets/zones/<id>.webp       extrait agrandi de chaque scène cliquable (panneaux)
- assets/suspect.webp          portrait du suspect avec ses quatre repères (écran d'accueil)
- assets/chercheur.webp        le collègue qui cherche son badge (bonus)

Usage : python3 tools/make_assets.py   (après python3 art/assemble.py)
Dépendances : Pillow (avec WebP), node + Playwright (rendu des portraits SVG).
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "art")
OUT = os.path.join(ROOT, "assets")
WEB_W = 7800


def crop_box(x, y, w, h, W, H, ratio=4 / 3):
    """Cadre l'extrait : la scène, une marge autour, au format 4:3, sans sortir de l'image."""
    m = max(80, 0.35 * max(w, h))
    x0, y0, x1, y1 = x - m, y - m, x + w + m, y + h + m
    cw, ch = x1 - x0, y1 - y0
    if cw / ch < ratio:
        d = (ch * ratio - cw) / 2
        x0, x1 = x0 - d, x1 + d
    else:
        d = (cw / ratio - ch) / 2
        y0, y1 = y0 - d, y1 + d
    dx = max(0, -x0) - max(0, x1 - W)
    dy = max(0, -y0) - max(0, y1 - H)
    x0, x1, y0, y1 = x0 + dx, x1 + dx, y0 + dy, y1 + dy
    return [round(max(0, x0)), round(max(0, y0)), round(min(W, x1)), round(min(H, y1))]


def main():
    os.makedirs(os.path.join(OUT, "zones"), exist_ok=True)
    master = Image.open(os.path.join(ART, "previews", "master.jpg")).convert("RGB")
    W, H = master.size
    web = master.resize((WEB_W, round(WEB_W * H / W)), Image.LANCZOS)
    web.save(os.path.join(OUT, "campus.webp"), "WEBP", quality=80, method=6)
    zones = json.load(open(os.path.join(ART, "master.zones.json"), encoding="utf-8"))["zones"]
    crops = {}
    for zid, z in zones.items():
        box = crop_box(*z["bbox"], W, H)
        im = master.crop(box)
        im.thumbnail((960, 720), Image.LANCZOS)
        im.save(os.path.join(OUT, "zones", f"{zid}.webp"), "WEBP", quality=82, method=6)
        crops[zid] = box
    with open(os.path.join(OUT, "zones", "crops.json"), "w") as fh:
        json.dump(crops, fh, indent=1)
    for name in ("suspect", "chercheur"):
        subprocess.run([sys.executable, os.path.join(ART, "characters", "presentation.py")], check=True, capture_output=True)
        with tempfile.TemporaryDirectory() as tmp:
            png = os.path.join(tmp, name + ".png")
            subprocess.run(["node", os.path.join(ART, "kit", "render.js"), os.path.join(ART, "characters", name + ".svg"), png, "2"],
                           check=True, cwd=ART)
            Image.open(png).convert("RGB").save(os.path.join(OUT, name + ".webp"), "WEBP", quality=85, method=6)
    total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
    print(f"{len(zones)} extraits, illustration {os.path.getsize(os.path.join(OUT, 'campus.webp')) // 1024} Ko, total {total // 1024} Ko")


if __name__ == "__main__":
    main()
