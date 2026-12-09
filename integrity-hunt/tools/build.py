"""Génère le jeu « Où se cache le risque de corruption ? » : HTML et CSS seulement, aucun JavaScript.

Entrées :
- content/<langue>.json   tous les textes (es-MX.json ne contient que les écarts avec es.json)
- art/master.zones.json   les 63 zones cliquables (coordonnées dans l'illustration complète)
- assets/                 images produites par tools/make_assets.py
- src/styles.css          la feuille de style commune

Sorties (dossier dist/) :
- dist/integrity-hunt-<langue>.html    un fichier autonome par langue (fr, en, de, es, es-mx, nl-be),
  images et polices incluses ; aucun choix de langue dans le jeu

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
NSTEPS = 5                  # étapes de l'accueil : titre, règles, suspect, outils (loupe, zoom), défi bonus
OPTIONAL_UI = {"brand_note"}  # textes propres à une langue (ex. : traduction du nom du jeu, en français seulement)
# illustrations de l'étape « outils » : un coin du laboratoire sans aucune zone cliquable (rien n'est dévoilé)
TOOLS_LOUPE = (8150, 380, 1100, 560), (8738, 705), 0.28, 3      # vue, centre de la loupe, diamètre (part de la largeur), grossissement
TOOLS_ZOOM = (8100, 300, 1400, 720), (8487, 630, 467, 240)       # vue à ×1, partie affichée à ×3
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
    ("cs", "cs", "cs", None),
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


def crop_bg(x, y, w, h):
    """Recadrage CSS de l'illustration (fond var(--img)) sur la zone (x, y, w, h) du repère complet."""
    return (f"background-size:{100 * W / w:.3f}% auto;"
            f"background-position:{100 * x / (W - w):.3f}% {100 * y / (H - h):.3f}%")


def tools_html(u):
    """Étape « outils » : la loupe et le zoom, chacun avec une petite illustration en CSS (recadrages de l'image)."""
    (bx, by, bw, bh), (cx, cy), d, m = TOOLS_LOUPE
    wl = bw * d / m
    cursor = ('<svg class="cursor" viewBox="0 0 20 28" aria-hidden="true" style="left:{l:.1f}%;top:{t:.1f}%">'
              '<path d="M2 2 L2 22 L7 17 L11 26 L15 24 L11 15 L18 15 Z" fill="#fff" stroke="#1b1b1b" stroke-width="2" '
              'stroke-linejoin="round"/></svg>').format(l=100 * (cx - bx) / bw + 4, t=100 * (cy - by) / bh + 6)
    loupe = (f'<div class="ill" role="img" aria-label="{esc(u["tools_loupe_alt"])}" style="aspect-ratio:{bw}/{bh};{crop_bg(bx, by, bw, bh)}">'
             f'<i class="lens" style="width:{100 * d:.0f}%;left:{100 * (cx - bx) / bw:.1f}%;top:{100 * (cy - by) / bh:.1f}%;'
             f'{crop_bg(cx - wl / 2, cy - wl / 2, wl, wl)}"></i>{cursor}</div>')
    (zx, zy, zw, zh), (fx, fy, fw, fh) = TOOLS_ZOOM
    on = ' class="on"'
    pills = "".join(f'<span{on if v == "3" else ""}>{lbl}</span>' for v, lbl in ZOOMS)
    move = ('<svg class="move" viewBox="0 0 40 40" aria-hidden="true"><path d="M20 3 L26 10 H22 V18 H30 V14 L37 20 L30 26 V22 H22 V30 H26 '
            'L20 37 L14 30 H18 V22 H10 V26 L3 20 L10 14 V18 H18 V10 H14 Z" fill="#fff" stroke="#143455" stroke-width="2" '
            'stroke-linejoin="round"/></svg>')
    zoom = (f'<div role="img" aria-label="{esc(u["tools_zoom_alt"])}"><div class="zpills" aria-hidden="true">{pills}</div>'
            f'<div class="zrow"><div class="ill" style="aspect-ratio:{zw}/{zh};{crop_bg(zx, zy, zw, zh)}">'
            f'<i class="zframe" style="left:{100 * (fx - zx) / zw:.1f}%;top:{100 * (fy - zy) / zh:.1f}%;'
            f'width:{100 * fw / zw:.1f}%;height:{100 * fh / zh:.1f}%"></i></div>'
            f'<span class="zarrow" aria-hidden="true">→</span>'
            f'<div class="ill" style="aspect-ratio:{fw}/{fh};{crop_bg(fx, fy, fw, fh)}">{move}</div></div></div>')
    loupe_text = fill(u["tools_loupe_text"], loupe=esc(u["loupe"]))
    return (f'<div class="tools2"><div class="tool"><h3>{esc(u["tools_loupe_title"])}</h3>{loupe}<p>{loupe_text}</p></div>'
            f'<div class="tool"><h3>{esc(u["tools_zoom_title"])}</h3>{zoom}<p>{esc(u["tools_zoom_text"])}</p></div></div>')


