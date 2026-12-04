"""Exporte les textes des dix situations à risque, pour relecture (Compliance, Juridique).

    python3 tools/export_textes.py [langue]      # fr par défaut ; fr, en, de, es, es-MX, nl-BE

Produit docs/relecture/situations-<langue>.md et .docx, dans l'ordre d'affichage de la fiche du jeu.
Les textes viennent de content/<langue>.json (es-MX : complété par es.json), comme pour build.py.
Après relecture, les corrections se reportent dans content/<langue>.json, puis on relance build.py.
"""
import os
import sys

from docx import Document
from docx.shared import Pt, RGBColor

sys.path.insert(0, os.path.dirname(__file__))
from build import LANGS, load_content  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "docs", "relecture")
INK = RGBColor(0x14, 0x34, 0x55)
RUST = RGBColor(0x90, 0x17, 0x2A)


def sections(c):
    u = c["ui"]
    for i in range(1, 11):
        r = c["risks"][f"s{i:02d}"]
        yield i, r["title"], [
            (f"1. {u['risk_scene']}", r["scene"]),
            (f"2. {u['risk_why']}", r["why"]),
            (f"3. {u['risk_reflex']}", r["reflex"]),
            (f"{u['hint']} ({u['list_title']})", r["hint"]),
        ]


def main():
    code = sys.argv[1] if len(sys.argv) > 1 else "fr"
    lang = next((l for l in LANGS if code.lower() in (l[0], l[1].lower())), None)
    if not lang:
        sys.exit(f"langue inconnue : {code}")
    code = lang[1]
    c = load_content(lang[2], lang[3])
    os.makedirs(OUT, exist_ok=True)
    u = c["ui"]
    title = f"{u['title']} — {u['risk_kicker']} ({code})"
    note = ("Textes affichés dans la fiche de chaque situation, dans l'ordre de lecture du jeu. "
            "Le dernier point est l'indice proposé dans la liste des situations tant que la scène n'est pas trouvée.")

    md = [f"# {title}", "", note, ""]
    doc = Document()
    doc.styles["Normal"].font.name = "Arial"
    doc.styles["Normal"].font.size = Pt(11)
    doc.add_heading(title, 0)
    doc.add_paragraph(note).runs[0].italic = True
    for i, t, parts in sections(c):
        md += [f"## {i}/10 — {t}", ""]
        doc.add_heading(f"{i}/10 — {t}", 1)
        for label, text in parts:
            md += [f"**{label}**", "", text, ""]
            p = doc.add_paragraph()
            run = p.add_run(label)
            run.bold = True
            run.font.color.rgb = RUST if label.startswith(("1.", "2.", "3.")) else INK
            p.paragraph_format.space_after = Pt(2)
            doc.add_paragraph(text)
    base = os.path.join(OUT, f"situations-{code}")
    open(base + ".md", "w", encoding="utf-8").write("\n".join(md))
    doc.save(base + ".docx")
    print(os.path.relpath(base + ".md", ROOT), "et .docx")


if __name__ == "__main__":
    main()
