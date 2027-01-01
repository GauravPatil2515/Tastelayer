"""Transparent typography ranking. No learned model: every term is a measured font
property or a declared heuristic, and each is reported back as a reason."""
from pathlib import Path

from .context import content_text
from .schema import Context, FontRecord, TypeSystem

MAX_BYTES = 1_200_000  # per-file budget used as a soft penalty


def traits(f: FontRecord) -> dict[str, float]:
    """Provisional heuristic affinities from category and measured geometry.
    These are NOT human annotations."""
    serif, mono = f.category == "SERIF", f.category == "MONOSPACE"
    sans, display = f.category == "SANS_SERIF", f.category == "DISPLAY"
    wide = max(0.0, min(1.0, (f.avg_width - 0.42) / 0.15))
    tall = max(0.0, min(1.0, (f.x_height - 0.40) / 0.15))
    return {
        "restrained": 0.75 * sans + 0.55 * serif + 0.3 * mono + 0.2 * tall,
        "technical": 0.95 * mono + 0.55 * sans + 0.1 * serif + 0.1 * (1 - wide),
        "approachable": 0.5 * sans + 0.3 * serif + 0.3 * tall + 0.2 * wide,
        "editorial": 0.9 * serif + 0.5 * display + 0.15 * sans,
        "premium": 0.65 * serif + 0.5 * display + 0.3 * sans + 0.3 * (1 - tall),
        "expressive": 0.9 * display + 0.4 * serif + 0.2 * wide + 0.15 * sans,
    }


def supports(f: FontRecord, text: str) -> list[str]:
    cps = set(f.codepoints)
    return sorted({c for c in text if not c.isspace() and c.isprintable() and ord(c) not in cps})


def eligible(f: FontRecord, ctx: Context, role: str) -> bool:
    for suffix, script in (("devanagari", "devanagari"), (" hindi", "devanagari")):
        if f.family.lower().endswith(suffix) and script not in ctx.scripts:
            return False  # script-specific families only when the brief needs the script
    if role != "data" and supports(f, content_text(ctx.brief)):
        return False
    if role == "data":
        digits = "".join(c for c in content_text(ctx.brief) if c.isdigit() or c in ",.%$₹€£+-")
        return not supports(f, digits + "0123456789") and (f.tabular_default or "tnum" in f.numeral_features)
    if not set(ctx.scripts) <= set(f.scripts):
        return False
    if role == "body":
        return (400 in f.weights and any(w >= 600 for w in f.weights)
                and f.category in ("SANS_SERIF", "SERIF") and f.x_height >= 0.43)
    return f.category != "MONOSPACE" or ctx.personality["technical"].value >= 0.6


def fit(f: FontRecord, ctx: Context, emphasis: dict[str, float] | None = None) -> float:
    """Weighted agreement between context personality and font traits, in [0, 1]."""
    t = traits(f)
    weights = {k: v.value * (emphasis or {}).get(k, 1.0) for k, v in ctx.personality.items()}
    return sum(min(1.0, t[k]) * w for k, w in weights.items()) / sum(weights.values())


def rank(records: list[FontRecord], ctx: Context, role: str, categories: set[str] | None = None,
         emphasis: dict | None = None, reuse: dict[str, int] | None = None,
         diversity: float = 0.08) -> list[tuple[float, FontRecord, list[str]]]:
    out = []
    for f in records:
        if not eligible(f, ctx, role) or (categories and f.category not in categories):
            continue
        context_fit = fit(f, ctx, emphasis)
        score = context_fit
        reasons = [f"context fit {context_fit:.2f} (heuristic traits, {f.category})"]
        if role == "body":
            legibility = min(1.0, max(0.0, (f.x_height - 0.43) / 0.12))
            score = 0.6 * context_fit + 0.4 * legibility
            reasons.append(f"x-height {f.x_height:.3f} em")
        if role == "data":
            score = 0.5 * context_fit + 0.5 * (1.0 if f.tabular_default else 0.7)
            reasons.append("tabular by default" if f.tabular_default else "tnum feature")
        if f.file_size > MAX_BYTES:
            score -= 0.05
            reasons.append(f"file {f.file_size // 1024} KiB exceeds budget")
        if f.family in ctx.brief.brand_fonts:
            score += 1.0
            reasons.append("existing brand font")
        used = (reuse or {}).get(f.family, 0)
        if used:
            score -= diversity * min(used, 3)
            reasons.append(f"reuse penalty: used by {used} other project(s)")
        out.append((round(score, 4), f, reasons))
    return sorted(out, key=lambda x: (-x[0], x[1].family))


def headline_lines(f: FontRecord, text: str, size: float, weight: int, width: float) -> tuple[int, bool]:
    """Greedy line breaking on HarfBuzz widths. Returns (lines, longest word overflows)."""
    from .fonts import shape_width
    data = Path(f.file).read_bytes()
    space = shape_width(data, " ", size, weight)
    lines, cur, overflow = 1, 0.0, False
    for word in text.split():
        w = shape_width(data, word, size, weight)
        overflow |= w > width
        if cur and cur + space + w > width:
            lines, cur = lines + 1, w
        else:
            cur += (space if cur else 0) + w
    return lines, overflow


def pair(records, ctx: Context, heading_categories: set[str], body_categories: set[str],
         emphasis: dict, exclude: set[str] = frozenset(), reuse=None, hero_px: int = 36,
         top: int = 8) -> list[TypeSystem]:
    """Rank heading/body/data systems, measuring the real headline at 375px."""
    headings = [h for h in rank(records, ctx, "heading", heading_categories, emphasis, reuse)
                if h[1].family not in exclude][:top]
    bodies = rank(records, ctx, "body", body_categories, emphasis, reuse)[:top]
    data = rank(records, ctx, "data", reuse=reuse)
    if not headings or not bodies or not data:
        raise ValueError(f"no eligible fonts: heading={len(headings)} body={len(bodies)} data={len(data)}")
    measured = []
    for hs, h, hr in headings:
        weight = min(h.weights, key=lambda w: abs(w - 700))
        lines, overflow = headline_lines(h, ctx.brief.content.headline, hero_px, weight, 375 - 40)
        measured.append((hs, h, hr, weight, lines, overflow))
    # if a word is too long for every family, keep them all and let CSS break it
    measured = [m for m in measured if not m[5]] or measured
    systems = []
    for hs, h, hr, weight, lines, overflow in measured:
        for bs, b, br in bodies:
            x_gap = abs(h.x_height - b.x_height)
            score = 0.5 * hs + 0.5 * bs - 0.3 * x_gap - 0.04 * max(0, lines - 3)
            if h.family == b.family:
                score += 0.02 if ctx.density == "high" else -0.03
            systems.append(TypeSystem(
                heading=h.family, body=b.family, data=data[0][1].family, score=round(score, 4),
                measurements={"headline_lines_375px": lines, "x_height_gap": round(x_gap, 4),
                              "heading_weight": weight, "body_x_height": b.x_height,
                              "total_kib": round(sum({f.family: f.file_size for f in
                                                      (h, b, data[0][1])}.values()) / 1024)},
                reasons=[f"heading {h.family}: " + "; ".join(hr), f"body {b.family}: " + "; ".join(br),
                         f"data {data[0][1].family}: " + "; ".join(data[0][2]),
                         f"headline wraps to {lines} line(s) at 375px/{hero_px}px (HarfBuzz)"]
                + (["a headline word breaks mid-word at 375px"] if overflow else [])))
    return sorted(systems, key=lambda s: (-s.score, s.heading, s.body))
