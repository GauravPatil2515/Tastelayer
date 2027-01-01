"""Static HTML previews from the brief's real content and a direction's tokens."""
import re
import shutil
from html import escape
from pathlib import Path

from .schema import Brief, Direction, FontRecord

GENERIC = {"SERIF": "Georgia, serif", "SANS_SERIF": "system-ui, sans-serif",
           "MONOSPACE": "ui-monospace, monospace", "DISPLAY": "Georgia, serif"}


def stack(f: FontRecord) -> str:
    return f'"{f.family}", {GENERIC.get(f.category, "sans-serif")}'


def _face_files(f: FontRecord) -> list[tuple[str, str]]:
    """(file name, CSS font-weight) for each upright face shipped for a family."""
    rng = f"{f.weights[0]} {f.weights[-1]}" if "wght" in f.axes else "400"
    files = [(Path(f.file).name, rng)]
    if "wght" not in f.axes:  # static family: one face per shipped upright weight
        stem = Path(f.file).name.rsplit("-", 1)[0]
        for w, suffix in ((600, "SemiBold"), (700, "Bold")):
            if (Path(f.file).parent / f"{stem}-{suffix}.ttf").exists():
                files.append((f"{stem}-{suffix}.ttf", str(w)))
    return files


def face_css(f: FontRecord, prefix: str = "fonts/") -> str:
    return "\n".join(f'@font-face{{font-family:"{f.family}";src:url("{prefix}{name}");'
                     f"font-weight:{weight};font-display:block}}" for name, weight in _face_files(f))


def copy_font(f: FontRecord, out: Path) -> None:
    """Copy a family's faces and licence into out/fonts."""
    (out / "fonts").mkdir(parents=True, exist_ok=True)
    for name, _ in _face_files(f):
        shutil.copy(Path(f.file).parent / name, out / "fonts" / name)
    shutil.copy(f.license_file, out / "fonts" / f"{f.slug}-LICENSE.txt")


def font_faces(d: Direction, fonts: dict[str, FontRecord], prefix: str = "fonts/") -> str:
    families = dict.fromkeys((d.typography.heading, d.typography.body, d.typography.data))
    return "\n".join(face_css(fonts[family], prefix) for family in families)


def copy_fonts(d: Direction, fonts: dict[str, FontRecord], out: Path) -> None:
    for family in (d.typography.heading, d.typography.body, d.typography.data):
        copy_font(fonts[family], out)


def css_vars(d: Direction, fonts: dict[str, FontRecord], roles: dict[str, str]) -> str:
    v = [f"--color-{k.replace('_', '-')}:{c}" for k, c in roles.items()]
    v += [f"--font-{r}:{stack(fonts[getattr(d.typography, r)])}" for r in ("heading", "body", "data")]
    v += [f"--space-{i + 1}:{s}px" for i, s in enumerate(d.spacing)]
    v += [f"--text-{k}:{s}" for k, s in d.type_scale.items()]
    v.append(f"--radius:{d.radius}px")
    return ";".join(v)


LAYOUT_CSS = {
    "modular": """.sections{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:var(--space-4)}
section{background:var(--color-surface);border:1px solid var(--color-border);border-radius:var(--radius);padding:var(--space-5)}""",
    "editorial": """section{border-top:1px solid var(--color-border);padding:var(--space-5) 0}
@media(min-width:760px){section,.hero{display:grid;grid-template-columns:4fr 8fr;column-gap:var(--space-5)}
.hero>*{grid-column:2}section>h2{grid-column:1}section>div{grid-column:2}}""",
    "statement": """.sections{counter-reset:s}section{counter-increment:s;background:var(--color-surface-muted);border-radius:var(--radius);padding:var(--space-5);margin-bottom:var(--space-4)}
section h2::before{content:counter(s,decimal-leading-zero) " ";font-family:var(--font-data)}
@media(min-width:760px){section:nth-child(even){margin-left:16%}section:nth-child(odd){margin-right:16%}}""",
}