def shot(bbox, label):
    """Extrait agrandi de la scène : l'illustration elle-même, recadrée en CSS (aucune image en plus)."""
    x, y, w, h = crop_box(*bbox)
    st = (f"aspect-ratio:{w:.0f}/{h:.0f};--ar:{w / h:.4f};background-size:{100 * W / w:.3f}% auto;"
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


def panel(zid, kind, z, c, n):
    u = c["ui"]
    close = (f'<label class="close" for="c-{zid}" aria-hidden="true"><span>×</span> {esc(u["close"])}</label>')
    foot = f'<p class="foot"><label class="btn primary" for="c-{zid}" aria-hidden="true">{esc(u["continue"])}</label></p>'
    sh = shot(z["bbox"], u["extract_alt"])
    if kind == "risk":
        r = c["risks"][zid]
        body = (f'<p class="kicker">{esc(u["risk_kicker"])} · {int(zid[1:])}/10</p><h2 id="h-{zid}">{esc(r["title"])}</h2>'
                # ordre de lecture : d'abord la scène (à côté de l'image), puis l'analyse
                f'<div class="rtop">{sh}<div class="rscene"><h3><span>1</span>{esc(u["risk_scene"])}</h3><p>{esc(r["scene"])}</p></div></div>'
                f'<div class="rkeys"><div><h3><span>2</span>{esc(u["risk_why"])}</h3><p>{esc(r["why"])}</p></div>'
                f'<div><h3><span>3</span>{esc(u["risk_reflex"])}</h3><p>{esc(r["reflex"])}</p></div></div>')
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
    for n in range(1, NSTEPS + 1):
        rules.append(f".game:has(#step-{n}:checked) .onb .s-{n} {{ display: block; }}")
        rules.append(f".game:has(#step-{n}:checked) .onb .nav .on-{n} {{ display: inline-flex; }}")
    for v, _ in ZOOMS[1:]:
        rules.append(f".game:has(#zoom-{v.replace('.', '-')}:checked) {{ --zoom: {v}; }}")
    for s in RISKS:
        rules.append(f".game:has(#t-{s}:checked) .pip-{s} {{ background: var(--rust); }}")
        rules.append(f".game:has(#t-{s}:checked) #li-{s} .fd {{ display: block; }}")
        rules.append(f".game:has(#t-{s}:checked) #li-{s} .nf {{ display: none; }}")
        rules.append(f".game:has(#t-{s}:checked) :is(#li-{s}, #le-{s}) .num {{ background: var(--rust); color: #fff; }}")
    # dernière étape : « Passer l'introduction » devient « Commencer »
    last = f".game:has(#step-{NSTEPS}:checked) .go"
    rules.append(f"{last} {{ order: 3; margin-right: 0; background: var(--ink); color: #fff; }}")
    rules.append(f"{last} .t-skip {{ display: none; }}\n{last} .t-start {{ display: inline; }}")
    rules.append("".join(f".cells i:nth-child({k + 1}){{--cx:{k}}}" for k in range(COLS)))
    return "\n".join(rules)


def build_page(hl, c, zones, css, img):
    u = c["ui"]
    ids, stack = ordered_zones(zones)
    zhtml = "".join(zone_html(zid, zones[zid], c, i + 1, stack) for i, zid in enumerate(ids))
    nrisk = '<span class="n-risk"></span>'
    cells = "".join(f'<b style="--ry:{r}">' + "<i></i>" * COLS + "</b>" for r in range(ROWS))
    dyn = dynamic_css()
    zoom = "".join(
        f'<label><input type="radio" name="zoom" id="zoom-{v.replace(".", "-")}" value="{v}"{" checked" if v == "1" else ""}>'
        f'<span>{lbl}</span></label>' for v, lbl in ZOOMS)
    # navigation de l'accueil : boutons radio (une étape cochée à la fois) et étiquettes « Précédent / Suivant ».
    # Aucun lien interne (#…) : certains hébergeurs (SharePoint) les détournent vers un nouvel onglet.
    stepper = "".join(
        f'<label class="stp"><input type="radio" name="step" id="step-{n}"{" checked" if n == 1 else ""} '
        f'aria-label="{esc(fill(u["step"], n=str(n)))}"><span>{n}</span></label>' for n in range(1, NSTEPS + 1))
    onb_nav = (f'<label class="btn go"><input type="checkbox" id="intro" checked>'
               f'<span class="t-skip">{esc(u["skip_intro"])}</span><span class="t-start">{esc(u["start"])} →</span></label>'
               + "".join(f'<label class="btn on-{n}" for="step-{n - 1}" aria-hidden="true">← {esc(u["previous"])}</label>' for n in range(2, NSTEPS + 1))
               + "".join(f'<label class="btn primary on-{n}" for="step-{n + 1}" aria-hidden="true">{esc(u["next"])} →</label>' for n in range(1, NSTEPS)))
    rules = "".join(f"<li>{esc(r)}</li>" for r in u["rules"])
    # dans la fenêtre « Règles », le suspect est présenté plus bas, pas « sur l'écran suivant »
    rules_sheet = "".join(f"<li>{esc(r)}</li>" for r in u["rules"][:-1]) + f"<li>{esc(u['rules_last_sheet'])}</li>"
    traits = "".join(f"<li>{esc(t)}</li>" for t in u["suspect_traits"])
    # nom du jeu : en français, astérisque renvoyant à sa traduction (mention discrète, obligation légale)
    note = u.get("brand_note", "")
    brand = esc(u["brand"]) + ('<span class="ast">*</span>' if note else "")
    brand_note = f'<p class="brand-note">{esc(note)}</p>' if note else ""
    tools = tools_html(u)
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
)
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
<p class="eyebrow">{brand}</p>
<h1 id="t1">{esc(u["title"])}</h1>
<p class="hook">{esc(u["hook"])}</p>
<p>{esc(u["subtitle"])}</p>
{brand_note}
</section>
<section class="step s-2" id="etape-2" aria-labelledby="t2">
<h2 id="t2">{esc(u["rules_title"])}</h2>
<ol class="rules">{rules}</ol>
</section>
<section class="step s-3" id="etape-3" aria-labelledby="t3">
<h2 id="t3">{esc(u["suspect_title"])}</h2>
{suspect}
</section>
<section class="step s-4" id="etape-4" aria-labelledby="t4">
<h2 id="t4">{esc(u["tools_title"])}</h2>
{tools}
</section>
<section class="step s-5" id="etape-5" aria-labelledby="t5">
<h2 id="t5">{esc(u["bonus_title"])}</h2>
{bonus}
</section>
<div class="nav">{onb_nav}</div>
</div>
</div>

