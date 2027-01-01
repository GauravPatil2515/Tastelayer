"""OKLCH palette construction, sRGB gamut mapping and WCAG 2.x contrast.
OKLab matrices: Bjorn Ottosson, https://bottosson.github.io/posts/oklab/"""
from __future__ import annotations

import hashlib
import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # schema imports this module
    from .schema import Palette


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c: float) -> float:
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or set(h) - set("0123456789abcdefABCDEF"):
        raise ValueError(f"expected #RRGGBB, got {h!r}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb) -> str:
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02X}" for c in rgb)


def rgb_to_oklch(rgb) -> tuple[float, float, float]:
    r, g, b = map(_lin, rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _oklch_linear(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def oklch_to_hex(L: float, C: float, H: float) -> str:
    """Gamut map by reducing chroma at constant lightness and hue."""
    L = max(0.0, min(1.0, L))
    lo, hi = 0.0, C
    rgb = _oklch_linear(L, C, H)
    if any(c < -1e-4 or c > 1.0001 for c in rgb):
        for _ in range(24):
            mid = (lo + hi) / 2
            if all(-1e-4 <= c <= 1.0001 for c in _oklch_linear(L, mid, H)):
                lo = mid
            else:
                hi = mid
        rgb = _oklch_linear(L, lo, H)
    return rgb_to_hex([_gam(max(0.0, min(1.0, c))) for c in rgb])


def luminance(hex_: str) -> float:
    r, g, b = map(_lin, hex_to_rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def delta_e(a: str, b: str) -> float:
    """Euclidean distance in OKLab."""
    def lab(h):
        L, C, H = rgb_to_oklch(hex_to_rgb(h))
        return L, C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    return math.dist(lab(a), lab(b))


def ensure_contrast(color: str, backgrounds: list[str], ratio: float) -> str:
    """Nearest-lightness variant of `color` meeting `ratio` on every background."""
    if all(contrast(color, bg) >= ratio for bg in backgrounds):
        return color
    L, C, H = rgb_to_oklch(hex_to_rgb(color))
    for step in range(1, 101):
        for cand_l in (L - step / 100, L + step / 100):
            if 0 <= cand_l <= 1:
                cand = oklch_to_hex(cand_l, C, H)
                if all(contrast(cand, bg) >= ratio for bg in backgrounds):
                    return cand
    raise ValueError(f"no variant of {color} reaches {ratio}:1 on {backgrounds}")


# (role pair, minimum ratio) checked for every palette
PAIRS = [("text_primary", "background", 4.5), ("text_primary", "surface", 4.5),
         ("text_primary", "surface_muted", 4.5), ("text_secondary", "background", 4.5),
         ("text_secondary", "surface", 4.5), ("text_secondary", "surface_muted", 4.5),
         ("primary", "background", 4.5), ("on_primary", "primary", 4.5),
         ("on_primary", "primary_hover", 4.5), ("on_primary", "primary_active", 4.5),
         ("focus", "background", 3.0), ("focus", "surface", 3.0),
         ("border_strong", "background", 3.0), ("success", "background", 4.5),
         ("warning", "background", 4.5), ("error", "background", 4.5)]


def validate(p: Palette) -> list[str]:
    return [f"{p.name}: {f} on {b} = {contrast(p.roles[f], p.roles[b]):.2f} < {m}"
            for f, b, m in PAIRS if contrast(p.roles[f], p.roles[b]) < m]


def seed_hue(name: str, index: int) -> float:
    """Arbitrary but reproducible hue; deliberately no colour-psychology mapping."""
    base = int(hashlib.sha256(name.encode()).hexdigest()[:8], 16) % 360
    return (base + index * 127) % 360


def generate(name: str, hue: float, mode: str, chroma: float = 0.12, tint: float = 0.008,
             brand: str | None = None) -> Palette:
    light = mode == "light"
    if brand:
        brand = rgb_to_hex(hex_to_rgb(brand))
        _, bc, bh = rgb_to_oklch(hex_to_rgb(brand))
        hue, chroma = bh, bc
    n = lambda L, C=tint: oklch_to_hex(L, C, hue)
    bg, surface, muted = (n(.975), n(.995, tint / 2), n(.945)) if light else (n(.17), n(.215), n(.255))
    bgs = [bg, surface, muted]
    # in dark mode the label is #111111, which is slightly lighter than the background
    primary = ensure_contrast(brand or oklch_to_hex(.48 if light else .76, chroma, hue),
                              [bg] if light else [bg, "#111111"], 4.5)
    on = max(("#FFFFFF", "#111111"), key=lambda c: contrast(c, primary))
    pl, pc, ph = rgb_to_oklch(hex_to_rgb(primary))
    direction = -1 if on == "#FFFFFF" else 1
    status = lambda h: ensure_contrast(oklch_to_hex(.52 if light else .76, .13, h), [bg], 4.5)
    roles = {
        "background": bg, "surface": surface, "surface_muted": muted,
        "text_primary": ensure_contrast(n(.24 if light else .95, .02), bgs, 7.0),
        "text_secondary": ensure_contrast(n(.46 if light else .77, .02), bgs, 4.5),
        "primary": primary, "on_primary": on,
        "primary_hover": oklch_to_hex(pl + direction * .06, pc, ph),
        "primary_active": oklch_to_hex(pl + direction * .11, pc, ph),
        "accent": oklch_to_hex(.90 if light else .34, min(chroma, .07), (hue + 40) % 360),
        "border": n(.87 if light else .34),
        "border_strong": ensure_contrast(n(.62 if light else .55), [bg], 3.0),
        "focus": ensure_contrast(oklch_to_hex(.55 if light else .8, .17, (hue + 200) % 360),
                                 [bg, surface], 3.0),
        "success": status(150), "warning": status(70), "error": status(27),
    }
    if brand and primary != brand.upper():
        roles["brand_original"] = brand.upper()  # preserved; not used for text
    from .schema import Palette
    p = Palette(name=name, mode=mode, roles=roles)
    if problems := validate(p):
        raise ValueError("; ".join(problems))
    return p