def html(brief: Brief, d: Direction, fonts: dict[str, FontRecord]) -> str:
    c, e = brief.content, escape
    nav = "".join(f'<a href="#main">{e(p.title())}</a>' for p in brief.pages)
    sections = "".join(
        f"<section><h2>{e(s.title)}</h2><div><p>{e(s.body)}</p>"
        + ("<ul>" + "".join(f"<li>{e(i)}</li>" for i in s.items) + "</ul>" if s.items else "")
        + "</div></section>" for s in c.sections)
    table = ""
    if c.table:
        head = "".join(f'<th scope="col">{e(x)}</th>' for x in c.table.columns)
        cell = lambda x: f'<td class="num">{e(x)}</td>' if re.fullmatch(r"[+\-−]?[₹$€£]?[\d.,]+%?", x) else f"<td>{e(x)}</td>"
        rows = "".join("<tr>" + "".join(map(cell, r)) + "</tr>" for r in c.table.rows)
        table = (f'<div class="table" tabindex="0" role="region" aria-label="{e(c.table.caption)}">'
                 f"<table><caption>{e(c.table.caption)}</caption><thead><tr>{head}</tr></thead>"
                 f"<tbody>{rows}</tbody></table></div>")
    note = '<p class="note">Sample content for design preview.</p>' if brief.content_is_sample else ""
    hw = int(d.typography.measurements["heading_weight"])
    return f"""<!doctype html><html lang="{e(brief.languages[0])}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(brief.business_name)}: {e(d.name)}</title>
<style>{font_faces(d, fonts)}
:root{{{css_vars(d, fonts, d.palette.roles)}}}
*{{box-sizing:border-box;margin:0}}
body{{font:400 var(--text-body)/1.6 var(--font-body);background:var(--color-background);color:var(--color-text-primary)}}
header,main,footer{{max-width:1120px;margin:auto;padding:var(--space-4) 20px}}
header{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:var(--space-3)}}
nav{{display:flex;flex-wrap:wrap;gap:var(--space-4)}}a{{color:var(--color-primary)}}
h1,h2{{font-family:var(--font-heading);font-weight:{hw};line-height:1.1;letter-spacing:{d.tracking["heading"]};overflow-wrap:break-word}}
h1{{font-size:var(--text-h1);max-width:18ch}}h2{{font-size:var(--text-h3);margin-bottom:var(--space-3)}}
p,li{{max-width:68ch}}ul{{padding-left:1.2em}}
.hero{{padding:var(--space-6) 0}}.hero p{{color:var(--color-text-secondary);margin:var(--space-4) 0;font-size:1.125rem}}
.cta{{display:inline-block;justify-self:start;background:var(--color-primary);color:var(--color-on-primary);padding:var(--space-3) var(--space-5);border-radius:var(--radius);text-decoration:none;font-weight:600}}
.cta:hover{{background:var(--color-primary-hover)}}.cta:active{{background:var(--color-primary-active)}}
:focus-visible{{outline:3px solid var(--color-focus);outline-offset:3px}}
.table{{overflow-x:auto;margin:var(--space-4) 0}}table{{border-collapse:collapse;width:100%;min-width:480px;font-family:var(--font-data);font-variant-numeric:tabular-nums;font-size:var(--text-small)}}
caption{{text-align:left;font-weight:600;padding-bottom:var(--space-2)}}th,td{{text-align:left;padding:var(--space-2) var(--space-3);border-bottom:1px solid var(--color-border)}}
.num{{text-align:right}}
.note,footer{{color:var(--color-text-secondary);font-size:var(--text-small)}}
{LAYOUT_CSS[d.layout]}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}</style></head>
<body><header><strong>{e(brief.business_name)}</strong><nav aria-label="Primary">{nav}</nav></header>
<main id="main"><div class="hero"><h1>{e(c.headline)}</h1><p>{e(c.subheadline)}</p><a class="cta" href="#main">{e(c.cta)}</a></div>
{table}<div class="sections">{sections}</div>{note}</main><footer>{e(brief.business_name)}</footer></body></html>"""


def write_preview(brief: Brief, d: Direction, fonts: dict[str, FontRecord], out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    copy_fonts(d, fonts, out)
    path = out / f"{d.id}.html"
    path.write_text(html(brief, d, fonts))
    return path