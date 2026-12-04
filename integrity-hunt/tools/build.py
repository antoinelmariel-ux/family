"""Génère le jeu « Où se cache le risque ? » : HTML et CSS seulement, aucun JavaScript.

Entrées :
- content/<langue>.json   tous les textes (es-MX.json ne contient que les écarts avec es.json)
- art/master.zones.json   les 63 zones cliquables (coordonnées dans l'illustration complète)
- assets/                 images produites par tools/make_assets.py
- src/styles.css          la feuille de style commune

Sorties (dossier dist/) :
- dist/index.html                       choix de la langue
- dist/<langue>/index.html              une page par langue (fr, en, de, es, es-mx, nl-be)
- dist/assets/                          images partagées
- dist/monofichier/integrity-hunt-<langue>.html   pages autonomes (images incluses dans le fichier)

Usage : python3 tools/build.py        (Python standard, aucune dépendance)
"""
import base64
import html
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
W, H = 10400, 4620          # taille de l'illustration complète (repère des zones)
CELL = 200                  # pas de la grille de la loupe, en unités de l'illustration
COLS, ROWS = W // CELL, -(-H // CELL)

# dossier de sortie, attribut lang, fichier de contenu, fichier de base éventuel
LANGS = [
    ("fr", "fr", "fr", None),
    ("en", "en", "en", None),
    ("de", "de", "de", None),
    ("es", "es", "es", None),
    ("es-mx", "es-MX", "es-MX", "es"),
    ("nl-be", "nl-BE", "nl-BE", None),
]
KIND = {"risque": "risk", "leurre": "decoy", "humour": "fun", "ambiance": "fun", "recurrent": "badge"}
RISKS = [f"s{i:02d}" for i in range(1, 11)]
ZOOMS = [("1", "×1"), ("1.5", "×1,5"), ("2", "×2"), ("3", "×3"), ("4", "×4")]


def esc(s):
    return html.escape(str(s), quote=True)


def merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = merge(base[k], v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return out


def load_content(name, base):
    with open(os.path.join(ROOT, "content", name + ".json"), encoding="utf-8") as fh:
        c = json.load(fh)
    if base:
        c = merge(load_content(base, None), c)
    return c


def pct(v, total):
    return f"{100 * v / total:.4f}%"


def crop_box(x, y, w, h, ratio=4 / 3):
    """Cadre de l'extrait affiché dans une fiche : la scène, une marge, au format 4:3, dans l'image."""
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
    x0, x1, y0, y1 = max(0, x0 + dx), min(W, x1 + dx), max(0, y0 + dy), min(H, y1 + dy)
    return x0, y0, x1 - x0, y1 - y0


def shot(bbox, label):
    """Extrait agrandi de la scène : l'illustration elle-même, recadrée en CSS (aucune image en plus)."""
    x, y, w, h = crop_box(*bbox)
    st = (f"aspect-ratio:{w:.0f}/{h:.0f};background-size:{100 * W / w:.3f}% auto;"
          f"background-position:{100 * x / (W - w):.3f}% {100 * y / (H - h):.3f}%")
    return f'<div class="shot" role="img" aria-label="{esc(label)}" style="{st}"></div>'


def fill(text, **spans):
    """Remplace {n} par un compteur CSS ({n} → <span class="n-risk">) ou par une valeur."""
    out = esc(text)
    for k, v in spans.items():
        out = out.replace("{" + k + "}", v)
    return out


def ordered_zones(zones):
    """Ordre du document (et donc du clavier) : bloc par bloc, de haut en bas puis de gauche à droite.
    L'empilement à l'écran est réglé à part : les petites zones passent au-dessus des grandes."""
    ids = sorted(zones, key=lambda k: (zones[k]["bloc"], round(zones[k]["bbox"][1] / 150), zones[k]["bbox"][0]))
    by_area = sorted(zones, key=lambda k: -zones[k]["bbox"][2] * zones[k]["bbox"][3])
    stack = {k: 10 + i for i, k in enumerate(by_area)}
    return ids, stack


def zone_cells(bbox):
    """Cases de loupe propres à une zone (la zone recouvre la grille commune)."""
    x, y, w, h = bbox
    out = []
    for cy in range(int(y // CELL), int((y + h - 1) // CELL) + 1):
        for cx in range(int(x // CELL), int((x + w - 1) // CELL) + 1):
            ax0, ay0 = max(x, cx * CELL), max(y, cy * CELL)
            ax1, ay1 = min(x + w, (cx + 1) * CELL), min(y + h, (cy + 1) * CELL)
            fx, fy = (ax0 + ax1) / 2 / W, (ay0 + ay1) / 2 / H
            out.append(f'<i style="left:{pct(ax0 - x, w)};top:{pct(ay0 - y, h)};width:{pct(ax1 - ax0, w)};'
                       f'height:{pct(ay1 - ay0, h)};--fx:{fx:.5f};--fy:{fy:.5f}"></i>')
    return "".join(out)


def lang_links(cur, mono, langs_meta):
    items = []
    for d, hl, name in langs_meta:
        href = f"integrity-hunt-{d}.html" if mono else f"../{d}/index.html"
        cur_attr = ' aria-current="page"' if d == cur else ""
        items.append(f'<li><a href="{href}" hreflang="{hl}" lang="{hl}"{cur_attr}>{esc(name)}</a></li>')
    return "".join(items)


def panel(zid, kind, z, c, n):
    u = c["ui"]
    close = (f'<label class="close" for="c-{zid}" aria-hidden="true"><span>×</span> {esc(u["close"])}</label>')
    foot = f'<p class="foot"><label class="btn primary" for="c-{zid}" aria-hidden="true">{esc(u["continue"])}</label></p>'
    sh = shot(z["bbox"], u["extract_alt"])
    if kind == "risk":
        r = c["risks"][zid]
        body = (f'<p class="kicker">{esc(u["risk_kicker"])} · {int(zid[1:])}/10</p><h2 id="h-{zid}">{esc(r["title"])}</h2>'
                f'<div class="pb"><div>{sh}<h3>{esc(u["risk_scene"])}</h3><p>{esc(r["scene"])}</p></div>'
                f'<div><h3>{esc(u["risk_why"])}</h3><p>{esc(r["why"])}</p>'
                f'<h3>{esc(u["risk_reflex"])}</h3><p>{esc(r["reflex"])}</p>'
                f'<h3>{esc(u["risk_code"])}</h3><p class="todo">{esc(u["code_placeholder"])}</p>'
                f'<p class="todo">{esc(u["help_placeholder"])}</p></div></div>')
    elif kind == "decoy":
        title, text = c["decoys"][zid]
        body = (f'<p class="kicker">{esc(u["decoy_kicker"])}</p><h2 id="h-{zid}">{esc(title)}</h2>'
                f'<div class="pb">{sh}<div><p class="lead">{esc(u["decoy_lead"])}</p><p>{esc(text)}</p>'
                f'<p class="context">{esc(u["decoy_context"])}</p></div></div>')
    elif kind == "fun":
        body = (f'<p class="kicker">{esc(u["fun_kicker"])}</p><h2 id="h-{zid}">{esc(c["fun"][zid])}</h2>'
                f'<div class="pb">{sh}<p>{esc(u["fun_lead"])}</p></div>')
    else:
        k = int(zid.rsplit("-", 1)[1])
        body = (f'<p class="kicker">{esc(u["badge_kicker"])}</p><p class="count-badge">{fill(u["badge_count"], n=str(k))}</p>'
                f'<h2 id="h-{zid}">{esc(c["badge"][zid])}</h2><div class="pb">{sh}</div>')
    return f'<section class="panel p-{kind} k-{kind}" aria-labelledby="h-{zid}">{close}{body}{foot}</section>'


def zone_html(zid, z, c, n, stack):
    u = c["ui"]
    kind = KIND[z["type"]]
    x, y, w, h = z["bbox"]
    title = {"risk": lambda: c["risks"][zid]["title"], "decoy": lambda: c["decoys"][zid][0],
             "fun": lambda: c["fun"][zid], "badge": lambda: c["badge"][zid]}[kind]()
    aria_t = u["scene_aria"].replace("{n}", str(n)).replace("{area}", c["areas"][z["bloc"]])
    cells = zone_cells(z["bbox"])
    zi = stack[zid]
    return (f'<div class="z k-{kind}" id="z-{zid}" style="left:{pct(x, W)};top:{pct(y, H)};width:{pct(w, W)};height:{pct(h, H)}">'
            f'<input type="checkbox" class="t k-{kind}" id="t-{zid}" aria-label="{esc(aria_t)}">'
            f'<input type="checkbox" class="c" id="c-{zid}" checked aria-label="{esc(title)}">'
            f'<label class="hit hit-t" for="t-{zid}" style="z-index:{zi}">{cells}</label>'
            f'<label class="hit hit-c" for="c-{zid}" style="z-index:{zi}">{cells}</label>'
            f'<span class="mark" aria-hidden="true"></span>'
            f'<label class="backdrop" for="c-{zid}" aria-hidden="true"></label>'
            f'{panel(zid, kind, z, c, n)}</div>')


def dynamic_css():
    """Règles qui dépendent des identifiants : niveau de zoom, fin de partie, liste, bilan, pastilles du compteur."""
    all_found = ".game" + "".join(f":has(#t-{s}:checked)" for s in RISKS)
    rules = [
        f"{all_found} .banner {{ display: flex; }}",
        f"{all_found} .end-all {{ display: block; }}",
        f"{all_found} .end-some {{ display: none; }}",
        ".game:has(#t-r-recurrent-6:checked) .badge-done { display: block; }",
    ]
    for n in range(1, 5):
        rules.append(f".game:has(#step-{n}:checked) .onb .s-{n} {{ display: block; }}")
        rules.append(f".game:has(#step-{n}:checked) .onb .nav .on-{n} {{ display: inline-flex; }}")
    for v, _ in ZOOMS[1:]:
        rules.append(f".game:has(#zoom-{v.replace('.', '-')}:checked) {{ --zoom: {v}; }}")
    for s in RISKS:
        rules.append(f".game:has(#t-{s}:checked) .pip-{s} {{ background: var(--rust); }}")
        rules.append(f".game:has(#t-{s}:checked) #li-{s} .fd {{ display: block; }}")
        rules.append(f".game:has(#t-{s}:checked) #li-{s} .nf {{ display: none; }}")
        rules.append(f".game:has(#t-{s}:checked) :is(#li-{s}, #le-{s}) .num {{ background: var(--rust); color: #fff; }}")
    rules.append("".join(f".cells i:nth-child({k + 1}){{--cx:{k}}}" for k in range(COLS)))
    return "\n".join(rules)


def build_page(cur, hl, c, mono, langs_meta, zones, css, img):
    u = c["ui"]
    ids, stack = ordered_zones(zones)
    zhtml = "".join(zone_html(zid, zones[zid], c, i + 1, stack) for i, zid in enumerate(ids))
    nrisk = '<span class="n-risk"></span>'
    cells = "".join(f'<b style="--ry:{r}">' + "<i></i>" * COLS + "</b>" for r in range(ROWS))
    dyn = dynamic_css()
    langs = lang_links(cur, mono, langs_meta)
    cur_name = next(n for d, _, n in langs_meta if d == cur)
    zoom = "".join(
        f'<label><input type="radio" name="zoom" id="zoom-{v.replace(".", "-")}" value="{v}"{" checked" if v == "1" else ""}>'
        f'<span>{lbl}</span></label>' for v, lbl in ZOOMS)
    step = lambda n: f'<p class="stepno">{fill(u["step"], n=str(n))}</p>'
    # navigation de l'accueil : boutons radio (une étape cochée à la fois) et étiquettes « Précédent / Suivant ».
    # Aucun lien interne (#…) : certains hébergeurs (SharePoint) les détournent vers un nouvel onglet.
    stepper = "".join(
        f'<label class="stp"><input type="radio" name="step" id="step-{n}"{" checked" if n == 1 else ""} '
        f'aria-label="{esc(fill(u["step"], n=str(n)))}"><span>{n}</span></label>' for n in range(1, 5))
    onb_nav = (f'<label class="btn go"><input type="checkbox" id="intro" checked>'
               f'<span class="t-skip">{esc(u["skip_intro"])}</span><span class="t-start">{esc(u["start"])} →</span></label>'
               + "".join(f'<label class="btn on-{n}" for="step-{n - 1}" aria-hidden="true">← {esc(u["previous"])}</label>' for n in range(2, 5))
               + "".join(f'<label class="btn primary on-{n}" for="step-{n + 1}" aria-hidden="true">{esc(u["next"])} →</label>' for n in range(1, 4)))
    rules = "".join(f"<li>{esc(r)}</li>" for r in u["rules"])
    traits = "".join(f"<li>{esc(t)}</li>" for t in u["suspect_traits"])
    pips = "".join(f'<i class="pip-{s}"></i>' for s in RISKS)

    items, lessons = [], []
    for i, s in enumerate(RISKS, 1):
        r = c["risks"][s]
        items.append(
            f'<li id="li-{s}"><span class="num">{i}</span>'
            f'<div class="nf"><span class="st">{fill(u["situation_n"], n=str(i))} — {esc(u["not_found"])}</span>'
            f'<details><summary>{esc(u["hint"])}</summary><p>{esc(r["hint"])}</p></details></div>'
            f'<div class="fd"><strong>{esc(r["title"])}</strong>'
            f'<details><summary>{esc(u["review"])}</summary><p>{esc(r["why"])}</p><p><b>{esc(u["risk_reflex"])} :</b> {esc(r["reflex"])}</p></details>'
            f'</div></li>')
        lessons.append(f'<li id="le-{s}"><span class="num">{i}</span><div><strong>{esc(r["title"])}</strong>'
                       f'<p>{esc(r["why"])}</p></div></li>')
    n_decoys = sum(1 for z in zones.values() if KIND[z["type"]] == "decoy")
    n_fun = sum(1 for z in zones.values() if KIND[z["type"]] == "fun")
    n_badge = sum(1 for z in zones.values() if KIND[z["type"]] == "badge")
    tally = (f'<ul class="tally"><li>{esc(u["found_label"])} : <b><span class="n-risk"></span> / 10</b></li>'
             f'<li>{esc(u["decoys_label"])} : <b><span class="n-decoy"></span> / {n_decoys}</b></li>'
             f'<li>{esc(u["fun_label"])} : <b><span class="n-fun"></span> / {n_fun}</b></li>'
             f'<li>{esc(u["bonus_tally_badge"])} : <b><span class="n-badge"></span> / {n_badge}</b></li></ul>')
    reset = f'<button type="reset">↺ {esc(u["restart"])}</button>'
    back = lambda pid: (f'<button type="button" class="close" popovertarget="{pid}" popovertargetaction="hide">'
                        f'<span aria-hidden="true">×</span> {esc(u["close"])}</button>')
    portrait = lambda k, alt, w, h: f'<div class="portrait p-{k}" role="img" aria-label="{esc(alt)}" style="aspect-ratio:{w}/{h}"></div>'
    suspect = (f'<div class="duo">{portrait("suspect", u["suspect_alt"], 460, 640)}'
               f'<div><p class="hook">{esc(u["suspect_lead"])}</p><p>{esc(u["suspect_text"])}</p><ol class="traits">{traits}</ol></div></div>'
               f'<p class="warn">{esc(u["suspect_warning"])}</p>')
    bonus = f'<div class="duo">{portrait("chercheur", u["bonus_alt"], 440, 640)}<div><p>{esc(u["bonus_text"])}</p></div></div>'

    return f"""<!DOCTYPE html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{esc(u["page_title"])}</title>
<style>
{img['fonts']}{css}
.game {{ --img: url("{img['campus']}"); --suspect: url("{img['suspect']}"); --chercheur: url("{img['chercheur']}"); }}
{dyn}
</style>
</head>
<body>
<form class="game" autocomplete="off">

<div class="onb" role="region" aria-label="{esc(u["title"])}">
<div class="onb-card">
<div class="stepper" role="radiogroup" aria-label="{esc(u["title"])}">{stepper}</div>
<section class="step s-1" id="etape-1" aria-labelledby="t1">
{step(1)}
<p class="eyebrow">{esc(u["brand"])}</p>
<h1 id="t1">{esc(u["title"])}</h1>
<p class="hook">{esc(u["hook"])}</p>
<p>{esc(u["subtitle"])}</p>
<p><strong>{esc(u["choose_language"])}</strong></p>
<ul class="langs">{langs}</ul>
</section>
<section class="step s-2" id="etape-2" aria-labelledby="t2">
{step(2)}
<h2 id="t2">{esc(u["rules_title"])}</h2>
<ol class="rules">{rules}</ol>
</section>
<section class="step s-3" id="etape-3" aria-labelledby="t3">
{step(3)}
<h2 id="t3">{esc(u["suspect_title"])}</h2>
{suspect}
</section>
<section class="step s-4" id="etape-4" aria-labelledby="t4">
{step(4)}
<h2 id="t4">{esc(u["bonus_title"])}</h2>
{bonus}
</section>
<div class="nav">{onb_nav}</div>
<p class="fine">{esc(u["no_js"])} {esc(u["draft_note"])}</p>
</div>
</div>

<header class="bar" id="outils" aria-label="{esc(u["tools"])}">
<p class="brand"><small>{esc(u["brand"])}</small>{esc(u["title"])}</p>
<fieldset class="zoom"><legend>{esc(u["zoom"])}</legend>{zoom}</fieldset>
<label class="tog loupe-tog"><input type="checkbox" id="loupe" checked><span>{esc(u["loupe"])}</span></label>
<button type="button" class="btn" popovertarget="liste">{esc(u["list"])}</button>
<button type="button" class="btn" popovertarget="aide">{esc(u["rules_button"])}</button>
<details class="lang"><summary class="btn" aria-label="{esc(u["language"])} : {esc(cur_name)}">{esc(cur.upper())}</summary><ul>{langs}</ul></details>
</header>

<section class="sheet" popover id="aide" aria-labelledby="h-aide">
{back("aide")}
<h2 id="h-aide">{esc(u["rules_title"])}</h2>
<ol class="rules">{rules}</ol>
<h2>{esc(u["suspect_title"])}</h2>
{suspect}
<h2>{esc(u["bonus_title"])}</h2>
{bonus}
<div class="row"><button type="button" class="btn primary" popovertarget="aide" popovertargetaction="hide">{esc(u["continue"])}</button></div>
</section>

<main class="scene">
<p class="sr">{esc(u["illustration_alt"])}</p>
<div class="map"><div class="cnt">
<div class="cells" aria-hidden="true">{cells}</div>
{zhtml}
<div class="status">
<span class="lbl">{esc(u["found_label"])}</span>
<span class="val">{fill(u["found_short"], n=nrisk)}</span>
<span class="pips" aria-hidden="true">{pips}</span>
</div>

<section class="sheet" popover id="liste" aria-labelledby="h-liste">
{back("liste")}
<h2 id="h-liste">{esc(u["list_title"])}</h2>
<p>{esc(u["list_intro"])}</p>
{tally}
<ol class="items">{"".join(items)}</ol>
<label class="tog"><input type="checkbox" id="solutions"><span>{esc(u["solutions"])}</span></label>
<p class="note">{esc(u["solutions_note"])}</p>
<div class="row"><button type="button" class="btn primary" popovertarget="bilan">{esc(u["see_results"])}</button>{reset}</div>
</section>

<section class="sheet" popover id="bilan" aria-labelledby="h-bilan">
{back("bilan")}
<h2 id="h-bilan"><span class="end-all">{esc(u["end_title_all"])}</span><span class="end-some">{esc(u["end_title_some"])}</span></h2>
<p><strong>{fill(u["end_score"], n=nrisk)}</strong></p>
<p class="big">{esc(u["end_message"])}</p>
<p>{esc(u["end_next"])}</p>
<p class="todo">{esc(u["help_placeholder"])}</p>
<h3>{esc(u["end_lessons"])}</h3>
<ol class="items lessons">{"".join(lessons)}</ol>
<h3>{esc(u["end_bonus"])}</h3>
{tally}
<p class="badge-done">★ {esc(u["end_badge_found"])}</p>
<p class="sig">{esc(u["signature"])}</p>
<div class="row"><button type="button" class="btn primary" popovertarget="bilan" popovertargetaction="hide">{esc(u["continue"])}</button>{reset}</div>
</section>

<div class="banner"><p>{esc(u["all_found_banner"])}</p><button type="button" class="btn" popovertarget="bilan">{esc(u["see_results"])}</button></div>
</div></div>
</main>
</form>
</body>
</html>
"""


FONTS = [("roboto-latin-400-normal", 400, "normal"), ("roboto-latin-700-normal", 700, "normal"),
         ("roboto-latin-400-italic", 400, "italic")]


def data_uri(path, mime="image/webp"):
    with open(path, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode("ascii")


def font_faces(urls):
    """Roboto embarquée (licence SIL OFL 1.1) : jamais chargée depuis un service extérieur."""
    return "".join(f'@font-face {{ font-family: Roboto; font-style: {st}; font-weight: {w}; font-display: swap; '
                   f'src: url("{urls[name]}") format("woff2"); }}\n' for name, w, st in FONTS)


def chooser(langs_meta, contents):
    faces = font_faces({n: f"assets/fonts/{n}.woff2" for n, _, _ in FONTS})
    items = "".join(
        f'<li lang="{hl}"><a href="{d}/index.html" hreflang="{hl}"><strong>{esc(n)}</strong>'
        f'<span>{esc(contents[d]["ui"]["title"])}</span></a></li>' for d, hl, n in langs_meta)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Integrity Hunt</title>
<style>
{faces}body {{ margin: 0; min-height: 100vh; display: grid; place-items: center; background: #eeeeee; color: #1b1b1b;
  font: 16px/1.5 Roboto, Arial, sans-serif; }}
main {{ width: min(560px, calc(100vw - 24px)); background: #f7f6f6; border-radius: 18px; padding: 28px;
  border-top: 8px solid #e10943; box-shadow: 0 20px 60px rgba(0,0,0,.2); }}
h1 {{ color: #143455; margin: 0 0 16px; }}
ul {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }}
a {{ display: flex; justify-content: space-between; gap: 12px; padding: 12px 16px; border: 2px solid #e0e0de; border-radius: 12px;
  color: inherit; text-decoration: none; background: #fff; }}
a:hover {{ border-color: #143455; }}
a:focus-visible {{ outline: 3px solid #e84a16; outline-offset: 2px; }}
strong {{ color: #143455; }}
span {{ color: #4e4d4d; text-align: right; }}
</style>
</head>
<body>
<main>
<h1>The Integrity Hunt</h1>
<ul>{items}</ul>
</main>
</body>
</html>
"""


def main():
    with open(os.path.join(ROOT, "art", "master.zones.json"), encoding="utf-8") as fh:
        zones = json.load(fh)["zones"]
    with open(os.path.join(ROOT, "src", "styles.css"), encoding="utf-8") as fh:
        css = fh.read()
    contents = {}
    for d, hl, name, base in LANGS:
        if os.path.exists(os.path.join(ROOT, "content", name + ".json")):
            contents[d] = load_content(name, base)
    langs_meta = [(d, hl, contents[d]["name"]) for d, hl, _, _ in LANGS if d in contents]
    check(contents, zones)

    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, "assets"))
    os.makedirs(os.path.join(DIST, "monofichier"))
    for f in ("campus.webp", "suspect.webp", "chercheur.webp"):
        shutil.copy(os.path.join(ROOT, "assets", f), os.path.join(DIST, "assets", f))
    shutil.copytree(os.path.join(ROOT, "assets", "fonts"), os.path.join(DIST, "assets", "fonts"))
    ext = {k: f"../assets/{k}.webp" for k in ("campus", "suspect", "chercheur")}
    mono = {k: data_uri(os.path.join(ROOT, "assets", f"{k}.webp")) for k in ext}
    ext["fonts"] = font_faces({n: f"../assets/fonts/{n}.woff2" for n, _, _ in FONTS})
    mono["fonts"] = font_faces({n: data_uri(os.path.join(ROOT, "assets", "fonts", n + ".woff2"), "font/woff2") for n, _, _ in FONTS})
    for d, hl, _ in langs_meta:
        os.makedirs(os.path.join(DIST, d))
        with open(os.path.join(DIST, d, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(build_page(d, hl, contents[d], False, langs_meta, zones, css, ext))
        with open(os.path.join(DIST, "monofichier", f"integrity-hunt-{d}.html"), "w", encoding="utf-8") as fh:
            fh.write(build_page(d, hl, contents[d], True, langs_meta, zones, css, mono))
    with open(os.path.join(DIST, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(chooser(langs_meta, contents))
    size = os.path.getsize(os.path.join(DIST, "fr", "index.html")) // 1024
    msize = os.path.getsize(os.path.join(DIST, "monofichier", "integrity-hunt-fr.html")) // 1024
    print(f"{len(langs_meta)} langues : {', '.join(d for d, _, _ in langs_meta)} — page {size} Ko, monofichier {msize} Ko")


def check(contents, zones):
    """Vérifie que chaque langue a tous les textes, avec les mêmes clés que le français."""
    ref = contents["fr"]
    problems = []
    for d, c in contents.items():
        for key in ref["ui"]:
            if key not in c["ui"]:
                problems.append(f"{d}: ui.{key} manquant")
            elif isinstance(ref["ui"][key], list) and len(ref["ui"][key]) != len(c["ui"][key]):
                problems.append(f"{d}: ui.{key} n'a pas le même nombre d'éléments")
        for zid, z in zones.items():
            kind = KIND[z["type"]]
            sect = {"risk": "risks", "decoy": "decoys", "fun": "fun", "badge": "badge"}[kind]
            if zid not in c[sect]:
                problems.append(f"{d}: {sect}.{zid} manquant")
        for s in RISKS:
            for k in ("title", "scene", "why", "reflex", "hint"):
                if k not in c["risks"].get(s, {}):
                    problems.append(f"{d}: risks.{s}.{k} manquant")
        for b in ref["areas"]:
            if b not in c["areas"]:
                problems.append(f"{d}: areas.{b} manquant")
        for key, v in c["ui"].items():
            if isinstance(v, str) and re.findall(r"\{\w+\}", v) != re.findall(r"\{\w+\}", ref["ui"].get(key, "")):
                problems.append(f"{d}: ui.{key} n'a pas les mêmes marqueurs {{…}} que le français")
    if problems:
        raise SystemExit("Contenus incomplets :\n  " + "\n  ".join(problems))


if __name__ == "__main__":
    main()
