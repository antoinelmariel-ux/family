"""Tests du jeu généré par tools/build.py (dossier dist/).

- génération sans erreur, dans les six langues, en multi-fichiers et en monofichier ;
- aucune ligne de JavaScript, aucun attribut d'événement, aucune ressource extérieure ;
- chaque page porte la bonne langue, les 63 zones, des identifiants uniques ;
- textes complets : la vérification de build.py repère une clé manquante ;
- aucun lien interne (#…) : SharePoint, entre autres, les détourne vers un nouvel onglet ;
- parcours dans un navigateur, JavaScript désactivé : accueil, clic sur une scène, fiche, scène qui reste
  trouvée, fausse piste, compteur, règles, liste, bandeau de fin, bilan, « Recommencer » ; le même parcours
  dans une simulation de l'affichage SharePoint (cadre isolé, liens forcés vers un nouvel onglet).

Lancer : python3 -m pytest tests -q   (depuis integrity-hunt/ ; le parcours demande node + Playwright)
"""
import copy
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build  # noqa: E402

LANGS = {"fr": "fr", "en": "en", "de": "de", "es": "es", "es-mx": "es-MX", "nl-be": "nl-BE"}
ZONES = json.load(open(os.path.join(ROOT, "art", "master.zones.json"), encoding="utf-8"))["zones"]


@pytest.fixture(scope="module", autouse=True)
def built():
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py")], check=True, capture_output=True)


def pages():
    for d in LANGS:
        yield d, os.path.join(DIST, d, "index.html")
        yield d, os.path.join(DIST, "monofichier", f"integrity-hunt-{d}.html")


class Ids(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.lang = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if "id" in a:
            self.ids.append(a["id"])


@pytest.mark.parametrize("lang,path", list(pages()), ids=lambda v: os.path.relpath(v, DIST) if isinstance(v, str) and "/" in v else v)
def test_page_sans_javascript_et_complete(lang, path):
    src = open(path, encoding="utf-8").read()
    assert "<script" not in src.lower()
    assert not re.search(r"\son[a-z]+\s*=", src), "attribut d'événement (JavaScript) trouvé"
    assert "javascript:" not in src.lower()
    assert 'href="#' not in src, "lien interne : détourné par SharePoint vers un nouvel onglet"
    # aucune ressource extérieure (le seul « http » admis est l'espace de noms SVG du curseur loupe)
    assert set(re.findall(r"https?://[^\s\"')]+", src)) <= {"http://www.w3.org/2000/svg"}
    p = Ids()
    p.feed(src)
    assert p.lang == LANGS[lang]
    assert len(p.ids) == len(set(p.ids)), "identifiants en double"
    for zid in ZONES:
        assert f'id="z-{zid}"' in src and f'id="t-{zid}"' in src and f'id="c-{zid}"' in src


def test_choix_de_langue():
    src = open(os.path.join(DIST, "index.html"), encoding="utf-8").read()
    for d in LANGS:
        assert f'href="{d}/index.html"' in src
    for f in ("campus.webp", "suspect.webp", "chercheur.webp"):
        assert os.path.exists(os.path.join(DIST, "assets", f))


def test_controle_des_textes():
    contents = {d: build.load_content(name, base) for d, _, name, base in build.LANGS}
    build.check(contents, ZONES)                       # les contenus livrés sont complets
    broken = copy.deepcopy(contents)
    del broken["de"]["ui"]["hook"]
    del broken["en"]["risks"]["s04"]["reflex"]
    broken["es"]["ui"]["end_score"] = "Situaciones encontradas."   # marqueur {n} perdu
    with pytest.raises(SystemExit) as e:
        build.check(broken, ZONES)
    msg = str(e.value)
    assert "de: ui.hook" in msg and "en: risks.s04.reflex" in msg and "es: ui.end_score" in msg


def test_es_mx_herite_de_es():
    es, mx = build.load_content("es", None), build.load_content("es-MX", "es")
    assert mx["risks"]["s01"]["title"] == es["risks"]["s01"]["title"]       # repris de es.json
    assert "gafete" in mx["badge"]["r-recurrent-1"] and "gafete" not in es["badge"]["r-recurrent-1"]


@pytest.mark.skipif(shutil.which("node") is None, reason="node absent")
@pytest.mark.parametrize("path,mode", [(os.path.join(DIST, "fr", "index.html"), ""),
                                       (os.path.join(DIST, "monofichier", "integrity-hunt-nl-be.html"), ""),
                                       (os.path.join(DIST, "monofichier", "integrity-hunt-fr.html"), "sharepoint")])
def test_parcours_navigateur(path, mode):
    out = subprocess.run(["node", os.path.join(ROOT, "tests", "jeu_navigateur.js"), path, mode],
                         check=True, capture_output=True, text=True, timeout=180).stdout
    r = json.loads(out.strip().splitlines()[-1])
    assert r["intro_default"] and r["step2"] and r["step4"] and r["intro_closed"]
    assert r["rules_open"] and r["list_open"] and r["list_closed"]
    assert r["popups"] == 0, "un bouton a ouvert un nouvel onglet"
    assert r["panel_open"] and r["panel_closed"] and r["still_found"] and r["mark"] and r["reopen"]
    assert r["decoy_panel"]
    assert r["counter1"] != r["counter0"], "le compteur n'a pas bougé après une situation trouvée"
    assert r["counter_after_decoy"] == r["counter1"], "une fausse piste ne doit pas compter comme situation"
    assert int(r["counter10"].split(":")[1]) > int(r["counter1"].split(":")[1]), "« 10 » doit être plus large que « 1 »"
    assert r["list_found"] and r["list_hint"]
    assert not r["banner_before"] and r["banner_after"] and r["end_all"]
    assert r["reset"]
    assert r["external_requests"] == []
