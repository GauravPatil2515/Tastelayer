"""Specimen pages: each family set in standard text and the brief's own copy, then
screenshotted and checked in Chromium for missing glyphs and fallback."""
from html import escape
from pathlib import Path

from . import context, ranking
from .audit import audit
from .render import GENERIC, copy_font, face_css
from .schema import Brief, FontRecord, Issue

STANDARD = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789 .,:;!? ()",
            "Il1 O0 rn m", "The quick brown fox jumps over the lazy dog.")
DEVANAGARI = "सभी मनुष्य जन्म से स्वतंत्र हैं। ०१२३४५६७८९"
SIZES = (14, 18, 28, 48)
WIDTHS = (375, 1440)


def shortlist(records: list[FontRecord], brief: Brief, limit: int = 3) -> list[FontRecord]:
    """The top-ranked families for each typographic role, without repeats."""
    ctx = context.analyze(brief)
    return list({f.family: f for role in ("heading", "body", "data")
                 for _, f, _ in ranking.rank(records, ctx, role)[:limit]}.values())


def html(f: FontRecord, brief: Brief) -> str:
    c = brief.content
    lines = [c.headline, c.subheadline, c.cta, *STANDARD]
    if "devanagari" in f.scripts:
        lines.append(DEVANAGARI)
    weights = [w for w in (400, 600, 700) if w in f.weights] or f.weights[:1]
    blocks = "".join(
        f"<section><h2>{w}</h2>" + "".join(
            f'<p style="font-size:{px}px;font-weight:{w}">{escape(t)}</p>'
            for px in SIZES for t in (lines if px == 18 else lines[:1]) if t) + "</section>"
        for w in weights)
    stack = f'"{f.family}", {GENERIC.get(f.category, "sans-serif")}'
    return f"""<!doctype html><html lang="{escape(brief.languages[0])}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(f.family)} specimen</title>
<style>{face_css(f)}
*{{margin:0;box-sizing:border-box}}body{{font-family:{stack};background:#fff;color:#111;padding:20px}}
h1,h2{{font-weight:400;font-size:16px;margin-bottom:8px}}section{{border-top:1px solid #ccc;padding:16px 0}}
p{{line-height:1.3;margin-bottom:8px;overflow-wrap:anywhere}}</style></head>
<body><h1>{escape(f.family)}: {escape(f.category)}, {escape(f.license)}</h1>{blocks}</body></html>"""


def render(families: list[FontRecord], brief: Brief, out: Path) -> tuple[list[Path], list[Issue]]:
    """Write <slug>.html and screenshots/<slug>-<width>.png; return pages and defects."""
    out.mkdir(parents=True, exist_ok=True)
    pages, issues = [], []
    for f in families:
        copy_font(f, out)
        page = out / f"{f.slug}.html"
        page.write_text(html(f, brief))
        pages.append(page)
        issues += audit([page], [f.family], out / "screenshots", WIDTHS)
    return pages, issues
