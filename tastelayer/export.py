"""Design-system export: DESIGN.md (google-labs-code/design.md), DTCG-style
tokens, CSS and JSON. Never overwrites without force=True."""
import difflib
import json
from pathlib import Path

from . import SCHEMA_VERSION
from .render import css_vars, font_faces, stack
from .schema import Direction, FontRecord


def design_md(name: str, d: Direction, fonts) -> str:
    r, t = d.palette.roles, d.typography
    q = json.dumps
    colors = {"primary": r["primary"], "on-primary": r["on_primary"], "surface": r["surface"],
              "background": r["background"], "surface-muted": r["surface_muted"],
              "on-surface": r["text_primary"], "on-surface-variant": r["text_secondary"],
              "primary-hover": r["primary_hover"], "tertiary": r["accent"],
              "outline": r["border_strong"], "outline-variant": r["border"], "focus": r["focus"],
              "success": r["success"], "warning": r["warning"], "error": r["error"]}
    hw = int(t.measurements["heading_weight"])
    type_ = {"headline-lg": (t.heading, d.type_scale["h2"], hw, 1.1),
             "body-md": (t.body, "1rem", 400, 1.6), "data-md": (t.data, "0.875rem", 400, 1.4)}
    y = ["---", "version: alpha", f"name: {q(name)}", f"description: {q(d.rationale)}", "colors:"]
    y += [f"  {k}: {q(v)}" for k, v in colors.items()]
    y.append("typography:")
    for k, (family, size, weight, lh) in type_.items():
        y += [f"  {k}:", f"    fontFamily: {q(family)}", f"    fontSize: {size}",
              f"    fontWeight: {weight}", f"    lineHeight: {lh}"]
    y += ["rounded:", f"  md: {d.radius}px", "spacing:"]
    y += [f"  s{i + 1}: {s}px" for i, s in enumerate(d.spacing)]
    y += ["components:", "  button-primary:", '    backgroundColor: "{colors.primary}"',
          '    textColor: "{colors.on-primary}"', '    rounded: "{rounded.md}"',
          "  button-primary-hover:", '    backgroundColor: "{colors.primary-hover}"', "---", ""]
    body = [
        ("Overview", f"{d.rationale} {d.brand_interpretation}"),
        ("Colors", "Use primary for actions and links. Text pairs are contrast-tested; do not mix new pairs untested."),
        ("Typography", f"Headings: {t.heading}. Body: {t.body}. Data and tables: {t.data} with tabular numerals."),
        ("Layout", f"{d.grid}. {d.hierarchy}. Responsive: {d.responsive}."),
        ("Elevation & Depth", "Flat. Depth comes from tonal surfaces, not shadows."),
        ("Shapes", f"Corner radius {d.radius}px. {d.border}."),
        ("Components", "Primary button uses the primary/on-primary pair with a visible focus ring."),
        ("Do's and Don'ts", "- Do keep this identity across pages.\n- Do not add fonts or colours outside these tokens.\n"
                            f"- Motion: {d.motion}. Images: {d.image_treatment}."),
    ]
    return "\n".join(y) + "".join(f"\n## {h}\n\n{b}\n" for h, b in body)


def tokens(d: Direction, fonts) -> dict:
    hexes = {}
    for mode, p in ((d.palette.mode, d.palette), (d.alternate_palette.mode, d.alternate_palette)):
        hexes[mode] = p.roles
    primitive = {"color": {f"{m}-{k}": {"$type": "color", "$value": v}
                           for m, roles in hexes.items() for k, v in roles.items()},
                 "space": {f"s{i + 1}": {"$type": "dimension", "$value": f"{s}px"} for i, s in enumerate(d.spacing)},
                 "font": {r: {"$type": "fontFamily", "$value": [x.strip().strip('"') for x in
                                                               stack(fonts[getattr(d.typography, r)]).split(",")]}
                          for r in ("heading", "body", "data")}}
    semantic = {m: {"color": {k: {"$type": "color", "$value": f"{{primitive.color.{m}-{k}}}"} for k in roles}}
                for m, roles in hexes.items()}
    return {"$extensions": {"dev.tastelayer": {"schema": SCHEMA_VERSION, "direction": d.id}},
            "primitive": primitive, "semantic": semantic}


def theme_css(d: Direction, fonts) -> str:
    alt = d.alternate_palette
    alt_vars = ";".join(f"--color-{k.replace('_', '-')}:{v}" for k, v in alt.roles.items())
    return (f":root{{{css_vars(d, fonts, d.palette.roles)}}}\n"
            f':root[data-theme="{alt.mode}"]{{{alt_vars}}}\n').replace(";", ";\n  ")


def files(name: str, d: Direction, fonts: dict[str, FontRecord]) -> dict[str, str]:
    dumps = lambda x: json.dumps(x, indent=2, ensure_ascii=False) + "\n"
    used = {fonts[getattr(d.typography, r)].family: fonts[getattr(d.typography, r)]
            for r in ("heading", "body", "data")}
    return {
        "DESIGN.md": design_md(name, d, fonts),
        "design-tokens.json": dumps(tokens(d, fonts)),
        "theme.css": theme_css(d, fonts),
        "typography.css": font_faces(d, fonts) + "\n",
        "brand.json": dumps({"schema_version": SCHEMA_VERSION, "name": name, "fonts": {
            k: {"license": f.license, "source": f.source, "revision": f.revision, "sha256": f.sha256}
            for k, f in used.items()}}),
        "approved-direction.json": dumps(d.model_dump()),
    }


def export(name: str, d: Direction, fonts, out: Path, force: bool = False) -> str:
    """Write the design system; returns a diff against any previous export."""
    new = files(name, d, fonts)
    diff = []
    for fname, text in new.items():
        path = out / fname
        if path.exists() and path.read_text() != text:
            diff += difflib.unified_diff(path.read_text().splitlines(), text.splitlines(),
                                         f"a/{fname}", f"b/{fname}", lineterm="")
    if diff and not force:
        raise FileExistsError(f"{out} holds a different approved design; re-run with --force.\n"
                              + "\n".join(diff[:40]))
    out.mkdir(parents=True, exist_ok=True)
    for fname, text in new.items():
        (out / fname).write_text(text)
    return "\n".join(diff)