<header class="bar" id="outils" aria-label="{esc(u["tools"])}">
<p class="brand"><small>{brand}</small>{esc(u["title"])}</p>
<fieldset class="zoom"><legend>{esc(u["zoom"])}</legend>{zoom}</fieldset>
<label class="tog loupe-tog"><input type="checkbox" id="loupe" checked><span>{esc(u["loupe"])}</span></label>
<button type="button" class="btn" popovertarget="liste">{esc(u["list"])}</button>
<button type="button" class="btn" popovertarget="aide">{esc(u["rules_button"])}</button>
</header>

<section class="sheet" popover id="aide" aria-labelledby="h-aide">
{back("aide")}
<h2 id="h-aide">{esc(u["rules_title"])}</h2>
<ol class="rules">{rules_sheet}</ol>
<h2>{esc(u["suspect_title"])}</h2>
{suspect}
<h2>{esc(u["tools_title"])}</h2>
{tools}
<h2>{esc(u["bonus_title"])}</h2>
{bonus}
{brand_note}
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
# sous-ensemble « latin étendu » (tchèque…) : embarqué seulement dans les pages qui en ont besoin.
# Ses @font-face sont écrites après celles du latin : à plage égale, la dernière déclarée l'emporte.
FONTS_EXT = [(n.replace("latin", "latin-ext"), w, st) for n, w, st in FONTS]
LATIN_EXT_RANGE = ("U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,"
                   "U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF")
