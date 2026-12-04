"""Fabrique les images du jeu à partir de l'illustration (art/) :

- assets/campus.webp           illustration web, 7 800 px de large (environ 1,4 Mo)
- assets/suspect.webp          portrait du suspect avec ses quatre repères (écran d'accueil)
- assets/chercheur.webp        le collègue qui cherche son badge (bonus)

Usage : python3 tools/make_assets.py   (après python3 art/assemble.py)
Dépendances : Pillow (avec WebP), node + Playwright (rendu des portraits SVG).
"""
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


def main():
    os.makedirs(OUT, exist_ok=True)
    master = Image.open(os.path.join(ART, "previews", "master.jpg")).convert("RGB")
    W, H = master.size
    web = master.resize((WEB_W, round(WEB_W * H / W)), Image.LANCZOS)
    web.save(os.path.join(OUT, "campus.webp"), "WEBP", quality=80, method=6)
    subprocess.run([sys.executable, os.path.join(ART, "characters", "presentation.py")], check=True, capture_output=True)
    for name in ("suspect", "chercheur"):
        with tempfile.TemporaryDirectory() as tmp:
            png = os.path.join(tmp, name + ".png")
            subprocess.run(["node", os.path.join(ART, "kit", "render.js"), os.path.join(ART, "characters", name + ".svg"), png, "2"],
                           check=True, cwd=ART)
            Image.open(png).convert("RGB").save(os.path.join(OUT, name + ".webp"), "WEBP", quality=85, method=6)
    total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
    print(f"illustration {os.path.getsize(os.path.join(OUT, 'campus.webp')) // 1024} Ko, total {total // 1024} Ko")


if __name__ == "__main__":
    main()