LATIN_EXTRA = set(map(chr, (0x0131, 0x0152, 0x0153, 0x02BB, 0x02BC, 0x02C6, 0x02DA, 0x02DC, 0x20AC, 0x2122, 0x2191, 0x2193,
                            0x2212, 0x2215, 0xFEFF, 0xFFFD)))


def needs_latin_ext(c):
    """Vrai si les textes contiennent un caractère absent du sous-ensemble latin de Roboto."""
    text = json.dumps(c, ensure_ascii=False)
    return any(ord(ch) > 0xFF and not 0x2000 <= ord(ch) <= 0x206F and ch not in LATIN_EXTRA for ch in text)


def data_uri(path, mime="image/webp"):
    with open(path, "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode("ascii")


def font_faces(urls, ext=False):
    """Roboto embarquée (licence SIL OFL 1.1) : jamais chargée depuis un service extérieur."""
    faces = [(n, w, st, "") for n, w, st in FONTS]
    if ext:
        faces += [(n, w, st, f" unicode-range: {LATIN_EXT_RANGE};") for n, w, st in FONTS_EXT]
    return "".join(f'@font-face {{ font-family: Roboto; font-style: {st}; font-weight: {w}; font-display: swap; '
                   f'src: url("{urls[name]}") format("woff2");{rng} }}\n' for name, w, st, rng in faces)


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
    os.makedirs(DIST)
    # un fichier autonome par langue (images et polices incluses), sans choix de langue dans le jeu
    img = {k: data_uri(os.path.join(ROOT, "assets", f"{k}.webp")) for k in ("campus", "suspect", "chercheur")}
    fonts = {n: data_uri(os.path.join(ROOT, "assets", "fonts", n + ".woff2"), "font/woff2") for n, _, _ in FONTS + FONTS_EXT}
    for d, hl, _ in langs_meta:
        page_img = dict(img, fonts=font_faces(fonts, needs_latin_ext(contents[d])))
        with open(os.path.join(DIST, f"integrity-hunt-{d}.html"), "w", encoding="utf-8") as fh:
            fh.write(build_page(hl, contents[d], zones, css, page_img))
    size = os.path.getsize(os.path.join(DIST, "integrity-hunt-fr.html")) // 1024
    print(f"{len(langs_meta)} langues : {', '.join(f'integrity-hunt-{d}.html' for d, _, _ in langs_meta)} — {size} Ko par fichier")


def check(contents, zones):
    """Vérifie que chaque langue a tous les textes, avec les mêmes clés que le français."""
    ref = contents["fr"]
    problems = []
    for d, c in contents.items():
        for key in ref["ui"]:
            if key not in c["ui"] and key not in OPTIONAL_UI:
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
